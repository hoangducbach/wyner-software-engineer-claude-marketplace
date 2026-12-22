# Wyner — Software engineering plugins for Claude Code

A Claude Code plugin marketplace that makes Claude plan, code, test and review like a
disciplined senior engineer. Light by default: for a normal request Claude follows the rules and
does only what you asked; the full process runs when you ask for it ("thorough",
"production-ready", "kỹ", "đầy đủ") or call a command.

## Install

```bash
claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace
```

Then pick **one** of two ways. Same skills, hooks and agents; only the names differ.

| | Install | Names |
|---|---|---|
| **All in one** | `claude plugin install wyner@wyner` | `/wyner:qg-feature`, `wyner:wf-plan`, `wyner:kb-code`, `wyner:cr-peer-review`, … |
| **Separate plugins** | `claude plugin install wf@wyner` and the same for `qg`, `cr`, `sec`, `kb`, `guard` | `/qg:feature`, `wf:plan`, `kb:code`, `cr:peer-review`, … |

Separate plugins let you install only what you want and turn one off on its own (for example
`guard`). Don't install both ways: every skill would appear twice and every hook would run twice.
Inside Claude Code, `/plugin` lists them all under the `wyner` marketplace.

## Plugins

| Plugin | What it gives you | Use it |
|---|---|---|
| **`wf`** — workflow | Every session: depth rule, non-negotiables, principles, skill map, detected stack. Skills: `dev-workflow` (classify → lightest safe path → gates with evidence), `plan`, `implement-feature` (test-first), `debug`, `test`, `refactor`, `ship`, `pr-followup` (review rounds after the PR is open). Checklists: DoR, DoD, release | `/wf:dev-workflow`, or just ask; it triggers on "build / fix / ship …" |
| **`qg`** — quality gate | Pre-merge verdict on fixed scales mapped to ISO/IEC 25010, OWASP, CWE; or one decision among 2–4 options (ATAM-lite + weighted Pugh, optional ADR) | `/qg:feature`, `/qg:bug`, `/qg:decide` |
| **`cr`** — code review | `peer-review` (Blocker / Major / Minor, verdict), `pr-review-message` (PR vs. the ticket's AC, inline comments on the exact file and line), `code-reviewer` agent; review standards and severity crosswalk | "review my changes", "review PR 482" |
| **`sec`** — security | `appsec-review` (OWASP-mapped findings, scanners, threat model, verdict), `secure-coding` knowledge, `security-auditor` agent | "security check on my branch" |
| **`kb`** — knowledge base | What Claude looks up while coding: `code` (principles, naming, errors, testing, Python / TypeScript / Rust), `ui` (UI rules against AI slop, slop review, `DESIGN.md` template, outside resource map), `design` (architecture, patterns, cloud patterns, Well-Architected, API, DB, performance), `ops` (CI/CD, observability, deps, git, docs, writing style + Vale, templates). `kb:init` copies the rules into a project | Loads by itself when relevant; `kb:init` runs by itself in a repo without the rules |
| **`guard`** — safety hooks | `/guard:setup` configures all of wyner. Blocks destructive commands, force pushes, `--no-verify`, credential reads; secret scan and Conventional Commit lint on `git commit`; no AI attribution in commits or PRs; formatter after edits | Always on once installed |

Typical flow for a feature: `wf` keeps the rules in context → `kb` / `sec:secure-coding` answer
"how should this be done here" while coding → `wf:implement-feature` builds test-first →
`cr:peer-review` (and `sec:appsec-review` when risky) → `/qg:feature` gives the merge verdict.

## Where it came from

The plugins package the `workflow/` setup from
[hoangducbach/skills](https://github.com/hoangducbach/skills) plus the Quality Gate skill.

| `workflow/.claude/…` | Now in |
|---|---|
| `CLAUDE.md` (always loaded) | `wf` SessionStart hook → `plugins/wf/context/engineering.md` |
| `skills/dev-workflow`, `skills/implement-feature`, `checklists/` | `wf` |
| `skills/peer-review`, `skills/pr-review-message`, `standards/code-review.md` | `cr` |
| `skills/appsec-review`, `security/`, `scripts/run_scanners.sh` | `sec` |
| `rules/core`, `rules/languages`, `standards/` (rest), `templates/` | `kb` (`code`, `design`, `ops`) |
| `hooks/` (except session start), `scripts/check_commit_msg.py` | `guard` (plus new `pr_text_check.py`, `scripts/ai_marks.py`) |
| `settings.json` permission deny rules | `plugins/guard/settings.recommended.json` (plugins cannot set permissions; `/guard:setup` adds it) |
| `.claude/skills/qg/` | `qg` (split into `qg:feature`, `qg:bug`, `qg:decide`) |

Two things a plugin cannot do the way `install.sh` did, and what replaces them:

- **Path-scoped rules** (`paths:` frontmatter) only load from the project's own `.claude/rules/`.
  `kb:init` copies them there (it runs by itself when the folder is missing); commit the result.
- **Permission rules** cannot ship in a plugin. `guard`'s hooks enforce the same denials; the
  deny list is in `plugins/guard/settings.recommended.json` for a second layer.

`third-party/pstack-claude` from the source repo is not part of this marketplace (it routes every
task through its own mode, which conflicts with "light by default"). Add its own marketplace if you
want it.

## Settings

Type `/wyner:setup` (`/guard:setup` with the separate plugins) to see and change everything: each
safety hook, permission deny rules, commit check, formatter, session names, Quality Gate overrides,
coding rules.
A change that lowers protection is confirmed by you in a terminal. What it writes:

- `env` and `permissions.deny` in a Claude Code settings file (user, project or local).

- `.claude/qg.yml` — Quality Gate overrides (base branch, constraints for `decide`, privacy law,
  language). Example: `plugins/qg/examples/qg.yml`.
- `.claude/rules/wyner/`, `.vale/styles/Wyner/`, `.vale.ini` — written by `kb:init`.
- Project facts (build commands, domain terms) stay in the project's own `CLAUDE.md`.

## What runs by itself

Every skill and agent loads on its own when the request matches its description (Claude always
sees each skill's name and description), and the `wf` session banner adds a map of which skill
to use for what. The `guard` hooks run on every matching tool call. The Quality Gate
and the setup are manual: type `/qg:feature`, `/qg:bug`, `/qg:decide` or `/guard:setup`.

## One severity scale

Every review (`cr:peer-review`, `cr:pr-review-message`, `sec:appsec-review`, `qg:feature`,
`qg:bug`) rates findings **Blocker / Major / Minor** (+ Question) and ends with **BLOCK / PASS WITH
NOTES / PASS**. On a pull request the same scale reads **Blocker / Should / Nit** (+ FYI)
and the verdict is **Request changes / Comment / Approve**.
Definitions: `plugins/cr/skills/peer-review/references/severity-levels.md`.

## License

MIT, see [LICENSE](LICENSE).

## Develop

See [CONTRIBUTING.md](CONTRIBUTING.md). Edit the six separate plugins only; `plugins/wyner` is
generated from them. Before every commit:

```bash
python3 tools/build_unified.py
```

```bash
python3 tools/check.py
```

```bash
claude plugin validate .
```
