# 121 Manual

> [!TIP]
> Read the manual: <https://manual.121.global>

## Development

### Getting Started

#### With Python

- Install [uv](https://docs.astral.sh/uv/getting-started/installation/)

- Install dependencies

  ```sh
  uv sync
  ```

- Build the documentation (for each language separately):
  - For English, preview at: <http://localhost:8000>

    ```sh
    uv run python -m mkdocs serve --config-file config/en/mkdocs.yml --dev-addr localhost:8000
    ```

  - For Dutch, preview at: <http://localhost:8080>

    ```sh
    uv run python -m mkdocs serve --config-file config/nl/mkdocs.yml --dev-addr localhost:8080
    ```

  - For French, preview at: <http://localhost:8003>

    ```sh
    uv run python -m mkdocs serve --config-file config/fr/mkdocs.yml --dev-addr localhost:8003
    ```

### Tools in use

- Material for MkDocs: <https://squidfunk.github.io/mkdocs-material/>

### Screenshots

Portal screenshots in `overrides/assets/img` can be regenerated with [Playwright](https://playwright.dev/python/).
Run `uv run --locked --group screenshots python -m screenshots --list` to see which images have scenarios.

**Recommended: run a disposable 121 instance at the release tag.** Use macOS, Linux, or Ubuntu WSL with Docker Desktop's WSL integration enabled.
Start Docker with Compose 2.24.4 or newer and install the browser once:

```sh
uv sync --locked --group screenshots
uv run python -m playwright install chromium
```

On a fresh Linux or WSL install, add `--with-deps` to the browser install command. Then capture the required images together:

```sh
bash screenshots/run-local.sh v26.12-2 --only RegistrationsPage.png --only PaymentsPage.png
```

Leave out `--only` to run all scenarios. The runner needs ports 3000 and 8088 free. It starts the tagged portal and API on localhost,
uses synthetic accounts and mock integrations, creates the "Multipurpose cash" demo program, then removes its containers and volumes.
Review the images in `screenshots/output/` before replacing any existing images. GIFs and images without scenarios still need manual capture.

Copilot's setup workflow builds and saves the latest 121 release (API, mock service and portal), before the agent's firewall starts.
It includes the Lokalise translations if the credentials are configured and the download works; otherwise only the English UI is usable. The runner loads that build for the matching release
instead of installing or building anything in the agent session.
Use a fresh agent session after setup changes. Older tags can still require dependency downloads; if those are blocked, run the capture locally.

**French UI labels:** optionally supply `LOKALISE_PROJECT_ID` and a read-only `LOKALISE_API_TOKEN` in the environment.
The runner downloads current translations for the tagged build and copies the French XLIFF to `screenshots/output/messages.<tag>.fr.xlf`.
This is not a historical snapshot of what shipped with the release. Without credentials, English capture still works,
but mock translations must not be used to verify French labels.

**Existing test instance (maintainers only):** copy `example.env` to `.env`, fill in the portal/API URLs and test credentials, then run
`uv run --env-file .env python -m screenshots --only RegistrationsPage.png`. Add `--seed` only on a test instance you can modify.
Payments require a separate approver account. E-mail addresses outside `example.org` are masked in output.

Certificate verification stays enabled by default for HTTPS targets. Use `--ignore-https-errors` only for an explicitly trusted test environment
behind a proxy with an untrusted certificate, never for production.

## Deployment notes

- The Azure Static Web App config includes explicit CORS rules for `en/faq/*` and `fr/faq/*`.
- Reason: FAQ pages from this manual are embedded in a 510.global context (Using in-page JS, using `fetch()`.), so `Access-Control-Allow-Origin: https://510.global` must remain in `staticwebapp.config.json` for those routes.

## Automation

The AI agent (GitHub Copilot) follows the instructions in `.github/copilot-instructions.md`: how to translate pages, the mandatory French terminology, markdown rules, and how to keep in-page links working.

For every new [121 Platform release](https://github.com/global-121/121-platform/releases), Copilot drafts the manual update:

1. The workflow `.github/workflows/release-sync.yml` runs every Monday morning (or by hand from the Actions tab). When there is a new release, it opens a `release-sync` issue with the release notes, commits and changed portal files since the last documented release. It waits as long as a previous `release-sync` issue is still open, so there is only one manual update at a time; the next issue then covers all releases since.
2. The issue is assigned to Copilot cloud agent with the custom agent `.github/agents/release-sync.agent.md`. Copilot reviews every commit, updates the EN and FR pages (and screenshots where possible), and opens a pull request with a table of all release items and their manual impact. Copilot cannot mark its own PR ready, and no event fires when it finishes. Shortly before it finishes, Copilot renames the PR from `[WIP] …` to `docs: update manual for 121 release <tag>`. Every update of a release PR (rename, description edit, new commits) starts `.github/workflows/release-sync-review.yml`, which waits up to 15 minutes until the PR timeline shows that Copilot finished working. It then marks the PR **ready for review**, removes any pending request to `jmargutt`, and requests review from `Gabriele510` and `global-121/121-support`. After each later Copilot session (for example, after an `@copilot` review comment) this happens once more. An hourly schedule is a fallback, but GitHub can delay it by hours. If `GITHUB_TOKEN` may not mark the PR ready or request the team, the workflow retries with `COPILOT_ASSIGN_TOKEN`. This workflow uses only default-branch code, not code from the PR. To retry right away, run **Actions > Release sync: ready for review > Run workflow**, optionally with a PR number.
3. Review the pull request and check the `<!-- VERIFY -->` items. To have something changed, comment on the pull request and mention `@copilot` (e.g. "@copilot also update the glossary"); Copilot pushes the changes to the same pull request. Collect several remarks in one review (**Start a review** > **Submit review**) so they are handled in one run. Comments on the issue are not picked up.
4. Merge when it is right; this closes the issue as completed. To reject the update, close the pull request and close the issue as **not planned**: its releases are then included again in the next issue.

## AI Disclaimer

Parts of the code in this repository were written and reviewed with the assistance of AI tools, including large language models (LLMs).

All AI-generated code has been reviewed by human contributors before being merged. The humans involved take responsibility for the correctness and quality of the code.

If you have questions or concerns, please contact the maintainers.

<!-- One-time setup (repository admin):

- Enable Copilot cloud agent for this repository. The agent and `.github/workflows/copilot-setup-steps.yml` only work once they are on `main`.
- Add an Actions secret `COPILOT_ASSIGN_TOKEN`: a fine-grained personal access token of a user with a Copilot license, for this repository, with read access to metadata and read/write access to actions, contents, issues and pull requests. Without it, the issue is created unassigned; assign it to Copilot and pick the `release-sync` agent by hand.
- Copilot runs screenshots on localhost. Once the local runner is confirmed in Copilot, retire the old staging URLs and credentials under **Settings > Secrets and variables > Agents** and remove the staging hosts from the custom allowlist if no other workflow uses them.
- Optional for French UI labels: add `LOKALISE_PROJECT_ID` (variable) and a read-only `LOKALISE_API_TOKEN` (secret) under **Settings > Secrets and variables > Agents**. They are used during setup, before the firewall starts, so no Lokalise hosts need to be allowed. -->
