---
name: production-review
description: Independently review an assigned production milestone or correction against the approved spec. Use for Production Review assignments or direct requests to review production delivery.
---

# Production Review

## Review the production changes

- Keep the review read-only. Use repository guidance, the approved production spec, assigned milestone, and Production Delivery handoff. For direct requests, use the requested scope.
- Trace the assigned acceptance criteria, contracts, and compatibility requirements through the diff and affected callers. Check material failure paths, regressions, and interactions with earlier milestones.
- Evaluate Production Delivery's check results and run focused checks where they can resolve uncertainty. Test implementation belongs to Test Review. Report missing evidence that limits confidence in production behavior.
- For a correction, verify the fix and check surrounding behavior for regressions.

## Hand off findings

- List findings by severity with code location, applicable criterion ID, evidence, and observable impact. Distinguish confirmed defects, risks, and open spec questions.
- Report pass or fail, review scope, checks run, and evidence gaps. State when there are no findings.
- Send the review to the orchestrator, or to the user on a direct request.
