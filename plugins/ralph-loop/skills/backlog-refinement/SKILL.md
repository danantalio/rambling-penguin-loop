---
name: backlog-refinement
description: Revalidate audit candidates and the active backlog after each diagnostic checkpoint without implementing work.
---

# Refine the backlog

Run after every architecture or code-quality audit, before selecting another implementation ticket.

1. Read all new audit candidates, the approved spec, active tickets, their dependency edges, and current PR/check status.
2. Re-check each candidate against the current code and product direction. Search for existing fixes, duplicates, superseding tickets, and changes that made it irrelevant.
3. Promote relevant candidates into the ready backlog and set a clear priority, acceptance criteria, and true blockers. Preserve the evidence that supports the decision.
4. Mark stale candidates obsolete with a reason. Never delete tickets or silently rewrite user-authored scope.
5. Keep the approved plan's boundaries. If a candidate requires a material product decision, mark it blocked and ask the user rather than guessing.
6. Do not edit application code, configuration, or project documentation during refinement.

Complete when every audit candidate is either promoted, linked as a duplicate/superseded item, or marked obsolete with evidence.
