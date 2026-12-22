#!/usr/bin/env python3
"""Tests for the guard modes and switches in plugins/guard. Run: python3 tools/test_guard_mode.py

The hooks only read the command as text; nothing here runs it.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "plugins/guard/hooks"
RISKY = [
    ("guard_bash.py", "Bash", {"command": "rm -rf build"}, "rm -rf"),
    ("protect_files.py", "Read", {"file_path": "/project/.env"}, "protect_files"),
    ("commit_msg_check.py", "Bash", {"command": "git commit -m 'not conventional'"}, "commit_msg_check"),
]


def run(hook: str, tool: str, tool_input: dict, mode: str | None, **variables: str) -> tuple[int, dict, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("WYNER_")}
    env.update(variables)
    if mode is not None:
        env["WYNER_GUARD_MODE"] = mode
    event = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": "/"})
    result = subprocess.run([sys.executable, "-B", str(HOOKS / hook)], input=event, env=env, capture_output=True, text=True)
    return result.returncode, json.loads(result.stdout or "{}"), result.stderr


class GuardMode(unittest.TestCase):
    def test_asks_by_default_and_on_an_unknown_mode(self):
        for mode in (None, "", "ask", "off", "alow"):
            for hook, tool, tool_input, _ in RISKY:
                code, out, _ = run(hook, tool, tool_input, mode)
                self.assertEqual((code, out["hookSpecificOutput"]["permissionDecision"]), (0, "ask"), (hook, mode))

    def test_block_refuses(self):
        for hook, tool, tool_input, reason in RISKY:
            code, _, err = run(hook, tool, tool_input, "block")
            self.assertEqual(code, 2, hook)
            self.assertIn(reason, err)

    def test_allow_lets_it_through_and_tells_the_user(self):
        for hook, tool, tool_input, reason in RISKY:
            code, out, err = run(hook, tool, tool_input, "allow")
            self.assertEqual((code, err), (0, ""), hook)
            # No decision: Claude Code's own permission mode still applies.
            self.assertNotIn("hookSpecificOutput", out)
            self.assertIn(reason, out["systemMessage"])

    def test_one_hook_can_differ_from_the_rest(self):
        bash, files, _ = RISKY
        self.assertEqual(run(*bash[:3], "ask", WYNER_GUARD_BASH="block")[0], 2)
        self.assertEqual(run(*bash[:3], "block", WYNER_GUARD_BASH="allow")[0], 0)
        self.assertEqual(run(*files[:3], "block", WYNER_GUARD_BASH="allow")[0], 2)
        self.assertEqual(run(*bash[:3], "block", WYNER_GUARD_BASH="")[0], 2)

    def test_a_typo_in_one_hook_asks(self):
        _, out, _ = run(*RISKY[0][:3], "allow", WYNER_GUARD_BASH="alow")
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "ask")

    def test_formatter_can_be_turned_off(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            ruff = root / "bin/ruff"
            ruff.parent.mkdir()
            ruff.write_text('#!/bin/sh\ntouch "$(dirname "$0")/ran"\n')
            ruff.chmod(0o755)
            (root / "ruff.toml").write_text("")
            (root / "a.py").write_text("x=1\n")
            path = f"{ruff.parent}{os.pathsep}{os.environ['PATH']}"
            for switch, ran in (("off", False), ("on", True)):
                run("format_on_edit.py", "Edit", {"file_path": str(root / "a.py")}, None,
                    PATH=path, CLAUDE_PROJECT_DIR=str(root), WYNER_FORMAT_ON_EDIT=switch)
                self.assertEqual((ruff.parent / "ran").exists(), ran, switch)

    def test_safe_command_is_silent_in_every_mode(self):
        for mode in ("ask", "block", "allow"):
            self.assertEqual(run("guard_bash.py", "Bash", {"command": "ls"}, mode), (0, {}, ""))


if __name__ == "__main__":
    unittest.main()
