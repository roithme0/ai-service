---
name: docs
description: Write, edit, consolidate, or review maintained repository documentation such as READMEs, guides, and ADRs. Also use when a code change may require documentation updates. Excludes temporary project artifacts and document formatting.
---

# Docs

Use the implementation as the primary source for current behavior. Keep maintained docs concise and limited to essential, repository-specific guidance readers need beyond what the code already explains.

## Workflow

1. Identify the audience, what readers need to do or understand, and where that information belongs in the existing docs. Verify claims about current behavior against the implementation and tests.
2. Write, revise, or consolidate the requested material using the repository's structure and terminology. Update an existing page when it already owns the topic. For review-only requests, report inaccuracies and gaps.
3. Check links, command prerequisites, working directories, consistency with the implementation, and duplication. Use manual review and any relevant documentation checks already available in the repository as the only prose validation tools.

## When code changes

Update maintained docs only to correct inaccurate guidance or add essential, lasting guidance readers need to complete a task or understand a contract. Make the smallest edit where the topic already lives. Leave docs untouched if neither condition applies.

## Writing rules

- Give each topic one home. Link to upstream guides and generated API references for details they already cover.
- Prefer short sections, lists, tables, or small diagrams where they help. Omit filler and empty sections.
- State the working directory and prerequisites for commands. Omit secrets.
- Describe current behavior and label any proposals explicitly. Preserve accepted ADR rationale without inventing historical reasons. Record changed decisions in a new ADR and link both records as superseded and superseding.

## Keep out of maintained docs

- Exhaustive file lists, copied source code, and handwritten copies of generated API references.
- Routine implementation choices, task logs, PR summaries, and speculative pages for features or procedures that do not exist.
- Temporary plans, concepts, specs, and unfinished designs. Keep maintained docs free of links, citations, and dependencies on [temporary artifacts](../../references/temporary-artifacts.md).
- One-time rollout, cutover, or migration instructions that expire after deployment. Use release notes or task artifacts where appropriate.
