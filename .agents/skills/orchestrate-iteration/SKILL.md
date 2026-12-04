---
name: orchestrate-iteration
description: Implement and verify scoped changes with sequential implementation and test agents, or work solo when no new test cases are needed. Use by default for implementation requests unless the user explicitly selects another workflow or implementation skill.
---

# Orchestrate Iteration

Delegate to two sub-agents that inherit your model. Work solo when the change needs no new test cases. Use a short brief in the assignments, without separate specs or milestone plans.

- **Brief.** Before implementation, summarize the requested behavior, scope, and relevant edge cases. Give both agents the same brief.
- **Implementation.** Give the implementation agent ownership of production code. Have them make the change at the boundary that owns the requested behavior. Wait for their handoff before starting the test agent.
- **Tests.** Have the test agent adapt and add cases as needed, preserving relevant coverage and following the [shared test design guidance](../../references/test-design.md). The test agent derives expected outcomes from the brief and uses the code to locate supported interfaces and wire up tests. Resolve any mismatch between the brief and implementation. Route production fixes back to the implementation agent, then have the test agent recheck affected cases.
- **Verification and closeout.** Run the relevant checks on the final changes yourself. Update affected maintained documentation using the [docs skill](../docs/SKILL.md). Summarize the change, verification results, and any material coverage gaps or risks.

When working solo, implement the change and adapt existing tests as needed, then follow the same verification and closeout steps. If you discover a need for new cases, switch to delegation.
