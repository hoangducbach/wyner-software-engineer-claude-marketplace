# qg — Quality Gate

Three skills, one shared engine. Advisory only: it never edits code or runs builds.

```
/qg:feature [quick|standard|strict] [+S -P "reason"] [--base <ref>] [--yes]
/qg:bug     [quick|standard|strict] [--issue "<text>"] [--base <ref>] [--yes]
/qg:decide  [--profile <name> | --ask] [--base <option>] [--w AC=H,EF=L] [--adr]
```

- **feature / bug** grade the diff against fixed checks in six groups — Functional, Security,
  Reliability, Performance, Operability, Maintainability — each check with a fixed severity and
  mapped to ISO/IEC 25010:2023, OWASP Top 10:2025 / API Top 10:2023 and CWE. Verdict:
  **PASS**, **PASS WITH NOTES** or **BLOCK**. `bug` adds root cause, regression test and caller checks.
- **decide** picks one of 2–4 options: ATAM-lite scenarios, knock-out rules, weighted Pugh
  matrix against a datum, confidence from the score gap; `--adr` writes a Nygard ADR.

The front session parses and asks at most one question; grading runs in a subagent
(sonnet for quick/standard, opus for strict/decide).

## Install

```
/plugin install qg --marketplace hoangducbach/wyner-software-engineer-claude-marketplace
```

Or, after `claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace`:
`claude plugin install qg@wyner`.

## Configure per repository

Defaults live in `config.yml` at the plugin root. Put only the keys you change in `.claude/qg.yml` at the
repository root (see `examples/qg.yml`): `base_branch`, `mandatory_groups`, `disabled_checks`,
`severity_overrides`, `assumed_controls`, `privacy_law`, `decide_constraints`, `adr_dir`, `lang`.

## Files

| Path | Content |
|---|---|
| `skills/feature/`, `skills/bug/`, `skills/decide/` | The three commands; each sets its mode and hands over to the router |
| `router.md` | Shared front: level, profile, context, subagent |
| `config.yml` | Plugin defaults (override in `.claude/qg.yml`) |
| `modes/` | `feature.md`, `bug.md`, `decide.md` |
| `references/` | Checks: F0–F12 and B1–B4, S-Au/Az/In/Se/Cr/Pv/Ac/Dp/Rs, R1–R7, P1–P6, O1–O5, M1–M6 |
| `decide/` | Attribute weights and profiles, ADR template |
