---
name: ai-setup-sync
description: Initialize, check, or sync a repository's shared Codex skills, references, sub-agents, and configuration from ai-setup.
---

# Sync AI setup

Run in the receiving repository and write only there. The user brings improvements back to ai-setup manually.

Use the pushed default branch of `https://github.com/roithme0/ai-setup.git` as the source for comparing and applying setup artifacts. An override requires an explicit instruction to compare or pull setup artifacts from a different source or ref.

## 1. Pin the source and compare

- **Source and target.** Read the receiving repository's instructions and [sync record](#sync-record). For a routine sync, query the GitHub remote for its current default branch and fetch it before comparing artifacts. For an explicit override, resolve the requested source and ref and fetch as needed. Pin the resulting commit for the entire sync. Preserve the receiving repository's branch, index, and Git configuration. If resolution or fetching fails, stop and report that the check could not complete.
- **Baseline.** Use the recorded commit if it matches the target or is an ancestor, even when the source location changes. With no record, use the first-run comparison. If a recorded commit is unavailable or outside the target's history, explain why and ask before switching to the first-run comparison.
- **Scope.** Compare repository-relative paths under `.agents/` and `.codex/`, excluding `.agents/ai-setup-sync.json`. Review skills and their supporting files path by path.
- **Content comparison.** Treat CRLF and LF as equivalent in text comparisons across the baseline, target, index, and working tree. Ignore line-ending-only differences entirely. Skip writes for files that differ only in line endings, and omit those differences from reviews, approval requests, and summaries.
- **Local state.** Compare the affected working-tree paths with the baseline and target. Check staged, unstaged, and untracked state. Skip writes where the working tree already matches the target.

### First run

Compare the local setup directly with the pinned snapshot. Ask which version to keep for differing files present on both sides. Keep local-only files by default and offer upstream-only standalone artifacts as optional additions. Apply the dependency checks below. If a replacement drops a link and the former target appears unused, ask before removing it.

## 2. Build the change list

| What changed | What to propose |
| --- | --- |
| Upstream updated an installed artifact | Update files that match their baseline versions and include newly added supporting files. Review each removed supporting file for consumers. If a local file differs from both versions, show the difference and ask which to use. |
| An adopted or updated artifact adds a link | Include missing dependencies from the pinned source and follow their links. If a target is unavailable or the local copy conflicts with the dependency, show the chain and ask for a decision. |
| An accepted update drops a link | Keep the former target if any retained artifact still uses it. With a baseline, propose cleanup only if the file matches it and has no remaining consumers. Ask about local differences or unclear usage. |
| Upstream added or removed a standalone artifact since the baseline and a local change would result | Report it and ask whether to add or remove it. Apply the dependency rule for a newly required addition. Ask about a standalone upstream removal even if an update also drops its last link. |
| An artifact exists on one side with no relevant upstream or dependency change | Leave it as is. |

### Check what would break

- **Within the setup.** Check relative paths and sub-agent IDs against the planned result, including files kept at their current versions. Block actions that would break a retained artifact's reference until the dependency is resolved.
- **Outside the setup.** Before updating, moving, or removing an artifact, check consumers such as the root `AGENTS.md`, project configuration, and scripts. If a reference would break, show the artifact, consumer path, reference, and decision needed. Block the action until the user resolves it. Leave consumer files outside the sync scope for the user to edit.
- **Renames.** Review the old path as a removal and the new path as an addition. Show the actions together.

## 3. Present the plan and apply

1. **Present.** Put the complete [review report](#review-report-format) directly in your chat reply before asking for decisions or approval. End a check-only request with the report.
2. **Approve.** Get approval before changing artifacts or the record. An instruction to apply a specific subset approves that subset. Recheck dependencies and consumers when decisions change the plan, and ask about any new actions. If the user defers a decision, offer to apply independent changes with satisfied dependencies.
3. **Apply.** Recheck affected paths for edits since review and revisit the plan if needed. Check paths and symlinks, then apply only approved changes. Copy additions and replacements byte for byte from the pinned commit via Git or a commit-addressed raw download.
4. **Verify.** Check copied bytes, dependency references, and the local diff against the approved plan.
5. **Record completion.** After the final decisions are approved and verification passes, create or advance the sync record to the pinned commit. This applies when the user chooses to adopt zero changes and when the sync uses an explicit override. If decisions are deferred, application is interrupted, or verification fails, preserve the existing record and report any partial changes. At the next sync, use the recorded baseline and the current working tree, including any changes already applied.

### Review report format

Write the metadata and every table row inline in the same chat reply as the decision request. Keep the report in chat. Do not write a separate review file or replace the tables with a link, prose summary, or path count.

Start with one line showing the source, any explicit override, the resolved ref, the pinned commit, and the baseline commit (or `first-run comparison`). Use the sections below in order and omit empty sections. If there are no differences in scope, say so in one line.

1. **Needs your decision** for choices, conflicts, and blocked changes.
2. **Proposed changes** for actions awaiting plan approval.
3. **Keep as is** for differences surfaced by this review that require no action, or that the user has decided to retain.

Use the table below for each section. On a first run include every differing path after applying the content comparison rule. On routine runs include differences affected by the current review and its dependencies. Give each path its own row, including optional additions. Group related rows together.

| Path | Local → upstream | Decision or action |
| --- | --- | --- |
| One row per repository-relative path | Summarize the concrete change in behavior or content. Use `Absent` for a missing side. | Give the choice or action, affected dependencies or consumers, and any staged differences the action would affect. |

Add a short unified diff below the table when a decision depends on exact wording or configuration. Keep prose for details the tables cannot express.

Report the sync outcome in one line with the number of artifact paths changed and the sync record status (`created`, `advanced`, or `unchanged`). Give the recorded commit when creating or advancing the record.

## Sync record

Store only these fields in `.agents/ai-setup-sync.json` in the receiving repository.

| Field | What to record |
| --- | --- |
| `source` | Source used for the last completed, approved review. |
| `ref` | Resolved ref used for that review. |
| `last_reviewed_commit` | Full commit ID from that review. |
