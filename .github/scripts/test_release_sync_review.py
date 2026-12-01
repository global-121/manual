"""Regression tests for the release PR review handoff."""

import unittest
import urllib.error
from copy import deepcopy
from unittest.mock import call, patch

from release_sync_review import finalize

REPO = "global-121/manual"
PATH = f"/repos/{REPO}/pulls/159"
TIMELINE = f"/repos/{REPO}/issues/159/timeline?per_page=100&page=1"
REVIEWERS = f"{PATH}/requested_reviewers"
# As in #159: opened as the user who assigned Copilot, draft, no review requested.
PR = {
    "state": "open",
    "user": {"login": "jmargutt"},
    "head": {"repo": {"full_name": REPO}, "ref": "copilot/update-manual-for-121-release-v26-11-2"},
    "base": {"ref": "main"},
    "title": "docs: update manual for 121 release v26.11-2",
    "draft": True,
    "node_id": "PR_159",
    "requested_reviewers": [],
    "requested_teams": [],
}
COPILOT = {"slug": "copilot-swe-agent"}
STARTED = {
    "event": "copilot_work_started",
    "created_at": "2026-11-30T17:57:05Z",
    "performed_via_github_app": COPILOT,
}
FINISHED = {
    "event": "copilot_work_finished",
    "created_at": "2026-11-30T18:04:31Z",
    "performed_via_github_app": COPILOT,
}
READY = {"data": {"markPullRequestReadyForReview": {"pullRequest": {"isDraft": False}}}}
USER_REQUEST = call(REVIEWERS, "token", "POST", {"reviewers": ["Gabriele510"]})
TEAM_BODY = {"reviewers": [], "team_reviewers": ["121-support"]}


def requested(created_at: str, user: str | None = None, team: str | None = None) -> dict:
    """Build a review_requested timeline event."""
    event = {"event": "review_requested", "created_at": created_at}
    if user:
        event["requested_reviewer"] = {"login": user}
    if team:
        event["requested_team"] = {"slug": team}
    return event


class FinalizeTests(unittest.TestCase):
    """Keep the automated handoff scoped to finished release PRs."""

    @patch("release_sync_review.api")
    def test_finished_user_authored_draft_is_made_ready_and_routed(self, api):
        """Completion is read from the timeline, without any review request by Copilot."""
        api.side_effect = [deepcopy(PR), [STARTED, FINISHED], READY, {}, {}]
        finalize(REPO, 159, "token")
        self.assertEqual(api.call_args_list[1], call(TIMELINE, "token"))
        self.assertEqual(api.call_args_list[2].args[:3], ("/graphql", "token", "POST"))
        self.assertEqual(api.call_args_list[2].args[3]["variables"], {"id": "PR_159"})
        self.assertEqual(
            api.call_args_list[3:],
            [USER_REQUEST, call(REVIEWERS, "token", "POST", TEAM_BODY)],
        )

    @patch("release_sync_review.api")
    def test_replaces_pending_initiator_review(self, api):
        """A review request Copilot sent to the initiator is moved to the release reviewers."""
        pr = deepcopy(PR) | {"requested_reviewers": [{"login": "jmargutt"}]}
        api.side_effect = [pr, [STARTED, FINISHED], READY, {}, {}, {}]
        finalize(REPO, 159, "token")
        self.assertEqual(
            api.call_args_list[3:],
            [
                call(REVIEWERS, "token", "DELETE", {"reviewers": ["jmargutt"]}),
                USER_REQUEST,
                call(REVIEWERS, "token", "POST", TEAM_BODY),
            ],
        )

    @patch("release_sync_review.api")
    def test_waits_while_copilot_is_working(self, api):
        """A draft is left alone before Copilot finishes, or while it works on follow-ups."""
        restarted = STARTED | {"created_at": "2026-12-01T08:00:00Z"}
        for events in (
            [STARTED],
            [STARTED, FINISHED, restarted],
            [FINISHED | {"performed_via_github_app": {"slug": "someone-else"}}],
        ):
            with self.subTest(events=events):
                api.reset_mock()
                api.side_effect = [deepcopy(PR), events]
                finalize(REPO, 159, "token")
                self.assertEqual(api.call_count, 2)

    @patch("release_sync_review.api")
    def test_scheduled_reruns_do_not_request_again(self, api):
        """Reviewers who already reviewed are not asked again until Copilot finishes again."""
        pr = deepcopy(PR) | {"draft": False}
        events = [
            STARTED,
            FINISHED,
            requested("2026-11-30T18:10:00Z", user="Gabriele510"),
            requested("2026-11-30T18:10:00Z", team="121-support"),
        ]
        api.side_effect = [pr, events]
        finalize(REPO, 159, "token")
        self.assertEqual(api.call_count, 2)

    @patch("release_sync_review.api")
    def test_team_request_falls_back_to_assign_token(self, api):
        """If GITHUB_TOKEN cannot request the team, the optional PAT is used."""
        denied = urllib.error.HTTPError(REVIEWERS, 422, "Unprocessable", {}, None)
        pr = deepcopy(PR) | {"draft": False, "requested_reviewers": [{"login": "Gabriele510"}]}
        api.side_effect = [pr, [STARTED, FINISHED], denied, {}]
        finalize(REPO, 159, "token", "pat")
        self.assertEqual(api.call_args_list[-1], call(REVIEWERS, "pat", "POST", TEAM_BODY))

        api.reset_mock()
        api.side_effect = [deepcopy(pr), [STARTED, FINISHED], denied]
        with self.assertRaisesRegex(RuntimeError, "121-support"):
            finalize(REPO, 159, "token")

    @patch("release_sync_review.api")
    def test_skips_unrelated_or_closed_prs(self, api):
        """Scheduled and manual runs cannot finalize unrelated, forked or closed PRs."""
        for change in (
            {"state": "closed"},
            {"head": {"repo": {"full_name": "someone/fork"}, "ref": "copilot/x"}},
            {"head": {"repo": None, "ref": "copilot/x"}},
            {"head": {"repo": {"full_name": REPO}, "ref": "feature/x"}},
            {"base": {"ref": "another-branch"}},
            {"title": "fix: something else"},
        ):
            with self.subTest(change=change):
                api.reset_mock()
                api.return_value = deepcopy(PR) | change
                finalize(REPO, 159, "token")
                api.assert_called_once_with(PATH, "token")

    @patch("release_sync_review.api")
    def test_graphql_failure_does_not_report_success(self, api):
        """GraphQL errors in HTTP 200 responses must fail the workflow."""
        api.side_effect = [deepcopy(PR), [FINISHED], {"errors": [{"message": "Permission denied"}]}]
        with self.assertRaisesRegex(RuntimeError, "Permission denied"):
            finalize(REPO, 159, "token")
        self.assertEqual(api.call_count, 3)


if __name__ == "__main__":
    unittest.main()
