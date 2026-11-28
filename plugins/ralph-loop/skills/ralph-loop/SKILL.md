---
name: ralph-loop
description: Start and supervise the sequential, quality-gated Ralph workflow for an approved project backlog.
disable-model-invocation: true
---

# Run the Ralph loop

Use this skill only when the user explicitly starts or resumes the loop.

## Start conditions

1. Run `ralph-setup` if the project has no validated `.ralph/config.json`.
2. Require a clean worktree for a new run, a reachable ticket source, an ignored `.ralph/` directory, a configured base branch, and all five required check categories.
3. If the project has no approved PRD and backlog, use `grill-with-docs`, `to-spec`, and `to-tickets`. Show the complete plan and wait for one approval before code changes.
4. Require the runner's resumable state to be valid. If it is missing or malformed, stop and explain the recovery options.

## Iteration

1. Select one ready ticket from the configured tracker. Respect its blocking edges and the current PR stack.
2. Work one atomic layer at a time. Aim for a complete logical unit near the soft 1,000 changed-line target; split a ticket into multiple sequential layers when that improves reviewability.
3. Use TDD and repository checks. For UI work, use Impeccable; skip it for backend-only work.
4. The runner executes every configured lint, type, static-analysis, build, and test check before its own commit. Never install a new analyzer or alter project configuration without the owner's approval.
5. Commit only the verified layer. Create its PR incrementally and base the next layer on the previous layer's pushed branch. Use native GitHub stack operations in the app when supported; use a conventional dependent-PR chain in CLI-only environments when native stack metadata is unavailable.
6. Require remote checks to pass before starting the next layer. The runner never merges.
7. Mark a ticket review-ready when all its layers are open and green. Mark it done only after a human merge. Continue through the approved backlog while review is pending.
8. Before each new ticket, inspect review feedback on existing layers. If a lower layer has actionable feedback, stop selecting new tickets, fix that layer, and revalidate descendants from bottom to top. Ask the user when feedback is ambiguous.

## Audits and refinement

Run `architecture-ticket-audit` and `quality-ticket-audit` after every five completed logical tickets, at phase changes, and when work becomes blocked. Reach a stable integrated state before auditing. Audits produce evidence-backed ticket candidates only; they do not edit code or create separate reports.

After each audit, run `backlog-refinement`. Re-check candidate relevance, acceptance criteria, blockers, and overlap with active work. Promote or reprioritize relevant candidates; mark stale tickets obsolete with a reason. Never delete a ticket or implement an audit finding during refinement.

## Stop conditions

Stop when the tracker has no eligible tickets, a blocker needs human input, three consecutive fix/check cycles fail, the user cancels, or a required tool or permission is unavailable. Preserve runner state for explicit resumption; use `--resume` after resolving a blocked state. Contiguous clear-risk PR layers may be consolidated with the runner's guarded `consolidate --confirm` command. Do not impose a total layer cap and do not merge any PR.
