# cr — Code Review

Senior code review that reports, never edits.

- **`cr:peer-review`** — review a diff, branch, PR or paths. Findings labelled blocker, should,
  nit or question, each with `file:line`, why it matters and a fix; verdict approve, approve
  with comments, or request changes. Light by default (about seven findings), deep on request.
- **`cr:pr-review-message`** — review a GitHub PR against the ticket's acceptance criteria,
  conventions and regressions, then draft a paste-ready message (bugs, suggestions, nits).
  Never posts unless asked.
- **`cr:code-reviewer` agent** — an independent, read-only reviewer for the review gate.

`skills/peer-review/references/review-standards.md` lists the standards behind the labels
(Google eng-practices, IEEE 1028, ISO/IEC 20246, Conventional Comments, CWE, OWASP) and maps them
to `qg:*` and `sec:appsec-review` severities. Uses `kb` and `sec` when installed.
