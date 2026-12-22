---
name: setup
description: Shows and changes the whole wyner configuration in one place - every safety hook (ask, block or allow, all at once or one by one), the recommended permission deny rules, the commit check, the formatter, how sessions are named, the Quality Gate overrides of a project and its coding rules. Started by the user only.
argument-hint: "[show | allow all | SETTING VALUE] [--scope user|project|local]"
disable-model-invocation: true
compatibility: Claude Code with the wyner guard plugin. The Quality Gate and coding rules need the qg and kb plugins, session names the wf plugin. Needs python3.
metadata:
  author: wyner
  version: 1.1.0
---

# Set up wyner

ARGS = `$ARGUMENTS`

**Paths:** `scripts/…` is relative to the plugin root, `${CLAUDE_SKILL_DIR}/../..`. A name like `wyner:kb-init` is a skill in another wyner plugin; if it is not installed, say so and skip that setting.

## What can be set

| Setting | Values (default first) | What it covers |
|---|---|---|
| `guard` | `ask` · `block` · `allow` | All five safety hooks at once |
| `guard.bash` | follows `guard` | `rm -rf`, force push, `reset --hard`, `curl … \| sh` |
| `guard.secrets` | follows `guard` | Secrets in a commit |
| `guard.commit` | follows `guard` | Commit messages and AI attribution |
| `guard.pr` | follows `guard` | AI attribution in pull requests |
| `guard.files` | follows `guard` | `.env`, keys and credential files |
| `permissions` | `none` · `recommended` | Claude Code deny rules: refused in every mode, with no prompt (also `sudo`) |
| `commit-lint` | `on` · `off` | Conventional Commits check; the AI attribution check stays on |
| `format` | `on` · `off` | Formatting a file after Claude edits it |
| `session-names` | `on` · `off` · a pattern | How Claude names sessions: the wyner pattern, no rule at all, or your own such as `<repo> / <summary>` |
| Quality Gate | none · `.claude/qg.yml` | `base_branch`, `lang`, `privacy_law`, `default_level`, … for this project |
| Coding rules | none · `.claude/rules/wyner/` | Installed in this project by `wyner:kb-init` |

- `ask` prompts on a risky action, `block` refuses it, `allow` lets it through.
- `guard <mode> --all` sets every hook to that mode and clears the modes set on single hooks.
- A `session-names` pattern is one line and contains `<summary>`. Quote it in the shell. A session the user named is never renamed, whatever the value.
- `permissions` and the hooks are separate layers. With `recommended`, `rm -rf` stays refused even when `guard` is `allow`.
- Scopes, broad to narrow; the narrowest wins: `user` (every project, the default), `project` (shared with the team through git), `local` (this project, this machine).

## Steps

1. Show the current state:

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/../../scripts/wyner_config.py" show
   ```

2. Read ARGS:
   - `show` → stop here.
   - `allow all` → `guard allow --all`; follow "Lowering protection".
   - A setting and a value → go to step 3 with it.
   - Nothing → show the table with the current values, then ask what to change and for which scope.
     Offer for the hooks: ask, block, allow all, or one by one. Offer for session names: the wyner
     pattern, an own pattern, or no rule.
3. Apply only what the user chose:
   - Rows down to `session-names`: `wyner_config.py set <setting> <value> --scope <scope>`; `reset <setting>` goes back to the default.
   - Quality Gate: write only the keys the user changes to `.claude/qg.yml`. Keep the keys already there.
   - Coding rules: load `wyner:kb-init`.
4. Show the state again and say that new sessions use it.

## Lowering protection

Any change that protects less (`block` to `ask`, anything to `allow`, removing deny rules) is made by
the user, not by Claude:

- The script refuses it without a person at a terminal, says what would be lost, and prints the
  command to run. Give the user that command.
- Never get around it: do not edit the settings file, set the variable, fake a terminal or disable the plugin.
- For `allow`, suggest `--scope local` and a `reset` when they are done. Claude Code's own
  permission mode still applies.
