---
name: test-spec
description: Derive regression test cases from an approved production spec. Use only for Test Spec assignments in the Orchestrate Delivery workflow.
---

# Test Spec

- Derive expected outcomes from the approved production spec and existing contracts. Cover material outcomes, including failure, recovery, and compatibility where specified. Check supported interfaces for feasibility and apply the [test design guidance](../../references/test-design.md).
- Write the test spec using the [test spec template](assets/test-spec-template.md) and [temporary artifact rules](../../references/temporary-artifacts.md). Preserve IDs for unchanged cases during revisions. Leave fixtures and test code to Test Delivery.
- Route unresolved behavior questions to the orchestrator and record affected criteria as gaps until resolved.
- End the assignment by returning the spec path and any unresolved gaps or decisions.
