# Runner configuration

The CLI runner reads `.ralph/config.json`. Keep `.ralph/` ignored by Git; it contains the local tracker configuration, hook runner, iteration output, and resumable state.

```json
{
  "version": 1,
  "repository": "OWNER/REPOSITORY",
  "base_branch": "main",
  "remote": "origin",
  "branch_prefix": "ralph",
  "ticket_source": {
    "kind": "github-issues",
    "repository": "OWNER/REPOSITORY"
  },
  "copilot": {
    "command": "copilot",
    "allow_tools": ["write"]
  },
  "checks": [
    { "name": "lint", "category": "lint", "command": ["npm", "run", "lint"] },
    { "name": "types", "category": "types", "command": ["npm", "run", "typecheck"] },
    { "name": "static analysis", "category": "static-analysis", "command": ["npm", "run", "analyze"] },
    { "name": "build", "category": "build", "command": ["npm", "run", "build"] },
    { "name": "tests", "category": "test", "command": ["npm", "test"] }
  ]
}
```

Replace the example commands with the repository's real checks. Every category is required: `lint`, `types`, `static-analysis`, `build`, and `test`. If a category genuinely does not apply, resolve that during setup rather than silently omitting it. Commands are argument arrays, not shell strings. Use a project script for a compound check.

`ticket_source` identifies the approved tracker. For local Markdown, use a project-relative `relative_path` and keep those files in the normal Git workflow. The Copilot `allow_tools` list accepts `write` and exact MCP server/tool rules only; add only the tracker tools that the selected connector actually exposes. Broad shell permissions, wildcards, `--allow-all`, and `--yolo` are rejected or never passed by the runner. Do not put credentials in this file; use the tracker's normal authenticated connector.

Run the read-only preflight and the configured checks with:

```sh
python3 scripts/ralph.py doctor --project /path/to/project
python3 scripts/ralph.py check --project /path/to/project
```

After review, install the optional local commit hook explicitly:

```sh
python3 scripts/ralph.py install-hooks --project /path/to/project --confirm
```

The hook does not replace CI or branch protection and can be bypassed deliberately. The runner itself always executes the configured checks before its own commits.
