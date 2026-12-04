---
name: orchestrate-delivery
description: Coordinate spec preparation, production delivery, and test delivery through sequential milestone reviews. Use only when the user explicitly requests orchestrate-delivery or the spec-driven delivery workflow.
---

# Orchestrate Delivery

## Sub-agent assignments

Launch each agent by ID with the newest available model in its listed family. Assign the corresponding skill.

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

- Assign Production Spec. Resolve material decisions within the authorized scope and escalate other material decisions to the user. Approve the production spec before assigning Test Spec.
- Give Test Spec the approved production spec and scope. Resolve behavior questions against the production spec before accepting the test cases.
- With both specs ready, write the plan in `plans/` using the [milestone plan template](assets/milestone-plan-template.md). List milestones in delivery order. Reference criteria and cases by ID only. Use one milestone if the whole slice can be handed off together.
- Before delivery, check that every in-scope criterion has a test case or documented coverage gap and every case has a milestone.

## Deliver and review production

- Give Production Delivery one milestone at a time, with the approved production spec and plan. Then give Production Review the spec, milestone, and handoff to review the production changes.
- After every Production Delivery handoff, including later corrections, update the milestone's changed-test list in the plan. Keep the tests reported across all its handoffs. Record `None` if the list is empty.
- Send findings to Production Delivery and have Production Review recheck the fixes. Advance only after the milestone passes.

## Deliver and review tests

- Once all production milestones pass review, give Test Delivery one milestone at a time in plan order. Include the test spec, assigned case IDs, relevant production changes, and changed-test lists from the relevant plan entries.
- Give Test Review the test spec, case IDs, and Test Delivery handoff. Send findings to Test Delivery and have Test Review recheck the fixes. Advance only after the milestone passes.
- Route production defects through Production Delivery and Production Review. Give Test Delivery the updated plan entry before rechecking affected tests.

## Handle spec revisions

- Resolve changes to approved behavior with the same authority as the original decision. Ask Production Spec to revise the affected requirements. Approve the revision before assigning Test Spec to update affected cases.
- Reconcile milestone references and dependencies with the revised specs. Reopen affected milestones for delivery and review in production-first order. Keep unaffected approvals.

## Validate the combined changes

- Once all production and test reviews pass, run the smallest set of existing checks that covers the affected areas together on the final implementation and tests.
- Route failures caused by the slice through the relevant delivery and review steps above. Rerun affected checks and report blockers.

## Update documentation and close

- After final validation passes, give Documentation the approved production spec, final implementation, and tests. Documentation owns all maintained doc changes and reports updates and checks, or confirms none were needed.
- Resolve or explicitly accept each remaining coverage gap within the authorized scope. Escalate other gap decisions to the user.
- After the Documentation handoff, report the outcome, final checks, documentation results, reasons for accepting any coverage gaps, and remaining risks.
