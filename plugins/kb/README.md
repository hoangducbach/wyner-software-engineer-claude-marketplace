# kb — Knowledge Base

Software engineering standards that Claude looks up while it codes. Each skill is an index:
its description tells Claude when to load it, and its table points to the one file the
question needs, so nothing is loaded up front.

| Skill | Covers |
|---|---|
| `kb:code` | Principles (KISS, YAGNI, DRY, SOLID), naming, code structure, error handling, testing, Python / TypeScript / Rust style from the Google style guides |
| `kb:design` | Architecture, design patterns, cloud design patterns, Well-Architected review, API design, database and migrations, performance |
| `kb:ui` | UI rules against AI slop: less text, one typeface, spacing scale, color with meaning, one icon set, real data, motion on state change; slop review; `DESIGN.md` template; map of outside resources (references, checklists, components, icons, backgrounds, mockups) |
| `kb:ops` | CI/CD, Docker, IaC, logging and observability, dependencies, git workflow, documentation, the writing style (BLUF, plain language, Vale), and templates (PR, ADR, design doc, README, runbook, postmortem, bug report, CHANGELOG) |
| `kb:init` | Runs on its own when a project has no `.claude/rules/wyner/` (or on request, `/kb:init`): copies the rules into the project's `.claude/rules/wyner/` so they load automatically, the language and topic rules only for matching files |

Every file starts with the precedence note: the project's own tooling and the surrounding
code's style win. Security standards are in the `sec` plugin.

## Install

```
/plugin install kb --marketplace hoangducbach/wyner-software-engineer-claude-marketplace
```

Or, after `claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace`:
`claude plugin install kb@wyner`.
