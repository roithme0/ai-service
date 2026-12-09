---
name: test-spec
description: Derive regression test cases from an approved production spec. Use for Test Spec assignments or direct requests to specify tests for an approved change.
---

# Test Spec

## Derive the cases

- Use the approved production spec, assigned scope, and repository guidance. Check existing contracts for expected behavior and supported interfaces for feasibility.
- Apply the [shared test design rules](../../references/test-design.md). Cover material outcomes, including failure, recovery, and compatibility where specified.
- Assign a layer to each case. For a higher-layer case, name the specific dependency that requires it.
- Link an existing test only when it gives Test Delivery a concrete reuse or update candidate. Briefly note any partial coverage or changed expectation that affects that decision. Test Delivery verifies candidates against the finished implementation and records the final case-to-test mapping in its handoff.
- Route unresolved behavior questions to the orchestrator, or to the user on a direct request. Record any affected criteria as gaps until resolved.

## Write and hand off

- Write the test spec in the target repository's `specs/` directory using the [template](assets/test-spec-template.md).
- Use stable case IDs for planning. Leave fixtures and test code to Test Delivery.
- End the assignment by returning the spec path and any unresolved coverage gaps or decisions.
