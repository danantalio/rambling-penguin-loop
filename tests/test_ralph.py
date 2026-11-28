import json
import sys
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import ralph


class ConfigValidationTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.project = Path(self.temporary_directory.name)
        self.plugin = self.project / "plugin"
        self.plugin.mkdir()
        (self.plugin / "plugin.json").write_text("{}", encoding="utf-8")

    def tearDown(self):
        self.temporary_directory.cleanup()

    def config(self):
        return {
            "version": 1,
            "ticket_source": {"kind": "local-markdown"},
            "base_branch": "main",
            "checks": [
                {"name": category, "category": category, "command": ["python3", "-V"]}
                for category in sorted(ralph.CHECK_CATEGORIES)
            ],
            "copilot": {"plugin_dir": str(self.plugin), "allow_tools": ["write"]},
        }

    def test_accepts_all_required_checks_and_exact_mcp_tools(self):
        config = self.config()
        config["copilot"]["allow_tools"].append("github-mcp-server(create_issue)")

        validated = ralph.validate_config(config, self.project, self.plugin)

        self.assertEqual(len(validated["checks"]), 5)
        self.assertEqual(
            validated["copilot"]["allow_tools"],
            ["write", "github-mcp-server(create_issue)"],
        )

    def test_rejects_missing_static_analysis_check(self):
        config = self.config()
        config["checks"] = [
            check for check in config["checks"] if check["category"] != "static-analysis"
        ]

        with self.assertRaisesRegex(ralph.RunnerError, "static-analysis"):
            ralph.validate_config(config, self.project, self.plugin)

    def test_rejects_broad_shell_permission(self):
        config = self.config()
        config["copilot"]["allow_tools"].append("shell(*)")

        with self.assertRaisesRegex(ralph.RunnerError, "exact MCP tool rules"):
            ralph.validate_config(config, self.project, self.plugin)

    def test_hook_installer_preserves_worktree_state_and_is_idempotent(self):
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        (self.project / ".gitignore").write_text(".ralph/\n", encoding="utf-8")
        (self.project / ".ralph").mkdir()
        (self.project / ".ralph" / "config.json").write_text(
            json.dumps(self.config()),
            encoding="utf-8",
        )

        self.assertEqual(ralph.install_hooks(self.project, confirmed=True), 0)
        self.assertEqual(ralph.install_hooks(self.project, confirmed=True), 0)

        self.assertTrue((self.project / ".githooks" / "pre-commit").is_file())
        self.assertTrue((self.project / ".ralph" / "runner.py").is_file())
        self.assertEqual(
            subprocess.run(
                ["git", "config", "--local", "--get", "core.hooksPath"],
                cwd=self.project,
                check=True,
                text=True,
                stdout=subprocess.PIPE,
            ).stdout.strip(),
            ".githooks",
        )
        hook = subprocess.run(
            [str(self.project / ".githooks" / "pre-commit")],
            cwd=self.project,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(hook.returncode, 0, hook.stderr)


class IterationProtocolTests(unittest.TestCase):
    def test_branch_name_is_safe_and_deterministic(self):
        self.assertEqual(
            ralph.safe_branch("Issue #42: Search", 2, "ralph"),
            "ralph/issue-42-search-layer-2",
        )

    def test_ready_result_requires_runner_metadata(self):
        result = {
            "status": "ready",
            "ticket_id": "42",
            "ticket_title": "Search",
            "layer": 1,
            "ticket_complete": True,
            "risk": "clear",
            "commit_title": "Add search",
            "pr_title": "Add search",
            "pr_body": "Implements #42",
        }

        ralph.validate_result_for_mode(result, "implement")

        result.pop("pr_body")
        with self.assertRaisesRegex(ralph.RunnerError, "pr_body"):
            ralph.validate_result_for_mode(result, "implement")

    def test_executor_cannot_report_selected_ticket_as_ready_for_another_layer(self):
        result = {
            "status": "ready",
            "ticket_id": "42",
            "ticket_title": "Search",
            "layer": 1,
            "ticket_complete": True,
            "risk": "clear",
            "commit_title": "Add search",
            "pr_title": "Add search",
            "pr_body": "Implements #42",
        }

        ralph.validate_result_for_mode(result, "implement")
        result["status"] = "selected"
        with self.assertRaises(ralph.RunnerError):
            ralph.validate_result_for_mode(result, "implement")

    def test_selected_layer_rejects_boolean_values(self):
        result = {
            "status": "selected",
            "ticket_id": "42",
            "ticket_title": "Search",
            "layer": True,
        }

        with self.assertRaisesRegex(ralph.RunnerError, "positive layer"):
            ralph.validate_result_for_mode(result, "select")

    def test_command_failures_are_reported_with_secrets_redacted(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            project = Path(temporary_directory)
            subprocess.run(["git", "init", "-q", str(project)], check=True)
            config = {
                "checks": [
                    {
                        "name": "static analysis",
                        "command": [
                            sys.executable,
                            "-c",
                            "print('api_key=private-value'); raise SystemExit(1)",
                        ],
                    }
                ]
            }

            failures = ralph.run_checks(project, config)

        self.assertEqual(len(failures), 1)
        self.assertIn("[REDACTED]", failures[0]["output"])
        self.assertNotIn("private-value", failures[0]["output"])

    def test_runner_rejects_check_commands_that_modify_the_staged_tree(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            project = Path(temporary_directory)
            subprocess.run(["git", "init", "-q", str(project)], check=True)
            source = project / "source.txt"
            source.write_text("before\n", encoding="utf-8")
            config = {
                "checks": [
                    {
                        "name": "mutating check",
                        "command": [
                            sys.executable,
                            "-c",
                            "from pathlib import Path; Path('source.txt').write_text('after\\n')",
                        ],
                    }
                ]
            }

            failures = ralph.run_gated_checks(project, config)

            self.assertEqual(source.read_text(encoding="utf-8"), "after\n")
            self.assertTrue(any(failure["name"] == "check immutability" for failure in failures))
            self.assertNotEqual(
                subprocess.run(
                    ["git", "rev-parse", "--verify", "HEAD"],
                    cwd=project,
                    check=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                ).returncode,
                0,
            )


class RunnerLoopTests(unittest.TestCase):
    def test_runner_commits_only_after_local_gates_and_persists_completion(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            project = Path(temporary_directory)
            subprocess.run(["git", "init", "-q", str(project)], check=True)
            subprocess.run(
                ["git", "config", "user.name", "Runner Test"],
                cwd=project,
                check=True,
            )
            subprocess.run(
                ["git", "config", "user.email", "runner-test@example.invalid"],
                cwd=project,
                check=True,
            )
            (project / ".gitignore").write_text(".ralph/\n", encoding="utf-8")
            subprocess.run(["git", "add", ".gitignore"], cwd=project, check=True)
            subprocess.run(["git", "commit", "-qm", "Initial"], cwd=project, check=True)
            subprocess.run(
                ["git", "branch", "-M", "main"],
                cwd=project,
                check=True,
            )
            subprocess.run(
                ["git", "remote", "add", "origin", "https://example.invalid/test/repo.git"],
                cwd=project,
                check=True,
            )
            (project / ".ralph").mkdir()
            config = {
                "version": 1,
                "ticket_source": {"kind": "local-markdown"},
                "base_branch": "main",
                "remote": "origin",
                "checks": [
                    {
                        "name": category,
                        "category": category,
                        "command": [sys.executable, "-c", "pass"],
                    }
                    for category in sorted(ralph.CHECK_CATEGORIES)
                ],
                "copilot": {"allow_tools": ["write"]},
            }
            calls = 0

            def fake_iteration(workspace, mode, state, runner_config):
                nonlocal calls
                calls += 1
                if mode == "select":
                    result = (
                        {
                            "status": "selected",
                            "ticket_id": "T-1",
                            "ticket_title": "Add a feature",
                            "layer": 1,
                        }
                        if calls == 1
                        else {"status": "complete"}
                    )
                else:
                    (workspace / "feature.txt").write_text("verified\n", encoding="utf-8")
                    result = {
                        "status": "ready",
                        "ticket_id": "T-1",
                        "ticket_title": "Add a feature",
                        "layer": 1,
                        "ticket_complete": True,
                        "risk": "clear",
                        "commit_title": "Add the feature",
                        "pr_title": "Add the feature",
                        "pr_body": "Implements T-1",
                    }
                ralph.atomic_write_json(ralph.result_file(workspace), result)

            def fake_publish(workspace, branch, base, result, runner_config, existing_pr, state):
                pr = {
                    "number": 7,
                    "url": "https://github.com/example/repo/pull/7",
                    "branch": branch,
                    "base": base,
                    "head_sha": ralph.git_output(workspace, "rev-parse", "HEAD"),
                    "risk": result["risk"],
                }
                state["prs"].append(pr)
                state["current_pr"] = pr
                ralph.save_state(workspace, state)
                return pr, None

            original_command = ralph.command

            def command_with_mocked_auth(args, cwd, **kwargs):
                if args[:3] == ["gh", "auth", "status"]:
                    return subprocess.CompletedProcess(args, 0, "", "")
                return original_command(args, cwd, **kwargs)

            with patch.object(
                ralph, "invoke_copilot", side_effect=fake_iteration
            ), patch.object(
                ralph, "publish_layer", side_effect=fake_publish
            ), patch.object(
                ralph, "command", side_effect=command_with_mocked_auth
            ), patch.object(
                ralph.shutil,
                "which",
                side_effect=lambda name: "/usr/bin/gh" if name == "gh" else None,
            ):
                status = ralph.run_loop(project, config)

            saved_state = ralph.load_json(project / ".ralph" / "state.json")
            self.assertEqual(status, 0)
            self.assertEqual(saved_state["status"], "complete")
            self.assertEqual(len(saved_state["prs"]), 1)
            self.assertEqual(
                ralph.git_output(project, "log", "-1", "--pretty=%s"),
                "Add the feature",
            )


if __name__ == "__main__":
    unittest.main()
