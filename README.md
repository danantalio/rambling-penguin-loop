# Rambling Penguin Loop

A Copilot plugin marketplace and CLI runner for a bounded, reviewable Ralph loop. The marketplace plugin supplies the workflow, curated skills, and Copilot agents; the runner starts fresh CLI iterations and preserves only resumable loop state.

## Install the plugin

In Copilot CLI:

```sh
copilot plugin marketplace add danantalio/rambling-penguin-loop
copilot plugin install ralph-loop@rambling-penguin-loop
```

In the Copilot app, add `https://github.com/danantalio/rambling-penguin-loop` as a marketplace in **Customize**, then install **Ralph Loop**.

## Run the CLI loop

The runner is intentionally explicit: it does not install project tools, edit project configuration, approve all CLI tools, or merge pull requests. Start with the `ralph-setup` skill in the consuming project. It inspects the project and prints the exact setup commands for you to review and run.

After setup, clone this repository if you do not already have it locally, then run:

```sh
python3 scripts/ralph.py doctor --project /path/to/your/project
python3 scripts/ralph.py run --project /path/to/your/project
```

The project must have `.ralph/config.json`, an ignored `.ralph/` directory, a clean Git worktree for a new run, and all required check categories configured. See [runner configuration](docs/CONFIGURATION.md). A blocked run can be resumed explicitly after resolving its `last_error`:

```sh
python3 scripts/ralph.py run --project /path/to/your/project --resume
```

The loop stops when the tracker has no eligible tickets, work is blocked, required local or remote checks remain red for three consecutive fix/check cycles, or you cancel it with Ctrl-C. There is no total layer cap.

The runner starts fresh `copilot` prompt-mode iterations and never passes `--allow-all` or `--yolo`. Give it only the exact MCP permissions required by the configured tracker; the runner always allows the write tool needed for source edits and the result file. The executor prepares one atomic layer and writes `.ralph/iteration-result.json`. The runner validates it, runs every configured check, then commits, pushes, opens a pull request, and waits for remote checks. The runner never merges.

## Workflow guarantees

- One implementation worker at a time; each pull-request layer starts from the previous layer's pushed branch.
- Required lint, type, static-analysis, build, and test commands gate runner-managed commits and are expected in CI. Install the optional local pre-commit hook with `ralph.py install-hooks`; it can be bypassed deliberately. Required CI and branch protection can block merging, not local commits.
- New stack-specific analysis tools require project-owner approval. Missing required checks block implementation commits.
- Architecture and code-quality audits emit evidence-backed ticket candidates only. A separate refiner validates relevance and may reprioritize/promote candidates or mark stale tickets obsolete; it never deletes tickets or implements findings.
- Impeccable runs only for user-facing UI work. Human reviewers merge; the loop never merges.
- Contiguous clear-risk PR layers may be consolidated after the aggregate diff and checks are verified. Uncertain-risk layers stay separately reviewable. Run `ralph.py consolidate --project /path/to/your/project --confirm` to request consolidation; this can retarget and close PRs, but never merges them.

Read [the operating guide](docs/WORKFLOW.md), [runner configuration](docs/CONFIGURATION.md), [upstream notices](THIRD_PARTY_NOTICES.md), and [pinned source revisions](UPSTREAMS.md) before enabling the loop in a project.

## Validate this repository

```sh
python3 -m unittest discover -s tests -v
python3 scripts/validate_plugin.py
```
