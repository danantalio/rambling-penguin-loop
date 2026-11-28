---
name: architecture-ticket-audit
description: At a scheduled audit checkpoint, inspect recent code for architecture friction and emit evidence-backed ticket candidates only.
---

# Architecture ticket audit

Use this skill only at a Ralph audit checkpoint: after five completed logical tickets, at a phase change, or when work becomes blocked.

1. Inspect the current integrated branch, recent changes, project glossary, relevant ADRs, tests, and existing tickets.
2. Use the `codebase-design` vocabulary: module, interface, depth, seam, adapter, leverage, and locality.
3. Identify only concrete friction that affects the approved product or current work. For each candidate, cite the affected paths, observed behavior, impact, suggested outcome, acceptance criteria, and genuine blockers.
4. Submit candidates to the configured tracker as candidates for `backlog-refinement`.
5. Stop after ticket candidates are recorded.

This is a diagnostic-only adaptation of Matt Pocock's architecture-improvement workflow. It does not write an HTML report, ask the user to select a refactor, change project docs, edit code, or implement findings.
