---
name: init
description: Copies the wyner coding rules (core principles, naming, structure, errors, testing, language style, API, database, DevOps) into the current project's .claude/rules/wyner/ so Claude Code loads them automatically, the language and topic rules only for matching files. Run once per project, and again after updating the kb plugin.
argument-hint: "[--dry-run] [--force]"
disable-model-invocation: true
allowed-tools: Bash(bash *install_rules.sh*) Bash(git status *)
metadata:
  author: wyner
  version: 1.0.0
---

# Install the kb rules into this project

Arguments: `$ARGUMENTS`

1. Run `bash "${CLAUDE_SKILL_DIR}/../../scripts/install_rules.sh" $ARGUMENTS "$CLAUDE_PROJECT_DIR"`.
   If `$CLAUDE_PROJECT_DIR` is empty, use the repository root (`git rev-parse --show-toplevel`).
2. Report the script's summary line. For each `SKIP` line, say the file was edited locally and
   that `/kb:init --force` overwrites it.
3. Tell the user: core rules (principles, naming, code-structure, error-handling) now load in
   every session; the others load when a matching file is touched; commit
   `.claude/rules/wyner/` so the team gets the same rules.

Never edit the copied files yourself.
