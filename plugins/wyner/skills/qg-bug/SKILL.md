---
name: qg-bug
description: Quality Gate for a bug fix before merge. Same fixed checks as wyner:qg-feature plus root cause, regression test and caller checks (B1-B4, F11), and returns PASS, PASS WITH NOTES or BLOCK. Advisory only, it never edits code.
argument-hint: "[quick|standard|strict] [--issue TEXT] [--base REF] [--yes]"
disable-model-invocation: true
allowed-tools: Read Grep Glob Agent AskUserQuestion Bash(git diff *) Bash(git log *) Bash(git status *) Bash(git merge-base *) Bash(git rev-parse *)
metadata:
  author: wyner
  version: 2.0.0
---

# Quality Gate — Bug fix (`/wyner:qg-bug`)

MODE = `bug`
ARGS = `$ARGUMENTS`
QG_DIR = `${CLAUDE_SKILL_DIR}/../..` (the qg plugin root; if the variable is not expanded, use two
levels above the base directory shown when this skill loaded). Resolve it to an absolute path.

Read `<QG_DIR>/router.md` and follow it with these values. Skip its step 2 (profile).
