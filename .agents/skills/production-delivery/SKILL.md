---
name: production-delivery
description: Implement an assigned production slice or correction against an approved spec. Use for Production Delivery assignments or direct requests to implement an approved spec.
---

# Production Delivery

## Start from the assignment

- Use the approved production spec, plan, and assigned milestone. For a direct request, plan delivery from the approved scope before implementing.
- Read repository guidance and affected code. Identify the milestone's criteria, compatibility requirements, and dependencies.

## Implement and check

- Implement the production changes. In orchestrated delivery, Documentation owns maintained docs.
- Resolve routine implementation choices using repository conventions. Raise ambiguity or any required change to approved behavior with the orchestrator, or with the user on a direct request. Continue unaffected work while the decision is pending.
- Run focused checks against the affected criteria. Use development tests where useful. Test Delivery owns edits to those tests during the test phase.

## Hand off

- Hand off the milestone as soon as focused checks are done. Report changes, criteria addressed, check results, and remaining gaps, risks, or decisions.
- List tests added or materially changed by file path and test name where needed. Report `None` when there were no test changes.
- End the delegated assignment at handoff for Production Review.
