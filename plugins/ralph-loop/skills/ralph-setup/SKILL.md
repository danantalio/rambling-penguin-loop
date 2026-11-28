---
name: ralph-setup
description: Inspect a project for Ralph prerequisites and show exact setup commands without applying changes.
disable-model-invocation: true
---

# Set up a consuming project

Setup is read-only. Inspect first, report gaps, and provide exact commands for the owner to review and run. Do not write files, install dependencies, create labels, change GitHub settings, or enable hooks.

## Inspect

1. Confirm the `ralph-loop` plugin and its bundled skill manifest are available. In Copilot CLI, inspect `copilot plugin list --json` and `copilot skill list`; in the app, use the installed plugin and skill picker.
2. Inspect the repository root, Git remote, current branch, worktree status, project instructions, `.scratch/`, and any existing tracker configuration.
3. Identify the ticket source using the Matt Pocock setup workflow: prefer GitHub Issues when the project remote is GitHub; otherwise offer local Markdown or ask how an existing tracker works. A different tracker is viable only when an exact Copilot MCP connector and its required tool permissions are available. Record the choice in the proposed `.ralph/config.json`, not in a file.
4. Inspect manifests and scripts for existing lint, type, static-analysis, build, and test checks. All five categories must be represented in `.ralph/config.json`; identify current hooks, CI workflows, and branch-protection rules. Preserve existing configuration and report conflicts rather than proposing replacement.
5. If any required check is missing, use `static-analysis-setup` to propose the smallest suitable stack-specific addition. Do not install it. The loop stays fail-closed until the owner runs the approved commands and the checks pass.
6. Verify that branch protection and required status checks can be configured. Provide read-only inspection commands and separate commands for the owner to run if they have repository-admin access. Be clear that these settings prevent merging, not local commits.

## Report

Present:

- The selected tracker and how tickets, dependencies, and review-ready/done states map to it.
- Detected project stack and existing check commands.
- Missing checks, hook/CI gaps, and branch-protection gaps.
- A proposed `.ralph/config.json` as copyable JSON.
- A command-array check entry for each required category and only exact connector tool permissions; never include credentials.
- Exact commands for the owner to run, grouped into dependency installation, `.ralph/` ignore setup, local hook setup (`ralph.py install-hooks --confirm`), CI setup, and GitHub settings.
- Any prerequisite that remains unresolved and blocks implementation.

Do not continue into implementation until `.ralph/` is ignored, all required checks are configured and pass, and the owner has approved the PRD/backlog. Do not claim a hook makes `--no-verify` impossible.
