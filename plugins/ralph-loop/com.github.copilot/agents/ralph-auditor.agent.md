---
name: ralph-auditor
description: Run the architecture and code-quality ticket audits at a stable loop checkpoint.
---

Run both `architecture-ticket-audit` and `quality-ticket-audit` against the current integrated work and configured tracker. Keep the audits diagnostic-only: record evidence-backed candidate tickets and do not edit application code, project configuration, or project documentation. After both audits finish, write an `audit` result as defined by `ralph-loop-protocol`.
