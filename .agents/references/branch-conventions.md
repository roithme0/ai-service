# Branch Conventions

## Base branches

- `development`
- `staging`
- `production`
- `main`
- `master`
- Any other integration or release branch designated by the repository

## Feature branch names

Follow the repository's naming convention when it defines one. Otherwise, use **`<type>/<short-description>`** with lowercase words separated by hyphens.

Choose the prefix that best describes the branch's main purpose.

| Type | Use for | Example |
| --- | --- | --- |
| `feat` | New features | `feat/add-branch-check` |
| `fix` | Bug fixes | `fix/handle-missing-upstream` |
| `refactor` | Code restructuring | `refactor/extract-branch-conventions` |
| `perf` | Performance improvements | `perf/reduce-startup-time` |
| `docs` | Documentation updates | `docs/update-setup-guide` |
| `test` | Test coverage or test maintenance | `test/cover-branch-selection` |
| `setup` | Project or tooling setup | `setup/configure-pre-commit` |
| `build` | Build or packaging changes | `build/update-package-config` |
| `ci` | CI pipeline changes | `ci/run-tests-on-pull-requests` |
| `style` | Code formatting | `style/format-test-fixtures` |
| `chore` | Routine repository maintenance | `chore/remove-unused-assets` |
