# Contributing

How the plugins are laid out and written, so each new file fits the rest.

## Layout

```
.claude-plugin/marketplace.json     marketplace "wyner", one entry per plugin
plugins/<name>/
  .claude-plugin/plugin.json        name = folder name, short (wf, qg, cr, sec, kb, guard)
  README.md                         what it does, how to use it (≥ 40 words)
  skills/<skill>/SKILL.md           one folder per skill, kebab-case
  skills/<skill>/references/        knowledge used by that skill only
  agents/, hooks/hooks.json, scripts/, checklists/, context/   when the plugin needs them
tools/check.py                      repository checks
tools/test_*.py                     tests for plugin scripts, run by check.py
tools/build_unified.py              builds plugins/wyner from the six plugins
```

`plugins/wyner` is generated: every skill becomes `wyner:<plugin>-<skill>` (`guard:setup`, which
covers every plugin, becomes `wyner:setup`) and every
cross-reference is rewritten to match. Never edit it by hand. Change the separate plugin, run
`python3 tools/build_unified.py`, and commit both. `tools/check.py` fails when it is out of date.
Only its `README.md` and icon are hand-written. Bump the `wyner` version in `marketplace.json`
whenever any plugin's version changes.

Plugin names are short abbreviations (`wf` workflow, `qg` quality gate, `cr` code review,
`sec` security, `kb` knowledge base); a word that has no common abbreviation stays whole (`guard`).

## One home per fact

Each standard lives in exactly one file. Everything else points to it:

| Pointing to | Write |
|---|---|
| A file in the same skill | `references/<file>.md` |
| A file elsewhere in the same plugin | its path from the plugin root: `scripts/…`, `checklists/…`, `skills/<skill>/references/…` |
| A file in another plugin | the file name and the skill: `` `testing.md` in `kb:code` `` |

Skills tell Claude that `references/` is relative to the skill directory (`${CLAUDE_SKILL_DIR}`)
and other paths are relative to the plugin root (`${CLAUDE_SKILL_DIR}/../..`). A command in a
`SKILL.md` uses `"${CLAUDE_SKILL_DIR}/../../scripts/<script>"`; hooks use `${CLAUDE_PLUGIN_ROOT}`.

A plugin must work alone. When it uses another wyner plugin, it says what to do if that plugin
is not installed.

Exception: `scripts/detect_stack.py` ships in both `wf` and `cr`. Edit it in `wf` and copy it to
`cr`; `tools/check.py` fails if they differ.

## Rule, standard and security files

Each file covers one topic, stays under 300 lines, and for each rule gives the rule, why it
exists, ✅ good and ❌ bad examples, how to verify it, and when not to apply it. Every file starts
with the precedence note (the project's own tooling and the surrounding code's style win) and
ends with **Sources** (Google style guides and eng-practices, OWASP, ASVS, CWE, ISO/IEC 25010,
SLSA, 12-Factor, Conventional Commits, SemVer, …), summarized in your own words.

Files under `kb/skills/code/references/` and the `api-design`, `database` and `devops` files
keep their `paths:` frontmatter: `/kb:init` copies them into a project's `.claude/rules/`.

## Skills

Follow Anthropic's guide to building skills and these conventions:

- `name` matches the folder; never contains "claude" or "anthropic"; doesn't reuse a built-in
  skill name (hence `peer-review`, `appsec-review`).
- `description` under 1,024 characters, no `<` or `>`: what it does, when to use it in the
  user's own words, then key capabilities. Add negative triggers when two skills overlap
  ("Not for X; use cr:peer-review").
- Don't put `: ` inside an unquoted frontmatter value; quote it or reword.
- `metadata` holds `author: wyner` and `version`.
- Body under 500 lines; detail goes to `references/`. Say when to read each reference file.
  Anything that must be right every time belongs in a script, not prose.
- A skill with side effects or a fixed procedure the user starts (`/qg:feature`, `/qg:bug`, `/qg:decide`, `/guard:setup`) sets
  `disable-model-invocation: true`.

## Versioning

Bump `version` in the plugin's `plugin.json` and its entry in `marketplace.json` together
(SemVer: a changed verdict rule, check ID or command argument is MAJOR; a new check or skill is
MINOR; wording is PATCH). Users get updates with `claude plugin marketplace update wyner`.

## Before committing

```bash
python3 tools/build_unified.py
```

```bash
python3 tools/check.py
```

```bash
claude plugin validate .
```

Test a plugin locally without installing it: `claude --plugin-dir plugins/<name>`.
