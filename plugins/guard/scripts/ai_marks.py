#!/usr/bin/env python3
"""Detect AI attribution marks in text: commit messages, PR titles, bodies and comments.

Shared by scripts/check_commit_msg.py and hooks/pr_text_check.py, so the rule lives in one place.
A mention of a tool as a subject ("add Copilot settings page", "cursor pagination") is fine;
crediting a tool for the work, or carrying its session link, signature or bot address, is not.

Usage: ai_marks.py -   (reads text on stdin; exit 1 and one line per mark when any is found)
"""
from __future__ import annotations

import re
import sys

# Commits carry their human author only: no co-author trailers and no AI attribution of any kind.
AI_NAMES = (r"(?:claude(?:\s+code)?|anthropic|chat\s?gpt|gpt-?\d[\w.-]*|openai|o\d-(?:mini|pro)|copilot|"
            r"gemini|codex|cursor(?:\s+agent)?|windsurf|codeium|aider|devin|tabnine|amazon\s+q|codewhisperer|"
            r"jules|cline|roo\s?code|qwen|deepseek|llama|mistral|grok|llm|(?:an?\s+)?ai(?:\s+(?:assistant|agent|model|tool))?)")
AI_MARKS = [
    # Any co-author trailer, whoever it names.
    ("Co-authored-by trailer", re.compile(r"^\s*co-?authored-?by\s*:", re.I)),
    # Trailers that exist only to credit a tool or carry an AI session.
    ("AI trailer", re.compile(r"^\s*(?:generated|assisted|created|written|made|produced|powered|drafted)-(?:by|with|using)\s*:", re.I)),
    ("AI trailer", re.compile(r"^\s*(?:ai|llm|claude|anthropic|openai|copilot|cursor|codex|gemini)(?:-[\w-]+)?\s*:", re.I)),
    # Person trailers that name an AI or an AI vendor address.
    ("AI named in a trailer", re.compile(
        r"^\s*(?:signed-off|reviewed|acked|tested|helped|suggested|reported|authored|co-developed)-by\s*:.*\b" + AI_NAMES + r"\b", re.I)),
    # Attribution sentences anywhere in the message.
    ("AI attribution", re.compile(
        r"\b(?:generated|created|written|authored|drafted|produced|made|built|co-?written|assisted|powered|"
        r"implemented|coded|done)\s+(?:\w+\s+){0,2}(?:with|by|using|via|through|in)\s+(?:the\s+)?(?:help\s+of\s+)?" + AI_NAMES + r"\b", re.I)),
    ("AI attribution", re.compile(r"\b(?:with|thanks\s+to)\s+(?:the\s+)?help\s+(?:of|from)\s+" + AI_NAMES + r"\b", re.I)),
    ("AI attribution", re.compile(r"\b" + AI_NAMES + r"[- ](?:generated|assisted|authored|written)\b", re.I)),
    # Robot emoji and AI tool links or bot addresses.
    ("robot emoji", re.compile("[\U0001F916]")),
    ("AI session or product link", re.compile(
        r"(?:claude\.ai|claude\.com|anthropic\.com|chatgpt\.com|chat\.openai\.com|openai\.com|cursor\.(?:com|sh)|"
        r"codeium\.com|windsurf\.com|aider\.chat|devin\.ai|gemini\.google\.com)", re.I)),
    ("AI bot e-mail", re.compile(
        r"[\w.+-]*@(?:anthropic\.com|openai\.com|cursor\.(?:com|sh))|copilot[\w.+-]*@users\.noreply\.github\.com|"
        r"\b(?:claude|copilot|cursor|codex|devin)(?:\[bot\])?@", re.I)),
]


def ai_marks(lines: list[str], what: str = "commits") -> list[str]:
    """Return one problem per line that carries an AI attribution mark."""
    found = []
    for number, line in enumerate(lines, 1):
        for label, pattern in AI_MARKS:
            if pattern.search(line):
                found.append(f"line {number}: remove the {label} ({line.strip()[:80]!r}); "
                             f"{what} carry their human author only, with no AI attribution")
                break
    return found




def main() -> int:
    found = ai_marks(sys.stdin.read().splitlines(), "texts")
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
