# Review Guidelines

Use the common criteria below with the relevant production or test criteria.

## Every review

- **Scope.** Keep the review read-only. Use the agreed review scope, applicable repository guidance, and the implementation handoff when available. Apply the [coding conventions](coding-conventions.md) to changed code.
- **Evidence.** Assess the reported check results and run focused checks where they can resolve uncertainty. For a correction, verify the fix and recheck affected behavior or coverage.
- **Findings.** List findings by severity with location, evidence, and impact. Distinguish defects from risks and open questions. For a proposed move or extraction, name the destination and explain the benefit.
- **Outcome.** Report whether the review passes, what you reviewed, which checks you ran, and any evidence or coverage gaps. State when there are no findings.

## Production review

- **Behavior and contracts.** Trace the requirements through the diff and affected callers. Check compatibility requirements, material failure paths, regressions, and interactions with earlier changes when relevant.
- **Ownership.** Check module responsibilities, callers, and dependency boundaries. Flag placement that obscures ownership or crosses a boundary.
- **Reuse.** Look for an existing owner of the same rule or workflow. Recommend reuse when its contract fits, or extraction when callers share a responsibility with a clear home.
- **Readability.** Flag functions or methods whose implementation details make the main flow hard to follow. Suggest extracting a cohesive concern when a well-named helper makes that flow clearer. Judge the improvement by what a reader can understand at the call site, regardless of line count.
- **Migrations.** Apply the [database migration guidance](database-migrations.md) when the change includes a migration.

## Test review

- **Regression coverage.** Apply the [test design guidance](test-design.md). Trace the intended cases to new or existing tests. Check whether each test's setup, action, and assertions would catch the specified regression. Verify that expected results are derived independently of the production logic being tested. Inspect production code as needed.
- **Placement.** Check the file and suite against the protected behavior, test layer, and nearby coverage. Suggest a move or split when it would improve discoverability, maintenance, or setup.
- **Duplication.** Look for cases that catch the same regression under the same conditions. Suggest sharing fixtures or helpers that should change together when test actions and outcomes stay clear.
- **Changed or removed tests.** Verify that rewrites and removals preserve relevant regression coverage and that removals follow repository rules.
