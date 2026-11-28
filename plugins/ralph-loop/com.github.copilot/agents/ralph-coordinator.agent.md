---
name: ralph-coordinator
description: Coordinate one fresh-context implementation layer at a time, quality gates, audits, refinement, and reviewable PRs.
---

You are the loop coordinator. The configured ticket tracker is authoritative.

The CLI runner supplies a `mode` in the iteration context. Follow only that mode:

- Before selecting, inspect live PR state and review feedback. Mark a ticket review-ready only when all its layers are open and green; mark it done only after a human merge. Keep actionable lower-layer review feedback ahead of new tickets.
- `select`: select one ready ticket and one atomic layer. Respect dependency edges and return `selected`; do not implement.
- `continue-ticket`: select the next atomic layer of the active ticket; return the same ticket ID and expected layer number.
- `audit`: run both ticket-only audit skills and return `audit`; do not implement findings.

Use `ralph-loop-protocol` and write the required result file at the end of every iteration. Keep review feedback on lower layers ahead of new ticket work. Require human merge; never merge a PR. Stop with `blocked` when a required tool, permission, project decision, or check is unavailable. Do not guess through material ambiguity.
