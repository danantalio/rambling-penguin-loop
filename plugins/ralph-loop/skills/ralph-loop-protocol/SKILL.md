---
name: ralph-loop-protocol
description: Defines the machine-readable result contract between the Ralph coordinator and the CLI runner.
---

# Iteration result contract

At the end of each fresh CLI iteration, write one JSON object to `.ralph/iteration-result.json`. The runner removes stale result files before starting and validates the new file before acting on it.

Use exactly one `status`, selected by the runner's current mode:

- `select` or `continue-ticket`: return `selected` with `ticket_id`, `ticket_title`, and positive integer `layer`. The runner creates the branch and supplies its base.
- `implement` or `fix`: return `ready` with `ticket_id`, `ticket_title`, `layer`, boolean `ticket_complete`, `risk` (`clear` or `uncertain`), `commit_title`, `pr_title`, and `pr_body`. `ticket_complete` means no implementation layers remain; the tracker status is review-ready, not done, until a human merges. Include `phase_changed: true` when the work changes phase. Do not claim checks passed; the runner executes every configured check.
- `audit`: return `audit` after both ticket-only audits have submitted candidates to the configured tracker.
- `refine`: return `refined` after every candidate has been promoted, linked as duplicate/superseded, or marked obsolete with evidence.
- Any mode: return `blocked` with a concrete `reason` when work requires a human decision, permission, missing prerequisite, or unresolved check.
- `select` or `continue-ticket`: return `complete` only when the configured tracker has no eligible work remaining.

The runner treats all result fields as untrusted data and never evaluates them as code. It owns branches, check execution, commits, pushes, pull requests, and loop state. Agents must not perform those operations. Check commands come only from the owner's validated `.ralph/config.json`.
