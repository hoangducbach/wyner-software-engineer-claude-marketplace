#!/usr/bin/env python3
"""Repository checks for the wyner marketplace. Run before every commit: python3 tools/check.py

1. marketplace.json lists every plugin folder, and each plugin.json name matches its folder.
2. Every SKILL.md has frontmatter with `name` equal to its folder and a `description` under
   1,024 characters without `<` or `>` (so the skill also loads on claude.ai and the API).
3. Every backticked path to a bundled file (references/, scripts/, checklists/, templates/,
   context/, skills/, modes/, decide/) resolves: relative to the skill, its plugin root, or a
   skill or plugin root elsewhere in the marketplace (cross-plugin references).
4. Files shipped in more than one plugin stay identical.
5. plugins/wyner matches what tools/build_unified.py builds from the six plugins.
6. The script tests (tools/test_*.py) pass.
Exit 1 on any problem.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = ROOT / "plugins"
SHARED = [("wf/scripts/detect_stack.py", "cr/scripts/detect_stack.py")]
PATH_RE = re.compile(r"`(?:<QG_DIR>/)?((?:references|scripts|checklists|templates|context|skills|modes|decide)/[A-Za-z0-9_./-]+\.(?:md|py|sh|yml|json))`")
problems: list[str] = []


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    block = text[4:text.index("\n---", 4)]
    out = {}
    for line in block.splitlines():
        m = re.match(r"^([a-z-]+):\s?(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def check_manifests() -> None:
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    listed = {p["name"]: p["source"] for p in market["plugins"]}
    for d in sorted(p for p in PLUGINS.iterdir() if p.is_dir()):
        manifest = d / ".claude-plugin/plugin.json"
        if not manifest.exists():
            problems.append(f"{d.name}: missing .claude-plugin/plugin.json")
            continue
        name = json.loads(manifest.read_text())["name"]
        if name != d.name:
            problems.append(f"{d.name}: plugin.json name is {name!r}")
        if listed.get(d.name) != f"./plugins/{d.name}":
            problems.append(f"{d.name}: not listed in marketplace.json with source ./plugins/{d.name}")
        if not (d / "README.md").exists():
            problems.append(f"{d.name}: missing README.md")
        hooks = d / "hooks/hooks.json"
        if hooks.exists():
            json.loads(hooks.read_text())


def check_skills() -> None:
    for skill_md in sorted(PLUGINS.glob("*/skills/*/SKILL.md")):
        fm = frontmatter(skill_md.read_text())
        rel = skill_md.relative_to(ROOT)
        if fm.get("name") != skill_md.parent.name:
            problems.append(f"{rel}: name {fm.get('name')!r} != folder {skill_md.parent.name!r}")
        desc = fm.get("description", "")
        if not desc or len(desc) > 1024:
            problems.append(f"{rel}: description missing or over 1024 chars ({len(desc)})")
        if re.search(r"[<>]", desc + fm.get("name", "")):
            problems.append(f"{rel}: name or description contains < or >")


def check_paths() -> None:
    others = list(PLUGINS.glob("*/skills/*")) + [d for d in PLUGINS.iterdir() if d.is_dir()]
    for md in sorted(PLUGINS.rglob("*.md")):
        parts = md.relative_to(PLUGINS).parts
        plugin_root = PLUGINS / parts[0]
        skill_dir = plugin_root / parts[1] / parts[2] if len(parts) > 3 and parts[1] == "skills" else None
        for m in PATH_RE.finditer(md.read_text()):
            p = m.group(1)
            bases = [b for b in (skill_dir, plugin_root, md.parent) if b] + others
            if not any((b / p).exists() for b in bases):
                problems.append(f"{md.relative_to(ROOT)}: `{p}` not found")


def check_shared() -> None:
    for a, b in SHARED:
        if (PLUGINS / a).read_bytes() != (PLUGINS / b).read_bytes():
            problems.append(f"shared file drifted: plugins/{a} != plugins/{b} (copy one over the other)")


def check_unified() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "build_unified.py"), "--check"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        problems.extend(line.lstrip("✗ ") for line in result.stdout.splitlines() if line.strip())
        problems.append("run: python3 tools/build_unified.py")


def check_tests() -> None:
    for test in sorted((ROOT / "tools").glob("test_*.py")):
        result = subprocess.run([sys.executable, str(test)], capture_output=True, text=True)
        if result.returncode != 0:
            problems.append(f"tools/{test.name} failed:\n{result.stderr.strip()}")


def main() -> int:
    check_unified()
    check_manifests()
    check_skills()
    check_paths()
    check_shared()
    check_tests()
    for p in problems:
        print("✗", p)
    print(f"{len(problems)} problem(s)" if problems else "✓ all checks passed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
