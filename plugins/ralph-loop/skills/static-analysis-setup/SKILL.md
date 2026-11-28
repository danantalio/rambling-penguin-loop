---
name: static-analysis-setup
description: Inspect existing static checks and propose minimal stack-specific analysis commands when a project lacks a required gate.
disable-model-invocation: true
---

# Propose static-analysis gates

This skill is read-only. It identifies what the project already uses and proposes additions; the project owner installs tools and applies configuration.

1. Read the project's manifests, scripts, lockfiles, CI, hooks, and existing contributor instructions.
2. Reuse existing linters, type checkers, analyzers, build commands, and tests. Do not duplicate an existing tool or replace project conventions.
3. If a required category is missing, identify one minimal candidate suited to the detected language and framework. State what it catches, the exact installation/configuration commands, and the expected check command.
4. Separate deterministic static checks from tests and build checks. Do not present a formatter as a substitute for static analysis or a test suite.
5. Ask the project owner to approve any dependency or configuration change. Do not run installation commands or edit files.
6. Keep implementation commits blocked until all required checks are configured and pass. Once configured, record the exact commands in `.ralph/config.json` and the project's CI plan.

The local hook gates ordinary commits. Required CI and branch protection gate merges. Neither makes a deliberate local hook bypass technically impossible.
