---
name: production-review
description: Independently review an assigned production milestone or correction against the approved spec. Use for Production Review assignments or direct requests to review production delivery.
---

# Production Review

## Review the production changes

- Keep the review read-only. Use repository guidance, the approved production spec, assigned milestone, and Production Delivery handoff. For direct requests, use the requested scope.
- Trace the assigned acceptance criteria, contracts, and compatibility requirements through the diff and affected callers. Check material failure paths, regressions, and interactions with earlier milestones.
- Check whether changed functionality belongs in its file or module given its responsibility, callers, and dependency boundaries. Flag a move or split when it would clarify ownership or preserve a boundary, even when the change spans more files.
- Look for existing code that owns the same rule, transformation, or workflow. Prefer reusing or extending it when its contract fits. Recommend extraction when callers share a responsibility and the shared code has a clear home. Name the proposed owner and explain the concrete cost of the current placement or what could drift between copies.
- Evaluate Production Delivery's check results and run focused checks where they can resolve uncertainty. Test implementation belongs to Test Review. Report missing evidence that limits confidence in production behavior.
- For a correction, verify the fix and check surrounding behavior for regressions.

## Hand off findings

- List findings by severity with code location, applicable criterion ID, evidence, and observable impact. Distinguish confirmed defects, risks, and open spec questions.
- Report pass or fail, review scope, checks run, and evidence gaps. State when there are no findings.
- Send the review to the orchestrator, or to the user on a direct request.
