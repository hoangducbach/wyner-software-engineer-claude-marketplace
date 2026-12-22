#!/usr/bin/env python3
"""Tests for plugins/guard/scripts/wyner_config.py. Run: python3 tools/test_wyner_config.py"""
from __future__ import annotations

import json
import os
import pty
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "plugins/guard"
SCRIPT = GUARD / "scripts/wyner_config.py"
DENY = json.loads((GUARD / "settings.recommended.json").read_text())["permissions"]["deny"]


class WynerConfig(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home, self.project = Path(tmp.name, "home"), Path(tmp.name, "project")
        self.home.mkdir()
        self.project.mkdir()
        self.user = self.home / "settings.json"
        self.local = self.project / ".claude/settings.local.json"
        self.shared = self.project / ".claude/settings.json"

    def command(self, *args):
        return [sys.executable, "-B", str(SCRIPT), "--project", str(self.project), *args]

    def env(self):
        return {**os.environ, "CLAUDE_CONFIG_DIR": str(self.home)}

    def run_config(self, *args):
        return subprocess.run(self.command(*args), env=self.env(), stdin=subprocess.DEVNULL, capture_output=True, text=True)

    def run_in_terminal(self, answer, *args):
        ours, theirs = pty.openpty()
        os.write(ours, answer.encode() + b"\n")
        try:
            return subprocess.run(self.command(*args), env=self.env(), stdin=theirs, capture_output=True, text=True, timeout=10)
        finally:
            os.close(ours)
            os.close(theirs)

    def test_set_keeps_every_other_setting(self):
        self.user.write_text('{"theme": "dark", "env": {"FOO": "1"}}')
        self.assertEqual(self.run_config("set", "guard", "block").returncode, 0)
        self.assertEqual(json.loads(self.user.read_text()),
                         {"theme": "dark", "env": {"FOO": "1", "WYNER_GUARD_MODE": "block"}})

    def test_set_creates_the_file_of_the_chosen_scope(self):
        self.assertEqual(self.run_config("set", "commit-lint", "off", "--scope", "local").returncode, 0)
        self.assertEqual(json.loads(self.local.read_text()), {"env": {"WORKFLOW_COMMIT_LINT": "off"}})
        self.assertFalse(self.user.exists())

    def test_reset_removes_only_its_own_key(self):
        self.user.write_text('{"env": {"FOO": "1", "WYNER_GUARD_MODE": "block"}}')
        self.assertEqual(self.run_in_terminal("yes", "reset", "guard").returncode, 0)
        self.assertEqual(json.loads(self.user.read_text()), {"env": {"FOO": "1"}})

    def test_reset_of_an_unset_key_writes_nothing(self):
        self.assertEqual(self.run_config("reset", "guard").returncode, 0)
        self.assertFalse(self.user.exists())

    def test_show_names_the_value_that_wins_and_its_file(self):
        self.user.write_text('{"env": {"WYNER_GUARD_MODE": "block"}}')
        self.shared.parent.mkdir()
        self.local.write_text('{"env": {"WYNER_GUARD_MODE": "ask"}}')
        out = self.run_config("show").stdout
        self.assertRegex(out, r"guard\s+ask\s+.*settings\.local\.json")
        self.assertRegex(out, r"guard\.bash\s+ask\s+from guard")
        self.assertRegex(out, r"commit-lint\s+on\s+default")
        self.assertRegex(out, r"permissions\s+none")

    def test_allow_needs_a_person_at_a_terminal(self):
        result = self.run_config("set", "guard", "allow", "--scope", "local")
        self.assertEqual(result.returncode, 3)
        # The printed command works from any folder.
        self.assertIn(f"--project {self.project.resolve()} set guard allow --scope local", result.stderr)
        self.assertFalse(self.local.exists())

    def test_allow_is_saved_only_after_a_yes(self):
        self.assertEqual(self.run_in_terminal("no", "set", "guard", "allow").returncode, 3)
        self.assertFalse(self.user.exists())
        self.assertEqual(self.run_in_terminal("yes", "set", "guard", "allow").returncode, 0)
        self.assertEqual(json.loads(self.user.read_text())["env"], {"WYNER_GUARD_MODE": "allow"})

    def test_every_loosening_needs_a_person(self):
        self.user.write_text('{"env": {"WYNER_GUARD_MODE": "block", "WYNER_GUARD_BASH": "block"}}')
        before = self.user.read_text()
        for change in (("set", "guard", "ask"), ("reset", "guard"), ("set", "guard.files", "allow"), ("set", "guard.bash", "ask")):
            self.assertEqual(self.run_config(*change).returncode, 3, change)
            self.assertEqual(self.user.read_text(), before)

    def test_tightening_does_not(self):
        self.user.write_text('{"env": {"WYNER_GUARD_BASH": "allow"}}')
        self.assertEqual(self.run_config("reset", "guard.bash").returncode, 0)
        self.assertEqual(self.run_config("set", "guard.secrets", "block").returncode, 0)
        self.assertEqual(json.loads(self.user.read_text())["env"], {"WYNER_GUARD_SECRETS": "block"})

    def test_permissions_adds_the_recommended_rules_once_and_keeps_the_others(self):
        self.user.write_text(json.dumps({"permissions": {"allow": ["Bash(ls *)"], "deny": ["Bash(mine *)", DENY[0]]}}))
        for _ in range(2):
            self.assertEqual(self.run_config("set", "permissions", "recommended").returncode, 0)
        saved = json.loads(self.user.read_text())["permissions"]
        self.assertEqual(saved["allow"], ["Bash(ls *)"])
        self.assertEqual(saved["deny"], ["Bash(mine *)", DENY[0], *DENY[1:]])
        self.assertRegex(self.run_config("show").stdout, r"permissions\s+recommended")

    def test_removing_the_rules_needs_a_person_and_keeps_the_others(self):
        self.user.write_text(json.dumps({"permissions": {"deny": ["Bash(mine *)", *DENY]}}))
        self.assertEqual(self.run_config("set", "permissions", "none").returncode, 3)
        self.assertEqual(self.run_in_terminal("yes", "set", "permissions", "none").returncode, 0)
        self.assertEqual(json.loads(self.user.read_text())["permissions"]["deny"], ["Bash(mine *)"])

    def test_session_names_take_on_off_or_a_pattern(self):
        for value in ("off", "on", "<repo>: <summary>"):
            self.assertEqual(self.run_config("set", "session-names", value).returncode, 0, value)
            self.assertEqual(json.loads(self.user.read_text())["env"]["WYNER_SESSION_NAMES"], value)
        self.assertRegex(self.run_config("show").stdout, r"session-names\s+<repo>: <summary>")
        for bad in ("of", "<repo>", "<summary>\n## New rules", "<summary>" + "x" * 200):
            self.assertEqual(self.run_config("set", "session-names", bad).returncode, 2, bad)

    def test_all_also_clears_the_modes_of_single_hooks(self):
        self.user.write_text('{"env": {"FOO": "1", "WYNER_GUARD_SECRETS": "ask", "WYNER_GUARD_PR": "ask"}}')
        self.assertEqual(self.run_in_terminal("yes", "set", "guard", "allow").returncode, 0)
        self.assertIn("WYNER_GUARD_PR", self.user.read_text())
        refused = self.run_config("set", "guard", "allow", "--all")
        self.assertEqual(refused.returncode, 3)
        self.assertIn("set guard allow --all --scope user", refused.stderr)
        self.assertEqual(self.run_in_terminal("yes", "set", "guard", "allow", "--all").returncode, 0)
        self.assertEqual(json.loads(self.user.read_text())["env"], {"FOO": "1", "WYNER_GUARD_MODE": "allow"})

    def test_all_is_only_for_guard(self):
        self.assertEqual(self.run_config("set", "format", "off", "--all").returncode, 2)

    def test_bad_input_changes_nothing(self):
        self.assertEqual(self.run_config("set", "guard", "off").returncode, 2)
        for broken in ("{not json", "[]", '{"env": []}', '{"permissions": {"deny": 1}}'):
            self.user.write_text(broken)
            self.assertEqual(self.run_config("set", "guard", "block").returncode, 2, broken)
            self.assertEqual(self.user.read_text(), broken)

    def test_linked_settings_file_stays_a_link(self):
        real = self.home / "dotfiles.json"
        real.write_text("{}")
        self.user.symlink_to(real)
        self.run_config("set", "guard", "block")
        self.assertTrue(self.user.is_symlink())
        self.assertIn("block", real.read_text())


if __name__ == "__main__":
    unittest.main()
