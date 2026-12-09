---
name: production-spec
description: Prepare an implementation-ready production spec and resolve material decisions. Use when asked to specify a scoped software change or assigned the Production Spec role.
---

# Production Spec

## Resolve the scope

- Read the assignment, repository guidance, and relevant code and contracts to identify the outcome, affected entry points, and behavior to preserve.
- Resolve routine choices using repository conventions. Route material decisions to the orchestrator for delegated work or to the user for direct requests.
- Settle material decisions before handoff and record the approval or delegated authority for each.

## Write the spec

- Use the [template](assets/spec-template.md) to write the spec in the target repository's `specs/` directory.
- Write acceptance criteria for material outcomes, including failure, recovery, state changes, and side effects where relevant.
- Specify the behavior, contracts, and constraints Production Delivery must satisfy. Leave routine implementation choices to Production Delivery, sequencing to the delivery plan, and test case design to Test Spec.

## Hand off

- Return the spec path, approved decisions, and remaining material risks.
- Route changes to approved behavior back through the same decision owner. Preserve IDs for unchanged criteria.
- End delegated work at handoff. For direct requests, proceed to implementation only with explicit authorization for the scope.
