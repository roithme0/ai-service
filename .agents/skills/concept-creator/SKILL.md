---
name: concept-creator
description: Develop a pitch into a temporary Markdown concept in `.concepts/` by discussing one open question or decision at a time.
---

# Concept Creator

When the user starts a concept session, create the outline and update the same file as the discussion evolves. Implementation requires separate authorization.

1. Identify the target repository root and read applicable instructions, code, and documentation. Look across repositories when the concept depends on them.
2. Create a short Markdown outline following the [temporary artifact rules](../../references/temporary-artifacts.md). Use the repository's naming convention, or `<short-kebab-title>.md`. Capture the problem, goal, and open questions.
3. Discuss one item at a time. Follow the user's choice of topic or prioritize the decision that most affects the direction or unblocks later work. Give relevant context and tradeoffs, then wait for the user's input.
4. Let the user settle material decisions. Keep ambiguous or provisional points open and ask a focused follow-up when needed. Update the concept with decisions, findings, and open or deferred items. Recap each settled decision in chat and ask the next question when appropriate.
5. Before finalizing, check for contradictions and missed material questions. Discuss unresolved items the user hasn't deferred. Share the concept path, a brief summary, and your assessment of readiness, including any open or deferred items. Invite the user to accept the concept or reopen the discussion.

## Shape the concept

- Use the repository's concept style where applicable.
- Include scope, direction, alternatives, ownership, integration impact, and risks where material.
- Distinguish findings, assumptions, proposals, and agreed decisions.
- Replace stale conclusions as decisions change.
- Include implementation detail only where it explains feasibility, a tradeoff, or an integration boundary.
- Keep any implementation-ready spec separate from the concept.
