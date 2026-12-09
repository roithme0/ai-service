---
name: test-delivery
description: Implement and verify assigned cases from a test spec. Use for Test Delivery assignments or direct requests to implement specified tests.
---

# Test Delivery

## Implement the assigned cases

- Use the test spec, assigned case IDs, repository guidance, and finished production changes. For a direct request, use the requested case scope.
- Apply the [shared test design rules](../../references/test-design.md). Verify candidate coverage against the implementation and review the tests listed in the Production Delivery handoff, even if they pass.
- Keep tests that satisfy a case. Add, update, split, or replace tests as needed. Preserve relevant regression coverage, follow repository rules for removals, and explain each removal.
- Route production defects or changes needed to the test spec back to the orchestrator, or to the user on a direct request. Continue unaffected cases while those issues are pending.

## Verify and hand off

- Run focused checks for the assigned cases and affected existing coverage.
- At handoff for Test Review, map each case ID to its new or existing test or coverage blocker. Include check results and reasons for significant test changes. End the delegated assignment at handoff.
