#!/usr/bin/env python3
"""SessionStart hook for the wf plugin.

Plain stdout from a SessionStart hook is added to Claude's context. It prints:
1. the engineering workflow rules (context/engineering.md), the plugin's stand-in for an
   always-loaded CLAUDE.md, which a plugin cannot ship;
2. the detected stack and the project's own lint/test commands, so Claude stops guessing.
WYNER_SESSION_NAMES changes the "Session names" rules: `off` drops them, a pattern with `<summary>`
replaces them.
A failure here must never block a session, so every error is swallowed.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent)
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))


SESSION_NAMES = re.compile(r"^## Session names\n.*?(?=^## |\Z)", re.DOTALL | re.MULTILINE)
OWN_PATTERN = """## Session names

When you can name a session (this one or one you start), use `{pattern}`. Leave out a part that has
no value. The summary is 2 to 5 words and says what changes. Never rename a session the user named,
unless the user asks.

"""


def with_session_names(rules: str, setting: str) -> str:
    setting = setting.strip()
    if setting.lower() == "off":
        return SESSION_NAMES.sub("", rules)
    if "<summary>" in setting and "\n" not in setting:
        return SESSION_NAMES.sub(lambda _: OWN_PATTERN.format(pattern=setting), rules)
    return rules


def main():
    try:
        rules = (PLUGIN_ROOT / "context" / "engineering.md").read_text()
        print(with_session_names(rules, os.environ.get("WYNER_SESSION_NAMES", "")))
    except Exception:  # noqa: BLE001
        pass
    try:
        import detect_stack

        event_cwd = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
        result = detect_stack.detect(Path(event_cwd).resolve())
        lines = ["## Detected stack", detect_stack.format_text(result)]
        if result["rule_files"]:
            lines.append("- Matching language rules: " + ", ".join(result["rule_files"]))
        root = Path(event_cwd).resolve()
        if result["languages"] and not (root / ".claude" / "rules" / "wyner").is_dir():
            lines.append("- No .claude/rules/wyner/ in this project: before the first code change, run the "
                         "wyner:kb-init skill (if the kb plugin is installed) so the coding rules load automatically.")
        lines.append("The project's own tooling and code style take precedence over the workflow defaults.")
        print("\n".join(lines))
    except Exception:  # noqa: BLE001 - a missing banner must never block a session
        return


if __name__ == "__main__":
    main()
