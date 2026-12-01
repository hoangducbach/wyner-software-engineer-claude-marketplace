---
name: kb-ops
description: Wyner delivery and operations knowledge plus document templates. CI/CD, Docker and IaC rules, logging, metrics and tracing, dependency policy and licenses, git workflow (branches, Conventional Commits, PR size, SemVer, CHANGELOG), documentation standards, a concise writing style (BLUF, plain language, Vale), and templates for PR, ADR, design doc, README, runbook, postmortem, bug report and CHANGELOG. Use when writing a commit message or PR, adding a dependency, changing CI, a Dockerfile or Terraform, adding logs or metrics, or writing any of those documents, or any text meant to be short and clear. Not for code style (use wyner:kb-code) or security controls (use wyner:sec-secure-coding).
metadata:
  author: wyner
  version: 1.0.0
---

# Delivery and operations standards (wyner:kb-ops)

A lookup, not a procedure. Read only what the task needs. Files are in `${CLAUDE_SKILL_DIR}/`.

| Question | Read |
|---|---|
| Pipelines, containers, IaC, environments, deploy and rollback | `references/devops.md` |
| What to log, structured logs, metrics, traces, alerts | `references/logging-observability.md` |
| Adding or upgrading a dependency, licenses, pinning | `references/dependencies.md` |
| Branches, commit messages, PR size and description, SemVer, tags | `references/git-workflow.md` |
| README, API docs, code comments, ADRs, docs-as-code | `references/documentation.md` |
| How to write anything short and clear (BLUF, sentence length, words to cut, Diátaxis, Vale) | `references/writing-style.md` |

| Document | Template |
|---|---|
| Pull request description | `templates/pr.md` |
| Architecture decision record | `templates/adr.md` |
| Design doc / RFC | `templates/design-doc.md` |
| README | `templates/readme.md` |
| Runbook, rollback plan | `templates/runbook.md` |
| Postmortem | `templates/postmortem.md` |
| Bug report | `templates/bug-report.md` |
| CHANGELOG (Keep a Changelog) | `templates/changelog.md` |

Container and infrastructure security, secrets and supply chain: `wyner:sec-secure-coding`.
