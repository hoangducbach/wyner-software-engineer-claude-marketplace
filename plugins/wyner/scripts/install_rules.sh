#!/usr/bin/env bash
# Copies the kb coding rules into <project>/.claude/rules/wyner/ (and the Wyner Vale writing
# style into .vale/, plus .vale.ini when the project has none) so Claude Code loads them
# automatically: the core rules on every session, the language and topic rules (they carry a
# `paths:` block) only when a matching file is touched. A plugin cannot ship path-scoped rules,
# and Claude Code only honors `paths:` for rule files inside the project, hence the copy.
#
# Usage: install_rules.sh [--dry-run] [--force] <project-dir>
# Exit codes: 0 ok, 1 error, 3 done but some locally edited files were skipped.
set -euo pipefail

KB="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DRY=0; FORCE=0; TARGET=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1; shift ;;
    --force) FORCE=1; shift ;;
    -h|--help) sed -n 2,9p "$0"; exit 0 ;;
    -*) echo "unknown option: $1" >&2; exit 1 ;;
    *) TARGET="$1"; shift ;;
  esac
done
[ -n "$TARGET" ] && [ -d "$TARGET" ] || { echo "usage: install_rules.sh [--dry-run] [--force] <project-dir>" >&2; exit 1; }
DEST="$(cd "$TARGET" && pwd)/.claude/rules/wyner"

FILES="
kb-code/references/principles.md
kb-code/references/naming.md
kb-code/references/code-structure.md
kb-code/references/error-handling.md
kb-code/references/testing.md
kb-code/references/languages/python.md
kb-code/references/languages/typescript.md
kb-code/references/languages/rust.md
kb-design/references/api-design.md
kb-design/references/database.md
kb-ops/references/devops.md
ui/references/ui.md
"

added=0; updated=0; same=0; skipped=0
tmp="$(mktemp)"; trap 'rm -f "$tmp"' EXIT
for rel in $FILES; do
  src="$KB/skills/$rel"
  out="$DEST/$(basename "$rel")"
  # Plugin-relative links become skill names, which resolve wherever the plugin is installed.
  sed -E 's#`skills/(code|design|ops|ui)/(references|templates)/([A-Za-z0-9_./-]+)`#`\3` (skill `kb:\1`)#g' "$src" > "$tmp"
  if [ ! -e "$out" ]; then
    echo "  add     $out"; added=$((added + 1))
  elif cmp -s "$tmp" "$out"; then
    same=$((same + 1)); continue
  elif [ "$FORCE" -eq 1 ]; then
    echo "  update  $out (--force)"; updated=$((updated + 1))
  else
    echo "  SKIP    $out (differs from the plugin copy; re-run with --force to overwrite)"
    skipped=$((skipped + 1)); continue
  fi
  [ "$DRY" -eq 1 ] && continue
  mkdir -p "$DEST"; cp "$tmp" "$out"
done
# Vale: the Wyner writing style always; .vale.ini only when the project has none.
ROOT="$(cd "$TARGET" && pwd)"
for f in "$KB"/vale/styles/Wyner/*.yml; do
  out="$ROOT/.vale/styles/Wyner/$(basename "$f")"
  if [ ! -e "$out" ]; then
    echo "  add     $out"; added=$((added + 1))
  elif cmp -s "$f" "$out"; then
    same=$((same + 1)); continue
  elif [ "$FORCE" -eq 1 ]; then
    echo "  update  $out (--force)"; updated=$((updated + 1))
  else
    echo "  SKIP    $out (differs from the plugin copy; re-run with --force to overwrite)"
    skipped=$((skipped + 1)); continue
  fi
  [ "$DRY" -eq 1 ] && continue
  mkdir -p "$(dirname "$out")"; cp "$f" "$out"
done
if [ ! -e "$ROOT/.vale.ini" ]; then
  echo "  add     $ROOT/.vale.ini"; added=$((added + 1))
  [ "$DRY" -eq 1 ] || cp "$KB/vale/vale.ini" "$ROOT/.vale.ini"
fi

[ "$DRY" -eq 1 ] && echo "Dry run, nothing written."
echo "Added $added, updated $updated, unchanged $same, skipped $skipped."
[ "$skipped" -eq 0 ] || exit 3
