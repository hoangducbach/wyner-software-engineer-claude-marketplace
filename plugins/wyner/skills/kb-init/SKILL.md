---
name: kb-init
description: Installs or updates the wyner coding rules (core principles, naming, structure, errors, testing, language style, API, database, DevOps, UI) in the current project's .claude/rules/wyner/ so Claude Code loads them automatically, the language and topic rules only for matching files, plus the Wyner Vale writing style in .vale/ (and a .vale.ini when the project has none). Use when starting coding work in a project that has no .claude/rules/wyner/ folder (the wf session banner says so), after the kb plugin was updated, or when the user asks to set up, install, sync or refresh the wyner rules. Safe to re-run, it never overwrites rules edited locally unless --force is given.
argument-hint: "[--dry-run] [--force]"
allowed-tools: Bash(bash *install_rules.sh*) Bash(git status *)
metadata:
  author: wyner
  version: 1.2.0
---

# Install the kb rules into this project

Arguments: `$ARGUMENTS`

Runs on its own when the project has no `.claude/rules/wyner/` yet, or when asked. Without
`--force` it only adds missing files and updates untouched ones, so running it is always safe.

1. Run `bash "${CLAUDE_SKILL_DIR}/../../scripts/install_rules.sh" $ARGUMENTS "$CLAUDE_PROJECT_DIR"`.
   If `$CLAUDE_PROJECT_DIR` is empty, use the repository root (`git rev-parse --show-toplevel`).
2. Report the script's summary line. For each `SKIP` line, say the file was edited locally and
   that `/wyner:kb-init --force` overwrites it.
3. Tell the user: core rules (principles, naming, code-structure, error-handling) now load in
   every session; the others load when a matching file is touched; commit
   `.claude/rules/wyner/` and `.vale/` (and `.vale.ini` if it was added) so the team gets the same
   rules. Vale itself is optional: `vale README.md docs/` once it is installed.

Never edit the copied files yourself.
