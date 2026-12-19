# Routing: task, skill, agent

Which wyner skill or agent to use for which job. Agents run in **deep** mode or when the user
asks; at light depth do the work yourself with the same skill. A skill whose plugin is not
installed: do the phase yourself with the project's conventions and say so.

## Contents
- Skill and agent routing
- Agent tool access
- Independence rules

## Skill and agent routing

| Need | Skill or command | Agent | Knowledge it reads |
|---|---|---|---|
| Turn a request into ACs and slices | `wf:plan` | — | `threat-modeling.md`, `privacy-data.md` in `sec:secure-coding` |
| Design, RFC, ADR | `kb:design` + `/qg:decide --adr` | — | `architecture.md`, `design-patterns.md`, `cloud-design-patterns.md`, `well-architected.md`, `api-design.md`, `database.md` |
| Choose between 2–4 options | `/qg:decide` | runs its own subagent | `qg` weights and knock-out rules |
| Build a feature test-first | `wf:implement-feature` | — | `kb:code` (`testing.md`, language file); `input-output.md` in `sec:secure-coding` |
| Build or review a screen, component or stylesheet | `kb:ui` | — | `ui.md`, `slop-review.md`, the project's `DESIGN.md` |
| Write or extend tests, fix flaky tests | `wf:test` | — | `testing.md` in `kb:code` |
| Restructure without behavior change | `wf:refactor` | — | `principles.md`, `code-structure.md` in `kb:code` |
| Find a bug's cause and fix it | `wf:debug` | — | `testing.md` in `kb:code`; `logging-observability.md` in `kb:ops` |
| Schema or data migration, API endpoints | `kb:design` | — | `database.md`, `api-design.md`; `api-security.md` in `sec:secure-coding` |
| Review a diff | `cr:peer-review` | `cr:code-reviewer` | `code-review-standard.md` in `cr:peer-review` |
| Draft a paste-ready PR review message | `cr:pr-review-message` | — | the ticket's acceptance criteria |
| Pre-merge verdict | `/qg:feature`, `/qg:bug` | runs its own subagent | ISO/IEC 25010, OWASP, CWE checks in `qg` |
| Security audit, threat model | `sec:appsec-review` | `sec:security-auditor` | all of `sec:secure-coding` |
| Dependency risk | `sec:secure-coding` | — | `supply-chain.md`; `dependencies.md` in `kb:ops` |
| Performance investigation | `kb:design` | — | `performance.md`; `logging-observability.md` in `kb:ops` |
| Handle review comments, bot findings, merges from main on an open PR | `wf:pr-followup` | — | `git-workflow.md`, `writing-style.md` in `kb:ops` |
| Commit, PR, release | `wf:ship` | — | `git-workflow.md`, `templates/pr.md`, `templates/changelog.md` in `kb:ops` |
| CI/CD, Docker, IaC, observability | `kb:ops` | — | `devops.md`, `logging-observability.md`; `infra-container.md`, `secrets.md` in `sec:secure-coding` |
| Release, rollback plan | `checklists/release-checklist.md` | — | `git-workflow.md`, `templates/runbook.md` in `kb:ops`; pre-release checklist in `sec:secure-coding` |
| Postmortem, README, runbook | `kb:ops` | — | `documentation.md`, `templates/` |

## Agent tool access

Least privilege, so a reviewer cannot quietly "fix" what it is reviewing.

| Agent | Can read | Can write code | Can run commands |
|---|---|---|---|
| `cr:code-reviewer` | yes | **no** | read-only (git, tests, linters) |
| `sec:security-auditor` | yes | **no** | scanners and read-only commands |

## Independence rules

- The agent that wrote a change doesn't review it. Review and security agents get the diff and
  the acceptance criteria, not the implementer's reasoning.
- Reviewers report; the author fixes. After fixes, re-review the changed parts.
- If no agent is available (or the user wants it light), say plainly that the review was a
  self-check, so nobody mistakes it for an independent one.
