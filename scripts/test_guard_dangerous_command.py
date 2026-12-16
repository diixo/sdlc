import json
import subprocess
import sys
import unittest
from pathlib import Path


HOOK_PATH = (
    Path(__file__).resolve().parents[1]
    / ".claude"
    / "hooks"
    / "guard_dangerous_command.py"
)


def run_hook(command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOK_PATH)],
        input=json.dumps({"tool_input": {"command": command}}),
        capture_output=True,
        check=False,
        text=True,
    )


class GuardDangerousCommandTests(unittest.TestCase):
    def test_blocks_known_destructive_git_and_shell_commands(self) -> None:
        commands = (
            "git reset --hard HEAD~1",
            "git clean -fd",
            "git push origin main --force",
            "git push origin main --force-with-lease",
            "rm -rf ./data",
            r"Remove-Item C:\data -Recurse -Force",
            r"Remove-Item C:\data -Force -Recurse",
            "format C:",
        )

        for command in commands:
            with self.subTest(command=command):
                result = run_hook(command)
                self.assertEqual(result.returncode, 0)
                output = json.loads(result.stdout)
                hook_output = output["hookSpecificOutput"]
                self.assertEqual(hook_output["permissionDecision"], "deny")
                self.assertEqual(hook_output["hookEventName"], "PreToolUse")

    def test_allows_ordinary_development_commands(self) -> None:
        commands = (
            "git status --short",
            "python -m unittest discover -s scripts",
            "rm ./temporary-file.txt",
            "git push origin feature-branch",
        )

        for command in commands:
            with self.subTest(command=command):
                result = run_hook(command)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_denies_malformed_hook_input(self) -> None:
        result = subprocess.run(
            [sys.executable, str(HOOK_PATH)],
            input="not-json",
            capture_output=True,
            check=False,
            text=True,
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("Unable to parse PreToolUse hook input", result.stderr)
        self.assertEqual(
            json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"],
            "deny",
        )

    def test_denies_hook_input_without_a_command(self) -> None:
        result = subprocess.run(
            [sys.executable, str(HOOK_PATH)],
            input=json.dumps({"tool_input": {}}),
            capture_output=True,
            check=False,
            text=True,
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("did not contain tool_input.command", result.stderr)
        hook_output = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(
            hook_output["permissionDecision"],
            "deny",
        )
        self.assertIn("tool_input.command", hook_output["permissionDecisionReason"])


if __name__ == "__main__":
    unittest.main()
