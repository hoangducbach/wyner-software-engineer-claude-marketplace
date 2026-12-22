# cr — Code Review

Senior code review that reports, never edits the code.

- **`cr:peer-review`** — review a diff, branch, PR or paths. Findings rated Blocker, Major,
  Minor or Question, each with `file:line`, why it matters and a fix; verdict BLOCK, PASS WITH
  NOTES or PASS. Light by default (about seven findings), deep on request.
- **`cr:pr-review-message`** — review a GitHub PR against the ticket's acceptance criteria,
  conventions and regressions, then write one GitHub review: an inline comment on the exact file and
  line per finding, labelled Blocker, Should, Nit or FYI, and an Approve, Comment
  or Request changes verdict. Posts only when asked.
  `scripts/build_review.py` checks every line against the diff first.
- **`cr:code-reviewer` agent** — an independent, read-only reviewer for the review gate.

`skills/peer-review/references/review-standards.md` lists the standards behind the labels
(Google eng-practices, IEEE 1028, ISO/IEC 20246, Conventional Comments, CWE, OWASP) and defines the one
severity scale shared with `qg:*` and `sec:appsec-review`. Uses `kb` and `sec` when installed.

## Install

```
/plugin install cr --marketplace hoangducbach/wyner-software-engineer-claude-marketplace
```

Or, after `claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace`:
`claude plugin install cr@wyner`.
