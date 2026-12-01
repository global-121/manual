"""Mark finished Copilot release-sync PRs ready for review and request the reviewers.

Copilot cloud agent opens release PRs as drafts and cannot mark them ready itself. Since the
issue is assigned with a user's token, the PR author is that user, not Copilot, and Copilot does
not always request a review when it finishes. So completion is read from the PR timeline: the
latest `copilot_work_finished` event of the Copilot app, with no newer `copilot_work_started`.
No event fires on that, so the workflow runs when Copilot renames or updates the PR, shortly
before it finishes, and waits for it.

Environment:
- GITHUB_REPOSITORY, GITHUB_TOKEN: provided automatically by GitHub Actions.
- PR_NUMBER: optional; without it, all open release-sync PRs are checked once.
- WAIT_SECONDS: optional; how long to wait for Copilot to finish working on PR_NUMBER.
- COPILOT_ASSIGN_TOKEN: optional; used to mark ready or request the team if GITHUB_TOKEN may not.
"""

import logging
import os
import time
import urllib.error

from release_sync_issue import api

logger = logging.getLogger(__name__)
REVIEWERS = ["Gabriele510"]
TEAM = "121-support"
INITIATOR = "jmargutt"
TITLE_PREFIX = "docs: update manual for 121 release "
COPILOT_APP = "copilot-swe-agent"
POLL_SECONDS = 20


def is_release_pr(pr: dict, repo: str) -> bool:
    """Return whether a PR is an open release-sync PR from a Copilot branch in this repository."""
    return bool(
        pr["state"] == "open"
        and pr["head"]["repo"]
        and pr["head"]["repo"]["full_name"] == repo
        and pr["head"]["ref"].startswith("copilot/")
        and pr["base"]["ref"] == "main"
        and pr["title"].startswith(TITLE_PREFIX)
    )


def timeline(repo: str, number: int, token: str) -> list[dict]:
    """Return all timeline events of an issue or PR, oldest first."""
    events, page = [], 1
    while True:
        batch = api(f"/repos/{repo}/issues/{number}/timeline?per_page=100&page={page}", token)
        events += batch
        if len(batch) < 100:
            return events
        page += 1


def finished_at(events: list[dict]) -> str | None:
    """Return when Copilot last finished work, or None if it never finished or is working."""
    times = {"copilot_work_started": "", "copilot_work_finished": ""}
    for e in events:
        app = e.get("performed_via_github_app") or {}
        if e.get("event") in times and app.get("slug") == COPILOT_APP:
            times[e["event"]] = max(times[e["event"]], e["created_at"])
    finished = times["copilot_work_finished"]
    return finished if finished and finished >= times["copilot_work_started"] else None


def requested_since(events: list[dict], since: str) -> set[str]:
    """Return users and teams (as `team:<slug>`) whose review was requested at or after `since`."""
    names = set()
    for e in events:
        if e.get("event") == "review_requested" and e["created_at"] >= since:
            if e.get("requested_reviewer"):
                names.add(e["requested_reviewer"]["login"])
            if e.get("requested_team"):
                names.add(f"team:{e['requested_team']['slug']}")
    return names


def mark_ready(node_id: str, token: str) -> dict:
    """Mark a draft PR ready for review and return the GraphQL response."""
    return api(
        "/graphql",
        token,
        "POST",
        {
            "query": (
                "mutation($id: ID!) { markPullRequestReadyForReview("
                "input: {pullRequestId: $id}) { pullRequest { isDraft } } }"
            ),
            "variables": {"id": node_id},
        },
    )


def is_ready(result: dict) -> bool:
    """Return whether a markPullRequestReadyForReview response says the PR is no longer a draft."""
    data = (result.get("data") or {}).get("markPullRequestReadyForReview") or {}
    return not result.get("errors") and data.get("pullRequest", {}).get("isDraft") is False


def finalize(repo: str, number: int, token: str, fallback_token: str | None = None) -> bool:
    """Mark a finished release PR ready and request review from the release reviewers.

    Both happen once per finished Copilot session: a PR moved back to draft, or reviewers who
    already reviewed, are left alone until Copilot finishes new changes. Steps GITHUB_TOKEN is
    not allowed to do are retried with `fallback_token`.

    Returns:
        False if Copilot is still working on the PR, so it may be worth checking again.

    Raises:
        RuntimeError: If the PR could not be marked ready or the team could not be requested.
    """
    path = f"/repos/{repo}/pulls/{number}"
    pr = api(path, token)
    if not is_release_pr(pr, repo):
        logger.info("Skipping PR #%s: not an open release-sync PR targeting main.", number)
        return True
    events = timeline(repo, number, token)
    since = finished_at(events)
    if since is None:
        logger.info("PR #%s: Copilot has not finished working on it yet.", number)
        return False

    readied = any(e.get("event") == "ready_for_review" and e["created_at"] >= since for e in events)
    if pr["draft"] and not readied:
        result = mark_ready(pr["node_id"], token)
        if not is_ready(result) and fallback_token:
            logger.info("GITHUB_TOKEN could not mark PR #%s ready: %s", number, result)
            result = mark_ready(pr["node_id"], fallback_token)
        if not is_ready(result):
            raise RuntimeError(f"Could not mark PR #{number} ready: {result}")
        logger.info("PR #%s marked ready for review.", number)

    pending = {r["login"] for r in pr["requested_reviewers"]}
    pending |= {f"team:{t['slug']}" for t in pr["requested_teams"]}
    done = pending | requested_since(events, since)
    if INITIATOR in pending:
        api(f"{path}/requested_reviewers", token, "DELETE", {"reviewers": [INITIATOR]})

    reviewers = [r for r in REVIEWERS if r not in done]
    if reviewers:
        api(f"{path}/requested_reviewers", token, "POST", {"reviewers": reviewers})
    if f"team:{TEAM}" not in done:
        body = {"reviewers": [], "team_reviewers": [TEAM]}
        try:
            api(f"{path}/requested_reviewers", token, "POST", body)
        except urllib.error.HTTPError as e:
            # GITHUB_TOKEN cannot always see organization teams.
            if not fallback_token:
                raise RuntimeError(
                    f"Could not request global-121/{TEAM} on PR #{number} ({e.code}); "
                    "set the COPILOT_ASSIGN_TOKEN secret or request the team by hand."
                ) from e
            api(f"{path}/requested_reviewers", fallback_token, "POST", body)
    logger.info("PR #%s: review requested from Gabriele510 and global-121/%s.", number, TEAM)
    return True


def main() -> None:
    """Finalize the given PR, or every open release-sync PR when no number is given.

    With WAIT_SECONDS, a single PR is checked again until Copilot finished or time runs out.
    """
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    repo, token = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    fallback_token = os.environ.get("COPILOT_ASSIGN_TOKEN") or None
    if os.environ.get("PR_NUMBER"):
        number = int(os.environ["PR_NUMBER"])
        if number <= 0:
            raise ValueError("PR_NUMBER must be a positive integer")
        deadline = time.monotonic() + int(os.environ.get("WAIT_SECONDS") or 0)
        while not finalize(repo, number, token, fallback_token) and time.monotonic() < deadline:
            time.sleep(POLL_SECONDS)
        return
    prs = api(f"/repos/{repo}/pulls?state=open&base=main&per_page=100", token)
    for pr in prs:
        if is_release_pr(pr, repo):
            finalize(repo, pr["number"], token, fallback_token)


if __name__ == "__main__":
    main()
