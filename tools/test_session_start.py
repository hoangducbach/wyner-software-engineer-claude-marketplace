#!/usr/bin/env python3
"""Tests for WYNER_SESSION_NAMES in the wf session banner. Run: python3 tools/test_session_start.py"""
from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins/wf"
RULES = (PLUGIN / "context/engineering.md").read_text()


def banner(names: str | None) -> str:
    env = {k: v for k, v in os.environ.items() if k != "WYNER_SESSION_NAMES"}
    env["CLAUDE_PLUGIN_ROOT"] = str(PLUGIN)
    if names is not None:
        env["WYNER_SESSION_NAMES"] = names
    return subprocess.run([sys.executable, "-B", str(PLUGIN / "hooks/session_start.py")], env=env,
                          capture_output=True, text=True, check=True).stdout


class SessionNames(unittest.TestCase):
    def test_the_wyner_pattern_is_the_default(self):
        for names in (None, "", "on", "typo"):
            self.assertIn(RULES, banner(names), names)

    def test_off_drops_the_rule_and_nothing_else(self):
        out = banner("off")
        self.assertNotIn("Session names", out)
        self.assertNotIn("Issue <id>", out)
        for heading in ("## Writing", "## Done means", "## Detected stack"):
            self.assertIn(heading, out)

    def test_own_pattern_replaces_the_table(self):
        out = banner("<repo>: <summary>")
        self.assertIn("## Session names", out)
        self.assertIn("`<repo>: <summary>`", out)
        self.assertIn("the user named", out)
        self.assertNotIn("Issue <id>", out)
        self.assertIn("## Done means", out)


if __name__ == "__main__":
    unittest.main()
