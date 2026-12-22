---
name: production-delivery
description: Implement an assigned production slice or correction against an approved spec. Use only for Production Delivery assignments in the Orchestrate Delivery workflow.
---

# Production Delivery

- Implement the assigned milestone or correction against the approved production spec and plan. Check its criteria, compatibility requirements, and dependencies.
- Apply the [coding conventions](../../references/coding-conventions.md) and, when applicable, the [database migration guidance](../../references/database-migrations.md).
- Resolve routine choices using repository conventions. Raise ambiguity or needed changes to approved behavior with the orchestrator and continue unaffected work.
- Run focused checks against the affected criteria. Add or adapt development tests where useful. Test Delivery owns test edits during the test phase, and Documentation owns maintained doc updates.
- End the assignment at handoff. Report changes, criteria addressed, check results, and remaining risks or blockers. List tests added, materially changed, or removed by file path and test name where needed. Report `None` when there were no test changes.
