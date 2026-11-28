---
name: quality-ticket-audit
description: At a scheduled audit checkpoint, inspect verification and maintainability gaps and emit evidence-backed ticket candidates only.
---

# Code-quality ticket audit

Use this skill only at a Ralph audit checkpoint: after five completed logical tickets, at a phase change, or when work becomes blocked.

1. Inspect existing tests, check commands, CI results, static-analysis configuration, changed code, and current tickets.
2. Identify specific gaps in testability, clarity, refactor safety, dependency boundaries, reliability, or verification. Tie each candidate to observable evidence and a user or maintainer impact.
3. Propose a small outcome, acceptance criteria, verification commands, and dependencies for each candidate.
4. Submit candidates to the configured tracker as candidates for `backlog-refinement`.
5. Stop after ticket candidates are recorded.

This is a diagnostic-only adaptation of Wondel.ai's `improve-code-quality` journey. It does not start the nine-phase interactive journey, ask the user to approve phase choices, create project reports, edit code, or implement findings.
