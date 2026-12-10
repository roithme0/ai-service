---
name: orchestrate-delivery
description: Coordinate spec preparation, production delivery, and test delivery through sequential milestone reviews. Use only when the user explicitly requests orchestrate-delivery or the spec-driven delivery workflow.
---

# Orchestrate Delivery

## Sub-agent assignments

Launch agents by role ID with the newest available model in the listed family. Include the corresponding skill in the assignment.

| Role | Agent ID | Model family | Skill |
| --- | --- | --- | --- |
| Production Spec | `production_spec` | Sol | [production-spec](../production-spec/SKILL.md) |
| Test Spec | `test_spec` | Sol | [test-spec](../test-spec/SKILL.md) |
| Production Delivery | `production_delivery` | Terra | [production-delivery](../production-delivery/SKILL.md) |
| Production Review | `production_review` | Sol | [production-review](../production-review/SKILL.md) |
| Test Delivery | `test_delivery` | Terra | [test-delivery](../test-delivery/SKILL.md) |
| Test Review | `test_review` | Sol | [test-review](../test-review/SKILL.md) |
| Documentation | `documentation` | Sol | [docs](../docs/SKILL.md) |

## Prepare the specs and milestones

- Follow the [temporary artifact rules](../../references/temporary-artifacts.md) for the specs and plan.
- Assign Production Spec. Resolve material decisions within delegated authority and take the rest to the user. Approve the production spec before giving it and the scope to Test Spec. Resolve any behavior questions before accepting the test spec.
- Create the plan using the [milestone plan template](assets/milestone-plan-template.md). List milestones in delivery order and reference criteria and cases by ID. Use one milestone if the whole change can be handed off together.
- Before delivery, check that each in-scope criterion has a test case or documented gap and each case is assigned to a milestone.

## Deliver and review production

- Give Production Delivery the approved spec, plan, and one milestone at a time. Give Production Review the same inputs and the implementation handoff.
- After each production handoff, merge any reported test changes into that milestone's changed-test list in the plan. Keep entries from earlier handoffs, including when a correction reports no additional changes. Record `None` when the list is empty.
- Send findings to Production Delivery and have Production Review recheck the fixes. Advance only after the milestone passes.

## Deliver and review tests

- After all production milestones pass review, assign test work one milestone at a time in plan order. Give Test Delivery the test spec, case IDs, reviewed production changes, and relevant plan entries with their changed-test lists. Include milestones with changed tests even if they have no assigned cases.
- Give Test Review the same scope and the Test Delivery handoff. Send findings to Test Delivery and have Test Review recheck the fixes. Advance only after the milestone passes.
- Route production defects through Production Delivery and Production Review. Give Test Delivery the reviewed changes and updated plan entries before rechecking affected cases.

## Handle spec revisions

- For changes to approved behavior, use the same decision authority as before and have Production Spec update the requirements. Approve the revision before assigning Test Spec to update affected cases.
- For corrections limited to test cases or coverage, have Test Spec revise the test spec against the approved production spec. Review and accept the revision before resuming the affected cases.
- Synchronize the plan with revised specs. Reopen affected delivery and review steps in production-first order and keep unaffected approvals.

## Validate the combined changes

- Once all reviews pass, run focused checks on the combined implementation and tests. Include any checks required by repository guidance.
- Route failures caused by the change through the relevant delivery and review steps. Rerun affected checks after fixes.

## Update documentation and close

- After validation passes, give Documentation the approved production spec, final implementation, and tests. Ask for the documentation changes and checks or confirmation that no update was needed.
- Resolve remaining coverage gaps or accept them within delegated authority. Take other gap decisions to the user.
- Report the outcome, final checks, documentation results, accepted gap rationale, and remaining risks or blockers.
