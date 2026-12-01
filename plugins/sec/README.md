# sec — Security

- **`sec:secure-coding`** — security standards Claude looks up while coding: OWASP Top 10:2025
  map, API Security Top 10, auth and sessions, input and output, secrets, crypto, privacy,
  supply chain, containers and IaC, threat modeling, agent safety, review and pre-release checklists.
- **`sec:appsec-review`** — security review of a diff or design: scanners (gitleaks, semgrep,
  osv-scanner, trivy, checkov when installed; skipped ones named "not run"), data-flow review,
  threat model when needed, OWASP-mapped findings, Blocker / Major / Minor findings, verdict BLOCK / PASS WITH NOTES / PASS (the same scale as `cr` and `qg`).
- **`sec:security-auditor` agent** — an independent, read-only auditor for the security gate.

Reports only; stays local (no payloads to real systems); never prints a secret's value.

## Install

```
/plugin install sec --marketplace hoangducbach/wyner-software-engineer-claude-marketplace
```

Or, after `claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace`:
`claude plugin install sec@wyner`.
