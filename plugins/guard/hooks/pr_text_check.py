#!/usr/bin/env python3
"""PreToolUse hook: no AI attribution in pull request titles, descriptions, comments or reviews.

Checks what is about to be written to GitHub, through:
- `gh pr create|edit|comment|review|merge` (--title/-t, --body/-b, --body-file/-F, --subject),
  including the `--body "$(cat <<'EOF' ... EOF)"` heredoc form;
- `gh api` calls to pull request or issue endpoints (-f/-F/--field/--raw-field title, body,
  commit_title, commit_message, input file);
- GitHub MCP tools (any tool whose name mentions github), on their title, body, comment and
  commit message fields.
The marks themselves are defined once, in scripts/ai_marks.py.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import block, expand_nested_shells, fail_closed, read_event, strip_wrappers  # noqa: E402
from ai_marks import ai_marks  # noqa: E402

HOOK = "pr_text_check"
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n[ \t]*\1\b", re.DOTALL)
GH_PR_TEXT_FLAGS = {"-t", "--title", "-b", "--body", "--subject"}
GH_PR_FILE_FLAGS = {"-F", "--body-file"}
API_TEXT_KEYS = {"title", "body", "commit_title", "commit_message"}
MCP_TEXT_KEYS = {"title", "body", "comment", "commit_title", "commit_message", "message", "description"}
HINT = ("Write the text without any AI attribution: no 'Generated with', no co-author or session "
        "lines, no robot emoji, no AI links. The person who opens the PR is its author.")


def resolve(value: str, raw_command: str) -> str:
    """A $(cat <<EOF ...) value is read from the raw command, since the tokenizer drops heredocs."""
    if "$(" in value or "`" in value:
        bodies = [m.group(2) for m in HEREDOC.finditer(raw_command)]
        return "\n".join(bodies) if bodies else value
    return value


def read_file(path: str, cwd: str) -> str:
    if path == "-":
        return ""
    file = Path(cwd) / path
    return file.read_text(encoding="utf-8", errors="replace") if file.is_file() else ""


def texts_from_gh(words: list[str], cwd: str, raw: str) -> list[str]:
    if len(words) < 3:
        return []
    texts: list[str] = []
    args = words[2:]
    if words[1] == "pr" and words[2] in ("create", "edit", "comment", "review", "merge"):
        for i, arg in enumerate(args):
            flag, _, inline = arg.partition("=")
            value = inline if inline else (args[i + 1] if i + 1 < len(args) else "")
            if flag in GH_PR_TEXT_FLAGS:
                texts.append(resolve(value, raw))
            elif flag in GH_PR_FILE_FLAGS:
                texts.append(read_file(value, cwd))
    elif words[1] == "api" and any(re.search(r"/(pulls|issues)(/|$)", a) for a in args):
        for i, arg in enumerate(args):
            if arg in ("-f", "-F", "--field", "--raw-field") and i + 1 < len(args):
                key, _, value = args[i + 1].partition("=")
                if key in API_TEXT_KEYS:
                    texts.append(read_file(value[1:], cwd) if value.startswith("@") else resolve(value, raw))
            elif arg == "--input" and i + 1 < len(args):
                texts.append(read_file(args[i + 1], cwd))
    return texts


def texts_from_mcp(tool_input: dict) -> list[str]:
    texts = []
    for key, value in tool_input.items():
        if key in MCP_TEXT_KEYS and isinstance(value, str):
            texts.append(value)
        elif key == "comments" and isinstance(value, list):  # review comments
            texts += [c.get("body", "") for c in value if isinstance(c, dict)]
    return texts


def main():
    with fail_closed(HOOK):
        event = read_event()
        tool = event.get("tool_name") or ""
        tool_input = event.get("tool_input") or {}
        cwd = event.get("cwd") or os.getcwd()
        texts: list[str] = []
        if tool == "Bash":
            command = tool_input.get("command") or ""
            if "gh" not in command:
                return
            for segment in expand_nested_shells(command):
                words = strip_wrappers(segment.words)
                if words and os.path.basename(words[0]) == "gh":
                    texts += texts_from_gh(words, cwd, command)
        elif tool.startswith("mcp__") and "github" in tool.lower():
            texts = texts_from_mcp(tool_input)
        problems = ai_marks("\n".join(t for t in texts if t).splitlines(), "pull requests")
        if problems:
            block(HOOK, "pull request text carries AI attribution", "\n".join(problems[:5]) + "\n" + HINT)


if __name__ == "__main__":
    main()
