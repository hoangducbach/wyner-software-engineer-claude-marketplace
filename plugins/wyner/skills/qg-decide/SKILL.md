---
name: qg-decide
description: Quality Gate decision. Picks one of 2-4 solution options with ATAM-lite scenarios, knock-out rules and a weighted Pugh matrix against a datum, and returns one pick with a confidence level; --adr writes an ADR. Advisory only.
argument-hint: "[--profile NAME | --ask] [--base OPTION] [--w AC=H,EF=L] [--adr]"
disable-model-invocation: true
allowed-tools: Read Grep Glob Agent AskUserQuestion Bash(git diff *) Bash(git log *) Bash(git status *) Bash(git merge-base *) Bash(git rev-parse *)
metadata:
  author: wyner
  version: 2.0.0
---

# Quality Gate — Decide (`/wyner:qg-decide`)

MODE = `decide`
ARGS = `$ARGUMENTS`
QG_DIR = `${CLAUDE_SKILL_DIR}/../..` (the qg plugin root; if the variable is not expanded, use two
levels above the base directory shown when this skill loaded). Resolve it to an absolute path.

Read `<QG_DIR>/router.md` and follow it with these values. Skip its step 1 (level).
