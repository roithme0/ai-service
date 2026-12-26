---
name: orchestrate-iteration
description: Use by default for scoped implementation requests that can proceed from a short brief with little upfront planning. Covers visual tweaks, documentation edits, refactors, and contained reworks such as splitting a component, regardless of diff size. Use orchestrate-delivery when implementation complexity warrants an upfront spec, test plan, and milestone reviews. Honor explicit user choices of workflow or implementation skill.
---

# Orchestrate Iteration

Use the [test design guidance](../../references/test-design.md) to decide whether existing coverage is sufficient or can be adapted without adding cases. Work solo in either case. Delegate when new cases are needed.

Apply the [coding conventions](../../references/coding-conventions.md) to code edits. For database migrations, apply the [migration guidance](../../references/database-migrations.md) during implementation and verification. Include the relevant guidance in each assignment.

## Work solo

Implement the change and adapt existing tests as needed. If you discover a need for new cases, switch to delegation and include the work already in progress in the handoff.

## Delegate and review in order

Use two subagents that inherit your model. Give both the same short brief covering the requested behavior, scope, and relevant edge cases. Apply the [shared review guidelines](../../references/review-guidelines.md) to both reviews.

1. **Production implementation.** Assign ownership of production code. Ask for the changes and focused check results at handoff.
2. **Production review.** Review the diff against the brief and the [production review criteria](../../references/review-guidelines.md#production-review). Send findings back to the production agent and recheck fixes before starting test implementation.
3. **Test implementation.** Assign ownership of test code. Provide the test design guidance and relevant production changes. Ask the agent to derive expected outcomes from the brief, exercise supported interfaces, and report cases and check results at handoff.
4. **Test review.** Review the diff against the brief and the [test review criteria](../../references/review-guidelines.md#test-review). Send findings back to the test agent and recheck fixes. Route production defects through the production agent and production review before rechecking affected tests.

## Verify and close

After any required reviews pass, run focused checks on the combined changes yourself. Use the [docs skill](../docs/SKILL.md) to make any warranted updates to maintained documentation. Summarize the change, check results, and material coverage gaps or risks.
