---
name: test-review
description: Independently review test implementation against assigned test spec cases. Use for Test Review assignments or direct requests to review specified tests.
---

# Test Review

## Review test coverage and quality

- Keep the review read-only. Use repository guidance, the test spec, assigned case IDs, and Test Delivery handoff. For direct requests, use the requested scope.
- Apply the [shared test design rules](../../references/test-design.md). Trace each case to its new or existing test and verify the setup, action, and assertions would catch the specified regression. Inspect production code as needed.
- Check whether each changed test belongs in its file and suite given the behavior it protects, the test layer, and nearby coverage. Flag a move or split when it would make coverage easier to find or maintain, or provide more appropriate setup, even when the change spans more files.
- Check for tests that exercise the same condition and catch the same regression. Look for fixture setup or helpers that should change together and can be shared while keeping each test's action and expected outcome clear. Keep independently failing behaviors in separate cases and derive expected results independently of the production logic being tested. Name the proposed location or shared helper and explain the concrete cost of the current placement or duplication.
- If a finding originates in the test spec, report it as a spec finding so the orchestrator can route the correction.
- Check that test rewrites and removals preserve relevant regression coverage and that removals follow repository rules. Route suspected production defects and spec questions to the orchestrator, or to the user on a direct request.
- Assess Test Delivery's check results and run focused checks where they can resolve uncertainty. For corrections, verify the fix and recheck affected coverage.

## Hand off findings

- Report findings by severity with the applicable case ID, test location, evidence, and regression impact.
- Report pass or fail, checks run, and unresolved coverage gaps. State when there are no findings.
