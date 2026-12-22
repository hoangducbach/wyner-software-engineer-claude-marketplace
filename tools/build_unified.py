#!/usr/bin/env python3
"""Builds plugins/wyner: every skill, agent, hook and script of the six plugins in one plugin.

The six plugins stay the source of truth and keep their short prefixes (`qg:feature`,
`wf:debug`, `kb:code`). This script copies them into one plugin where every skill is
`wyner:<plugin>-<skill>` (`wyner:qg-feature`, `wyner:wf-debug`, `wyner:kb-code`) and rewrites
every cross-reference to match. `guard:setup` covers all of them, so it is `wyner:setup`. Never edit plugins/wyner by hand.

Usage:
  python3 tools/build_unified.py           # rebuild plugins/wyner
  python3 tools/build_unified.py --check   # exit 1 if plugins/wyner is out of date
"""
from __future__ import annotations

import filecmp
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = ROOT / "plugins"
SOURCES = ["wf", "qg", "cr", "sec", "kb", "guard"]
TARGET = "wyner"
TEXT_SUFFIXES = {".md", ".py", ".sh", ".yml", ".json", ".txt", ".ini"}
# Skills that cover the whole marketplace drop the plugin part of their unified name.
BARE = {("guard", "setup")}
SKIP = {"README.md", "__pycache__", ".claude-plugin"}


def unified(plugin: str, skill: str) -> str:
    return skill if (plugin, skill) in BARE else f"{plugin}-{skill}"


def skill_map() -> dict[str, str]:
    """`plugin:skill` and `plugin:agent` → their unified names."""
    names: dict[str, str] = {}
    for plugin in SOURCES:
        for skill in sorted((PLUGINS / plugin / "skills").glob("*/SKILL.md")):
            names[f"{plugin}:{skill.parent.name}"] = f"{TARGET}:{unified(plugin, skill.parent.name)}"
        for agent in sorted((PLUGINS / plugin / "agents").glob("*.md")):
            names[f"{plugin}:{agent.stem}"] = f"{TARGET}:{agent.stem}"
    return names


def rewrite(text: str, names: dict[str, str]) -> str:
    # Longest names first, so `cr:pr-review-message` is not caught by a shorter one.
    for old in sorted(names, key=len, reverse=True):
        text = re.sub(rf"(?<![\w-]){re.escape(old)}(?![\w-])", names[old], text)
    text = re.sub(r"(?<![\w-])(wf|qg|cr|sec|kb|guard):\*", rf"{TARGET}:\1-*", text)
    # Plugin-root paths to a skill's own files: skills/<skill>/ → skills/<plugin>-<skill>/.
    for plugin in SOURCES:
        for skill in (PLUGINS / plugin / "skills").glob("*/SKILL.md"):
            name = skill.parent.name
            text = re.sub(rf"(?<![\w-])skills/{re.escape(name)}/", f"skills/{unified(plugin, name)}/", text)
    # kb's installer lists its rule files relative to skills/, and matches them with a regex.
    text = re.sub(r"(?m)^(code|design|ops)/references/", r"kb-\1/references/", text)
    text = text.replace(
        "s#`skills/(code|design|ops)/(references|templates)/([A-Za-z0-9_./-]+)`#`\\3` (skill `kb:\\1`)#g",
        f"s#`skills/kb-(code|design|ops)/(references|templates)/([A-Za-z0-9_./-]+)`#`\\3` (skill `{TARGET}:kb-\\1`)#g",
    )
    return text


def copy_tree(src: Path, dst: Path, names: dict[str, str]) -> None:
    for path in sorted(src.rglob("*")):
        rel = path.relative_to(src)
        if any(part in SKIP or part == "__pycache__" for part in rel.parts) or path.is_dir():
            continue
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix in TEXT_SUFFIXES:
            if out.exists() and path.name != "hooks.json":
                if out.read_text() != rewrite(path.read_text(), names):
                    sys.exit(f"collision with different content: {rel}")
                continue
            out.write_text(rewrite(path.read_text(), names))
        else:
            shutil.copyfile(path, out)
        shutil.copymode(path, out)


def build(dst: Path) -> None:
    names = skill_map()
    hooks: dict[str, list] = {}
    for plugin in SOURCES:
        src = PLUGINS / plugin
        for child in sorted(src.iterdir()):
            if child.name in SKIP:
                continue
            if child.name == "skills":
                for skill in sorted(child.iterdir()):
                    copy_tree(skill, dst / "skills" / unified(plugin, skill.name), names)
            elif child.name == "hooks":
                copy_tree(child, dst / "hooks", names)
                spec = json.loads((child / "hooks.json").read_text())
                for event, groups in spec["hooks"].items():
                    hooks.setdefault(event, []).extend(groups)
            elif child.is_dir():
                copy_tree(child, dst / child.name, names)
            else:
                out = dst / child.name
                if out.exists():
                    sys.exit(f"collision at the plugin root: {child.name}")
                out.write_text(rewrite(child.read_text(), names))
    # Skill folders are renamed, so each SKILL.md `name` follows its folder.
    for skill_md in (dst / "skills").glob("*/SKILL.md"):
        text = skill_md.read_text()
        skill_md.write_text(re.sub(r"(?m)^name: .*$", f"name: {skill_md.parent.name}", text, count=1))
    (dst / "hooks" / "hooks.json").write_text(json.dumps({"hooks": hooks}, indent=2) + "\n")

    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    entry = next(p for p in market["plugins"] if p["name"] == TARGET)
    manifest = {
        "name": TARGET,
        "displayName": "Wyner (all in one)",
        "version": entry["version"],
        "description": entry["description"],
        "author": market["owner"],
        "homepage": f"https://github.com/hoangducbach/wyner-software-engineer-claude-marketplace/tree/main/plugins/{TARGET}",
        "repository": "https://github.com/hoangducbach/wyner-software-engineer-claude-marketplace",
        "keywords": entry.get("keywords", []),
        "license": "MIT",
        "icon": ".claude-plugin/icon.png",
    }
    (dst / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (dst / ".claude-plugin" / "plugin.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    icon = PLUGINS / TARGET / ".claude-plugin" / "icon.png"
    if icon.exists() and icon.parent != dst / ".claude-plugin":
        shutil.copyfile(icon, dst / ".claude-plugin" / "icon.png")
    readme = PLUGINS / TARGET / "README.md"
    if readme.exists() and readme.parent != dst:
        shutil.copyfile(readme, dst / "README.md")


def same_tree(a: Path, b: Path) -> list[str]:
    diffs = []
    cmp = filecmp.dircmp(a, b, ignore=["__pycache__"])
    diffs += [f"only in built: {x}" for x in cmp.left_only]
    diffs += [f"only in repo: {x}" for x in cmp.right_only]
    diffs += [f"differs: {x}" for x in cmp.diff_files]
    for sub in cmp.common_dirs:
        diffs += [f"{sub}/{d}" for d in same_tree(a / sub, b / sub)]
    return diffs


def main() -> int:
    check = "--check" in sys.argv
    with tempfile.TemporaryDirectory() as tmp:
        built = Path(tmp) / TARGET
        built.mkdir()
        build(built)
        target = PLUGINS / TARGET
        if check:
            diffs = same_tree(built, target) if target.exists() else ["plugins/wyner missing"]
            for d in diffs:
                print(f"✗ plugins/wyner out of date: {d}")
            return 1 if diffs else 0
        keep = {name: (target / name).read_bytes() for name in ("README.md", ".claude-plugin/icon.png") if (target / name).exists()}
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(built, target)
        for name, data in keep.items():
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            (target / name).write_bytes(data)
    print(f"built plugins/{TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
