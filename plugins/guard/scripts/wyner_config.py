#!/usr/bin/env python3
"""Show and change every wyner setting that lives in Claude Code's settings files.

Usage:
  wyner_config.py show
  wyner_config.py set <setting> <value> [--scope user|project|local]
  wyner_config.py set guard <mode> --all    also clears the modes of single hooks
  wyner_config.py reset <setting> [--scope user|project|local]

Settings: `guard` (all safety hooks), `guard.bash|secrets|commit|pr|files` (one hook; follows `guard`
until set), `permissions` (the recommended deny rules), `commit-lint`, `format`,
`session-names` (`on`, `off`, or your own pattern such as '<repo> / <summary>').
Scopes: user = ~/.claude/settings.json (default), project = .claude/settings.json (shared with the
team), local = .claude/settings.local.json (this machine only). The narrowest scope wins.

A change that lowers protection works only when a person confirms it in a terminal.
Exit: 0 done, 2 bad input or unreadable settings, 3 not confirmed.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "hooks"))
from _common import GUARD_MODES, GUARD_VARIABLE, HOOK_VARIABLES, guard_mode  # noqa: E402

SCOPES = ("user", "project", "local")  # broad to narrow
STRENGTH = {"allow": 0, "ask": 1, "block": 2}
HOOKS = {  # setting → (hook, what it checks)
    "guard.bash": ("guard_bash", "rm -rf, force push, reset --hard, curl | sh"),
    "guard.secrets": ("secret_scan", "secrets in a commit"),
    "guard.commit": ("commit_msg_check", "commit messages and AI attribution"),
    "guard.pr": ("pr_text_check", "AI attribution in pull requests"),
    "guard.files": ("protect_files", ".env, keys and credential files"),
}
VARIABLES = {  # setting → (environment variable, allowed values)
    "guard": (GUARD_VARIABLE, GUARD_MODES),
    **{name: (HOOK_VARIABLES[hook], GUARD_MODES) for name, (hook, _) in HOOKS.items()},
    "commit-lint": ("WORKFLOW_COMMIT_LINT", ("on", "off")),
    "format": ("WYNER_FORMAT_ON_EDIT", ("on", "off")),
    "session-names": ("WYNER_SESSION_NAMES", ("on", "off")),
}
PERMISSION_VALUES = ("none", "recommended")
RECOMMENDED = json.loads((PLUGIN_ROOT / "settings.recommended.json").read_text(encoding="utf-8"))["permissions"]["deny"]


class ConfigError(Exception):
    pass


def check_value(setting: str, value: str) -> None:
    allowed = PERMISSION_VALUES if setting == "permissions" else VARIABLES[setting][1]
    if value in allowed:
        return
    if setting == "session-names":
        if "<summary>" in value and len(value) <= 200 and value.isprintable() and "`" not in value:
            return
        raise ConfigError("session-names takes on, off, or a one-line pattern with <summary>, up to 200 characters")
    raise ConfigError(f"{setting} takes {', '.join(allowed)}, not {value!r}")


def settings_file(scope: str, project: Path) -> Path:
    if scope == "user":
        return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "settings.json"
    return project / ".claude" / ("settings.json" if scope == "project" else "settings.local.json")


def deny_rules(data: dict) -> list:
    return data.get("permissions", {}).get("deny", [])


def load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise ConfigError(f"{path} is not valid JSON ({error}). Fix it first; nothing was changed.")
    if not (isinstance(data, dict) and isinstance(data.get("env", {}), dict)
            and isinstance(data.get("permissions", {}), dict) and isinstance(deny_rules(data), list)):
        raise ConfigError(f"{path} does not have the shape of a settings file. Nothing was changed.")
    return data


def save(path: Path, data: dict) -> None:
    path = path.resolve()  # write through a link instead of replacing it
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if path.exists():
        shutil.copymode(path, temporary)
    os.replace(temporary, path)


def changed(data: dict, setting: str, value: str | None) -> dict:
    """A copy of one settings file with the setting at `value`, or without it when None."""
    data = copy.deepcopy(data)
    if setting == "permissions":
        rules = deny_rules(data)
        if value == "recommended":
            data.setdefault("permissions", {})["deny"] = rules + [r for r in RECOMMENDED if r not in rules]
        elif rules:
            data["permissions"]["deny"] = [r for r in rules if r not in RECOMMENDED]
    elif value is None:
        data.get("env", {}).pop(VARIABLES[setting][0], None)
    else:
        data.setdefault("env", {})[VARIABLES[setting][0]] = value
    return data


def lowered(before: list[dict], after: list[dict]) -> list[str]:
    """What the settings files (broad to narrow) protect less after a change than before it."""
    def merged(files: list[dict]) -> dict[str, str]:
        return {k: str(v) for data in files for k, v in data.get("env", {}).items()}

    old, new = merged(before), merged(after)
    losses = []
    for name, (hook, about) in HOOKS.items():
        was, now = guard_mode(hook, old), guard_mode(hook, new)
        if STRENGTH[now] < STRENGTH[was]:
            losses.append(f"{name}: {was} → {now} ({about})")
    kept = {rule for data in after for rule in deny_rules(data)}
    removed = {rule for data in before for rule in deny_rules(data)} - kept
    if removed:
        losses.append(f"permissions: {len(removed)} deny rule(s) removed")
    return losses


def show(project: Path) -> None:
    files = {scope: settings_file(scope, project) for scope in SCOPES}
    loaded = {scope: load(path) for scope, path in files.items()}

    def row(name: str, value: str, source: str, about: str) -> None:
        print(f"{name:<14} {value:<12} {source:<12} {about}")

    def find(variable: str) -> tuple[str, str] | None:
        found = None
        for scope in SCOPES:
            value = loaded[scope].get("env", {}).get(variable)
            if value:
                found = (str(value), str(files[scope]))
        return found

    abouts = {"guard": "all safety hooks: " + ", ".join(GUARD_MODES), **{name: about for name, (_, about) in HOOKS.items()},
              "commit-lint": "Conventional Commits check: on, off", "format": "format a file after an edit: on, off",
              "session-names": "how Claude names sessions: on, off, or your own pattern"}
    for name, (variable, values) in VARIABLES.items():
        found = find(variable)
        if found:
            row(name, found[0], found[1], abouts[name])
        elif name in HOOKS:
            row(name, (find(GUARD_VARIABLE) or (values[0],))[0], "from guard", abouts[name])
        else:
            row(name, values[0], "default", abouts[name])

    present = [rule for rule in RECOMMENDED if any(rule in deny_rules(data) for data in loaded.values())]
    state = "none" if not present else "recommended" if len(present) == len(RECOMMENDED) else "partial"
    where = ", ".join(str(files[s]) for s in SCOPES if set(deny_rules(loaded[s])) & set(RECOMMENDED)) or "default"
    row("permissions", state, where, f"{len(present)} of {len(RECOMMENDED)} recommended deny rules")
    for name, path in (("quality-gate", ".claude/qg.yml"), ("rules", ".claude/rules/wyner")):
        row(name, "found" if (project / path).exists() else "none", str(project / path), "")


def confirmed_by_person(losses: list[str], command: list[str]) -> bool:
    print("This lowers protection:\n  " + "\n  ".join(losses), file=sys.stderr)
    if not sys.stdin.isatty():
        print("It needs a person. Run this in your own terminal:\n" + " ".join(map(shlex.quote, command)), file=sys.stderr)
        return False
    print("Type yes to confirm: ", end="", flush=True)
    if sys.stdin.readline().strip().lower() == "yes":
        return True
    print("Not confirmed. Nothing was changed.", file=sys.stderr)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Show or change wyner settings.")
    parser.add_argument("--project", type=Path, default=Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("show")
    for command in ("set", "reset"):
        sub = commands.add_parser(command)
        sub.add_argument("setting", choices=[*VARIABLES, "permissions"])
        if command == "set":
            sub.add_argument("value")
            sub.add_argument("--all", action="store_true", help="with guard: every hook follows this mode")
        sub.add_argument("--scope", choices=SCOPES, default="user")
    args = parser.parse_args()
    project = args.project.resolve()

    try:
        if args.command == "show":
            show(project)
            return 0
        value = getattr(args, "value", None)
        every_hook = getattr(args, "all", False)
        if args.command == "set":
            check_value(args.setting, value)
        if every_hook and args.setting != "guard":
            raise ConfigError("--all works only with guard")

        path = settings_file(args.scope, project)
        broader = [load(settings_file(s, project)) for s in SCOPES[:SCOPES.index(args.scope)]]
        data = load(path)
        new = changed(data, args.setting, value)
        for hook_setting in HOOKS if every_hook else ():
            new = changed(new, hook_setting, None)
        if new == data:
            print(f"Nothing to change in {path}")
            return 0
        losses = lowered([*broader, data], [*broader, new])
        command = ["python3", os.path.abspath(__file__), "--project", str(project), args.command, args.setting,
                   *([value] if value else []), *(["--all"] if every_hook else []), "--scope", args.scope]
        if losses and not confirmed_by_person(losses, command):
            return 3
        save(path, new)
    except (ConfigError, OSError) as error:
        print(f"wyner_config: {error}", file=sys.stderr)
        return 2
    print(f"{args.command} {args.setting} in {path}. New sessions use it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
