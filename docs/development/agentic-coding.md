# Agentic Coding

| Resource | Purpose |
| --- | --- |
| [AGENTS.md](../../AGENTS.md) | Coding rules, approval boundaries, and required validation. |
| [Skills](../../.agents/skills/) | Reusable workflows, including concept, spec, delivery, review, and Pydantic AI guidance. Read the relevant `SKILL.md` before use. |
| [Validation](../../.agents/validation/) | Shared checks used by manual commands, CI, and agent hooks. |
| [Hooks](../../.codex/hooks.json) | Codex adapter snapshots content before prompts and validates affected scopes on stop. |
| [Project configuration](../../.codex/config.toml) | Angular CLI, Playwright, and OpenAI documentation MCP connections. |

Review and trust hooks before relying on them. Relevant hooks perform [validation](change-validation.md), including contract freshness checks; unchanged discussion turns run none. Their commands invoke Node.js using absolute checkout paths; run validation manually if unavailable. Hook state and reports are gitignored under `.codex-validation/`.

Use the [iteration workflow](../../.agents/skills/orchestrate-iteration/SKILL.md) for scoped implementation. Use the [spec-driven delivery workflow](../../.agents/skills/orchestrate-delivery/SKILL.md) when explicitly requested. It coordinates production and test specifications, implementation, independent reviews, and documentation.

Follow the [temporary artifact rules](../../AGENTS.md#temporary-ai-artifacts) for concepts, plans, and specs.
