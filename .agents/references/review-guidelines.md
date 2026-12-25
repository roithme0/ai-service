# Review Guidelines

Use the common criteria below with the relevant production or test criteria.

## Every review

- **Scope.** Keep the review read-only. Use the agreed review scope, applicable repository guidance, and the implementation handoff when available. Apply the [coding conventions](coding-conventions.md) to changed code.
- **Evidence.** Assess the reported check results and run focused checks where they can resolve uncertainty. For a correction, verify the fix and recheck affected behavior or coverage.
- **Findings.** List findings by severity with location, evidence, and impact. Distinguish defects from risks and open questions. For a proposed move or extraction, name the destination and explain the benefit.
- **Outcome.** Report what you reviewed, which checks you ran, and any evidence or coverage gaps. State when there are no findings. Give a pass or fail verdict for production and test reviews.

## Production review

- **Behavior and contracts.** Trace the requirements through the diff and affected callers. Check compatibility requirements, material failure paths, regressions, and interactions with earlier changes when relevant.
- **Ownership.** Check module responsibilities, callers, and dependency boundaries. Flag placement that obscures ownership or crosses a boundary.
- **Reuse.** Look for an existing owner of the same rule or workflow. Recommend reuse when its contract fits, or extraction when callers share a responsibility with a clear home.
- **Readability.** Flag functions or methods whose implementation details make the main flow hard to follow. Suggest extracting a cohesive concern when a well-named helper makes that flow clearer. Judge the improvement by what a reader can understand at the call site, regardless of line count.
- **Migrations.** Apply the [database migration guidance](database-migrations.md) when the change includes a migration.

## Test review

Apply the [test design guidance](test-design.md).

- **Regression coverage.** Trace the intended cases to new or existing tests. Check that each test's setup, actions, and assertions would catch the intended regression and that expected results are derived independently of the production logic being tested. Inspect production code as needed.
- **Case boundaries.** When proposing a split, identify the regression each case would catch and explain how the split would improve diagnosis or maintenance. Check that the split preserves coverage for any required sequence, interaction, or agreement.
- **Placement.** Check that the test layer and suite fit the behavior the assertions verify. Consider the component or workflow that owns the behavior, repository conventions, and nearby coverage.
- **Duplication.** Look for cases that catch the same regression under the same conditions. Suggest sharing fixtures, helpers, or expected values when they should change together and each case remains easy to read.
- **Changed or removed tests.** Verify that rewrites and removals preserve relevant regression coverage and that removals follow repository rules.

## Security review

Consider every changed file and prioritize changes with security impact. Trace affected code paths across trust boundaries as needed. Include pre-existing issues only when the change creates a new way to encounter them or materially increases their impact.

- **Identity and access.** Check authentication, authorization at the point of use, tenant isolation, and least privilege.
- **Untrusted input.** Follow external input into queries, commands, file paths, outbound requests, and tool calls. Check the validation and restrictions at each boundary.
- **Secrets and sensitive data.** Check responses, logs, errors, telemetry, fixtures, CI output, and artifacts for unintended exposure. Redact sensitive values from findings.
- **Dependencies and configuration.** Review changed dependencies, CI workflows, infrastructure permissions, and defaults for weakened controls or broader access.
- **Failure and abuse paths.** Check whether errors, retries, or concurrent requests bypass controls, repeat sensitive actions, or allow unbounded resource use.
- **Security tests.** Check coverage for affected denial paths and whether mocks bypass the control under review.

For each finding, include severity, confidence, file and line, evidence, and impact. Report confirmed defects and coverage gaps separately, and state what could not be verified.
