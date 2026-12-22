# wf — Workflow

Makes Claude work like a disciplined senior engineer, light by default.

- **Every session** (SessionStart hook): the depth rule (light by default, deep on "thorough",
  "production-ready", "kỹ", "đầy đủ"), the non-negotiables, the core principles, a map of which
  wyner skill to load for which question, how to name sessions, and the detected stack with the project's own lint
  and test commands.
- **`/wf:dev-workflow`** classifies the task (feature, bugfix, refactor, hotfix, infra), runs only
  the phases it needs, and reports each gate with evidence. In deep mode it hands review to the
  `cr:code-reviewer` and `sec:security-auditor` agents and finishes with `/qg:feature` or `/qg:bug`.
- **`/wf:plan`** turns an issue into a goal, an acceptance-criteria checklist and vertical slices.
  AC rules: write the result, not how; easy to observe; checkable by hand (a `Check:` line);
  specific to this issue (generic items are DoD); error cases start with "If".
- **`/wf:implement-feature`** builds test-first: red, green, refactor, verify, self-check.
- **`/wf:debug`** reproduce → root cause → failing test → smallest fix → same pattern elsewhere.
- **`/wf:test`** fill test gaps by risk, prove each test can fail, fix flaky tests at the source.
- **`/wf:refactor`** pin behavior with tests, then small steps that keep them green, no behavior change.
- **`/wf:ship`** Definition of Done check, Conventional Commits, PR description (what/why, ACs,
  verification, rollback), SemVer release; never AI attribution, never a `claude/…` branch.
- **`/wf:pr-followup`** after the PR is open: read every comment once, group by root cause, fix
  each cause once, push back on low-value findings, simplify after two or three bot rounds, merge
  main safely, reply in one or two sentences.
- `checklists/`: Definition of Ready, Definition of Done, release checklist.

`WYNER_SESSION_NAMES` changes how sessions are named: `off` drops the rule, a one-line pattern with
`<summary>` replaces it. `/guard:setup` sets it.

Works alone; uses `kb`, `cr`, `sec` and `qg` when installed. Needs `python3` and `git`.

## Install

```
/plugin install wf --marketplace hoangducbach/wyner-software-engineer-claude-marketplace
```

Or, after `claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace`:
`claude plugin install wf@wyner`.
