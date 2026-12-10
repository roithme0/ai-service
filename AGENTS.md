# Agents Guide

## AI Workflow

- No destructive commands.
- Never commit API keys or tokens.
- Use `.env` files for local secrets.
- If a user message is phrased as a question, answer it in chat first and ask for explicit confirmation before making code or file changes.
- Summarize changes and call out risks.

## Communication Preferences

- Keep responses concise.
- Be critical; Be a collaborator; point out potential issues and missed details.
- Ask clarifying questions when necessary.
- Clearly communicate uncertainties; minimize false statements.

## Validation

After edits, run applicable formatting and lint checks, then run only tests that directly cover this turn's changes. Skip tests if none are relevant. Leave full test groups to the Codex stop hook unless the user requests a broader run.

- For frontend changes, run `npm run format:changed` from **frontend/**. For backend changes, run `node .agents/validation/backend.mts --format` from the repository root. Respect exclusions, leave the Git index unchanged, coordinate before formatting unrelated user edits, and review the diff. Full-backend formatting requires an explicit request.
- For frontend or shared tooling changes, run `npm run lint` from **frontend/**. Treat warnings as failures. Use `lint:fix` deliberately and review its diff.
- From the repository root, run `node .agents/validation/test.mts --group NAME -- <runner arguments>` with a file or case filter. Use a pytest node ID for backend tests, Angular's `--include` for frontend tests, or `node --test <file>` for individual tooling tests. List groups with `node .agents/validation/test.mts --list`.
- For browser flow, frontend/backend integration, or local deployment changes, run the relevant [isolated E2E tests](docs/development/change-validation.md#end-to-end-browser-tests) with `node .agents/validation/test.mts --group e2e -- --grep '<pattern>'`.
- For contract changes, verify freshness using the [generated contract commands](docs/development/general.md#update-generated-contracts). See [local setup](docs/development/general.md#run-locally) for dependencies and use `npm.cmd` if PowerShell blocks `npm.ps1`.

Review and trust the Codex hooks before relying on them. The stop hook formats and lints applicable scopes, checks generated contract freshness, and runs the default non-E2E suite. Fix findings introduced by your work and get authorization for broader cleanup. Report incomplete validation and its cause.
