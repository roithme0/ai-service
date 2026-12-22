# Change Validation

## Formatting and linting

Install the [local development dependencies](general.md#run-locally) for the scope you need. Formatting updates staged, unstaged, and untracked changed files in place. Review the diff before running focused tests.

| Scope | Format | Lint |
| --- | --- | --- |
| Backend, from the repository root | `node .agents/validation/backend.mts --format` | `node .agents/validation/backend.mts --lint` |
| Frontend, from `frontend/` | `npm run format:changed` | `npm run lint` |

Backend lint runs Ruff and the [AST lint runner](../../backend/scripts/lint_ast.py). The runner discovers `*_rule.py` modules in [ast_checks](../../backend/scripts/ast_checks/), including the rule that enforces named HTTP status constants.

Frontend lint covers the app, packages, and shared tooling. The [custom ESLint plugin](../../frontend/eslint-rules/index.mts) enforces Angular field grouping. From `frontend/`, use `npm run lint:styles` to check CSS and SCSS alone or `npm run lint:fix` to apply available ESLint and Stylelint fixes.

## Aggregate validation and focused tests

Install the local development dependencies and Playwright Chromium. From the repository root, install the pinned runner into an active Python 3.11+ environment and run validation. See [local setup](general.md#run-locally) and [browser test setup](#end-to-end-browser-tests).

```powershell
python -m pip install --force-reinstall -r requirements-validation.txt
ai-setup-validate --list
ai-setup-validate --groups format lint contract backend frontend
```

Keep Git and the installed commands on PATH. Rerun the install command when the pin changes. Backend checks use the Python 3.13 environment in `backend/.venv`. Omit `format` to run the same checks as CI. Select individual commands with selectors such as `contract:openapi` or `frontend:app`. The [TOML configuration](../../validation.toml) lists the available commands. Live evaluations and E2E run separately; see [conversation evaluation](general.md#evaluate-conversation-tool-use) for the paid evaluation.

CI checks out the same pinned revision of the private `roithme0/validation-runner` repository. Configure the `VALIDATION_RUNNER_TOKEN` Actions secret with a token that has read-only contents access to that repository. GitHub does not provide repository secrets to workflows triggered by forked pull requests, so those pull requests cannot run this validation workflow without a separate trusted execution strategy. Do not expose this token to untrusted pull request code.

Run the underlying test command to filter by file or case.

| Scope | Command |
| --- | --- |
| Backend, from `backend/` with the virtual environment active | `python -m pytest <node-id>` |
| Frontend, from `frontend/` | `npx ng test ai-service-frontend --watch=false --include '<spec-path>'` |
| Tooling, from the repository root | `node --test <test-file>` |

Launch Codex with `ai-setup-validation-hook` on PATH, then review and trust the hook commands with `/hooks`. The Stop hook runs combined validation after any Git-visible change, including documentation edits. Formatting covers staged, unstaged, and non-ignored untracked files across the worktree.

Container alternative, from the **repository root**:

```powershell
docker compose -f deployments/tests/backend/compose.yml up --build --abort-on-container-exit --exit-code-from backend-tests
```

For build verification, run `npm run build:app` and `npm run build:chat-ui` from **frontend/**. Test locations are listed in [navigation](../navigation.md#find-related-tests).

With Docker running, run the [gateway regression tests](../../deployments/tests/gateway/test_timeout.py) from the **repository root**:

```powershell
docker compose -f deployments/tests/gateway/compose.yml up --abort-on-container-exit --exit-code-from gateway-tests
```

## Component browser tests

From **frontend/**, run `npm run test:chat-ui:browser` after installing Playwright Chromium. It uses Vitest Browser Mode with Playwright and Angular TestBed for `*.browser.spec.ts` tests; the default jsdom run excludes these files. No backend or Docker is needed.

## End-to-end browser tests

[Playwright](../../frontend/playwright.config.ts) tests live in [frontend/e2e/](../../frontend/e2e/). From **frontend/**, after `npm ci`, install Chromium on first setup and after Playwright upgrades.

```powershell
npx playwright install chromium
```

With Docker running, build the isolated stack and run the complete E2E suite from the **repository root**.

```powershell
node .agents/validation/e2e.mts
```

The runner builds and starts an isolated test stack with the build cache. It uses loopback port 8000 by default or `GATEWAY_PORT` from the process environment. The real-provider smoke test requires the [conversation Live Demo credentials and model](../operation.md#configuration) in the process environment or the repository-root `.env` used by Compose. The stack stays running and the runner writes diagnostic logs under `.codex-validation/e2e/manual/`.

To run a focused E2E test against the running stack, use `npx playwright test --grep 'scripted conversation'` from **frontend/**. The default target is `http://localhost:8000`. Set `PLAYWRIGHT_BASE_URL` for another server and add `--headed` to watch the browser.

```powershell
$env:PLAYWRIGHT_BASE_URL = 'http://localhost:4204'
npx playwright test --headed
Remove-Item Env:PLAYWRIGHT_BASE_URL
```

Direct runs replace `e2e/test-results/`. To record interactions, pass the target URL explicitly to `npx playwright codegen`. Save reviewed tests under `e2e/` and use `page.goto('/')` to honor the configured target.

The Docker-backed runner keeps results and HTML reports in separate `.codex-validation/e2e/manual/playwright-*/` directories. The [CI workflow](../../.github/workflows/publish-app.yml) selects `e2e:prebuilt` and uploads available results and logs as `e2e-diagnostics` on failure.
