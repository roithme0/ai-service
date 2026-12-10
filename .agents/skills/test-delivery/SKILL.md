---
name: test-delivery
description: Implement and verify assigned cases from a test spec. Use only for Test Delivery assignments in the Orchestrate Delivery workflow.
---

# Test Delivery

## Implement the assigned cases

- Use the accepted test spec, assigned case IDs, and reviewed production changes.
- Apply the [test design guidance](../../references/test-design.md). Verify candidate tests against the assigned cases. Inspect the changes to tests listed in the plan even when the remaining tests pass.
- Apply the [coding conventions](../../references/coding-conventions.md) when writing or updating test code.
- Reuse tests that satisfy a case. Add or adapt coverage as needed.
- Route production defects or changes needed to the test spec back to the orchestrator. Continue unaffected cases while those issues are pending.

## Verify and hand off

- Run focused checks for the assigned cases and affected existing coverage.
- End the assignment at handoff. Map each case ID to the test location or coverage blocker. Include check results and reasons for significant changes and removals.
