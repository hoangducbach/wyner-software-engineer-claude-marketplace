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
| Turn a request into ACs and slices | `wyner:wf-plan` | — | `threat-modeling.md`, `privacy-data.md` in `wyner:sec-secure-coding` |
| Design, RFC, ADR | `wyner:kb-design` + `/wyner:qg-decide --adr` | — | `architecture.md`, `design-patterns.md`, `cloud-design-patterns.md`, `well-architected.md`, `api-design.md`, `database.md` |
| Choose between 2–4 options | `/wyner:qg-decide` | runs its own subagent | `qg` weights and knock-out rules |
| Build a feature test-first | `wyner:wf-implement-feature` | — | `wyner:kb-code` (`testing.md`, language file); `input-output.md` in `wyner:sec-secure-coding` |
| Build or review a screen, component or stylesheet | `wyner:kb-ui` | — | `ui.md`, `slop-review.md`, the project's `DESIGN.md` |
| Write or extend tests, fix flaky tests | `wyner:wf-test` | — | `testing.md` in `wyner:kb-code` |
| Restructure without behavior change | `wyner:wf-refactor` | — | `principles.md`, `code-structure.md` in `wyner:kb-code` |
| Find a bug's cause and fix it | `wyner:wf-debug` | — | `testing.md` in `wyner:kb-code`; `logging-observability.md` in `wyner:kb-ops` |
| Schema or data migration, API endpoints | `wyner:kb-design` | — | `database.md`, `api-design.md`; `api-security.md` in `wyner:sec-secure-coding` |
| Review a diff | `wyner:cr-peer-review` | `wyner:code-reviewer` | `code-review-standard.md` in `wyner:cr-peer-review` |
| Draft a paste-ready PR review message | `wyner:cr-pr-review-message` | — | the ticket's acceptance criteria |
| Pre-merge verdict | `/wyner:qg-feature`, `/wyner:qg-bug` | runs its own subagent | ISO/IEC 25010, OWASP, CWE checks in `qg` |
| Security audit, threat model | `wyner:sec-appsec-review` | `wyner:security-auditor` | all of `wyner:sec-secure-coding` |
| Dependency risk | `wyner:sec-secure-coding` | — | `supply-chain.md`; `dependencies.md` in `wyner:kb-ops` |
| Performance investigation | `wyner:kb-design` | — | `performance.md`; `logging-observability.md` in `wyner:kb-ops` |
| Handle review comments, bot findings, merges from main on an open PR | `wyner:wf-pr-followup` | — | `git-workflow.md`, `writing-style.md` in `wyner:kb-ops` |
| Commit, PR, release | `wyner:wf-ship` | — | `git-workflow.md`, `templates/pr.md`, `templates/changelog.md` in `wyner:kb-ops` |
| CI/CD, Docker, IaC, observability | `wyner:kb-ops` | — | `devops.md`, `logging-observability.md`; `infra-container.md`, `secrets.md` in `wyner:sec-secure-coding` |
| Release, rollback plan | `checklists/release-checklist.md` | — | `git-workflow.md`, `templates/runbook.md` in `wyner:kb-ops`; pre-release checklist in `wyner:sec-secure-coding` |
| Postmortem, README, runbook | `wyner:kb-ops` | — | `documentation.md`, `templates/` |

## Agent tool access

Least privilege, so a reviewer cannot quietly "fix" what it is reviewing.

| Agent | Can read | Can write code | Can run commands |
|---|---|---|---|
| `wyner:code-reviewer` | yes | **no** | read-only (git, tests, linters) |
| `wyner:security-auditor` | yes | **no** | scanners and read-only commands |

## Independence rules

- The agent that wrote a change doesn't review it. Review and security agents get the diff and
  the acceptance criteria, not the implementer's reasoning.
- Reviewers report; the author fixes. After fixes, re-review the changed parts.
- If no agent is available (or the user wants it light), say plainly that the review was a
  self-check, so nobody mistakes it for an independent one.
