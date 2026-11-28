# Workflow guide

## One-time setup

1. Install the `ralph-loop` plugin in the Copilot app or CLI.
2. Run `ralph-setup` in the consuming project. It inspects the tracker, available skills, checks, Git hooks, CI, and branch protection. The CLI runner publishes GitHub pull requests with `gh`; configure a GitHub repository remote.
3. Review its report and run the exact setup commands you approve. Setup itself is read-only. Missing required checks block implementation; new stack-specific tooling requires your approval.
4. Approve the project PRD and initial ticket backlog once.
5. Run `scripts/ralph.py doctor`, review the exact check list, and start `scripts/ralph.py run` from the plugin clone.

The tracker configured by the setup skill is authoritative for ticket status and dependencies. `.ralph/` must be ignored by Git; it stores local configuration, resumable loop state, and the optional hook runner.

## Iteration protocol

The coordinator selects one ready ticket and one atomic layer. The executor implements only that layer, using TDD and project conventions. The runner independently executes every configured local check and creates a single-purpose commit only after they pass. An optional installed local hook gates ordinary commits; required remote checks must also pass before the next layer starts.

The coordinator opens each layer incrementally. In the app, use native stack operations when available. In CLI-only environments, use a conventional dependent-PR chain when native stack metadata is unavailable. The base of each new layer is the previous pushed layer. Never force-push or merge automatically.

The reviewer checks the diff against the ticket and acceptance criteria. A ticket becomes review-ready when all its layers are open and green, and done only after a human merge. The loop may continue through the approved backlog while review is pending. If actionable feedback arrives on a lower layer, stop selecting new tickets, fix that layer, and revalidate descendants from bottom to top.

## Audit and refinement

Run ticket-only architecture and code-quality scouts after every five completed logical tickets, at phase changes, and when work becomes blocked. Stop dispatching implementation work and reach a stable integrated state before an audit.

Scouts do not edit code or write standalone reports. Each candidate contains evidence, impact, and acceptance criteria. The refiner then re-checks relevance, dependencies, and overlap with current work. It may reprioritize or promote a valid candidate and mark stale tickets obsolete with a reason; it never deletes tickets or implements findings.

Impeccable is used only when a ticket changes user-facing UI. Skip it for backend-only work.

## Quality and stop rules

Required lint, type, static-analysis, build, and test checks must be configured before implementation commits. If a project lacks an appropriate analyzer, the setup flow proposes a stack-specific option and exact installation/configuration commands, then waits for the project owner to run approved commands.

The runner stops when the tracker has no eligible work, a blocker needs human input, three consecutive fix/check cycles fail, the user cancels, or a required tool/permission is unavailable. It preserves state for explicit resumption and has no total layer limit.

Hooks cannot prevent deliberate bypass such as `git commit --no-verify`. CI and branch protection can prevent merging a failing change, not creating a local commit. The workflow never describes this as an absolute local guarantee.

## PR consolidation

After the loop has no eligible work, contiguous clear-risk layers may be consolidated with `ralph.py consolidate --confirm`. The command re-reads live PR state, preserves any PR with review activity, retargets the top layer, waits for aggregate checks, then closes superseded lower PRs with a reference to the retained PR. Uncertain-risk layers remain separately reviewable. Consolidation never merges; a human merges every PR.
