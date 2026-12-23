---
name: qg-feature
description: Quality Gate for a feature before merge. Grades the current diff on fixed checks (Functional, Security, Reliability, Performance, Operability, Maintainability), each with a fixed severity and mapped to ISO/IEC 25010, OWASP and CWE, and returns PASS, PASS WITH NOTES or BLOCK. Advisory only, it never edits code.
argument-hint: "[quick|standard|strict] [+S -P \"reason\"] [--base REF] [--yes]"
disable-model-invocation: true
allowed-tools: Read Grep Glob Agent AskUserQuestion Bash(git diff *) Bash(git log *) Bash(git status *) Bash(git merge-base *) Bash(git rev-parse *) Bash(gh issue view *) Bash(gh pr view *)
metadata:
  author: wyner
  version: 3.0.0
---

# Quality Gate — Feature (`/wyner:qg-feature`)

MODE = `feature`
ARGS = `$ARGUMENTS`
QG_DIR = `${CLAUDE_SKILL_DIR}/../..` (the qg plugin root; if the variable is not expanded, use two
levels above the base directory shown when this skill loaded). Resolve it to an absolute path.

Read `<QG_DIR>/router.md` and follow it with these values. Skip its step 2 (profile).
