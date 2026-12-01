# Review standards and conventions

Which published standards the wyner review skills follow, and how their labels line up, so a
finding means the same thing in `cr:peer-review`, `cr:pr-review-message`, `sec:appsec-review`
and `qg:*`. Read this when a label is in doubt or when explaining a label to an author.

## Contents
- Standards used
- One severity scale, four vocabularies
- Comment format
- Size and pace

## Standards used

| Area | Standard | Used for |
|---|---|---|
| What a reviewer is for | Google Engineering Practices, *Code Review Developer Guide* | Approve when the change improves code health; review in order design → functionality → complexity → tests → naming → comments → style |
| Review process | IEEE 1028-2008 (software reviews and audits), ISO/IEC 20246:2017 (work product reviews) | Roles (author ≠ reviewer), entry and exit criteria, recorded outcome |
| Comment wording | Conventional Comments (conventionalcomments.org) | `label (decoration): subject` with blocking / non-blocking |
| Quality model | ISO/IEC 25010:2023 | Group names and attribute names in `qg:feature` and `qg:bug` |
| Weakness IDs | MITRE CWE, CWE Top 25 | Evidence for bugs and security findings |
| Security | OWASP Top 10:2025, OWASP API Security Top 10:2023, ASVS 5.0, OWASP Code Review Guide 2.0 | Security labels and test cases |
| Language style | Google style guides (`kb:code`) | Style findings only when no project linter decides it |
| Commits and PRs | Conventional Commits 1.0, SemVer 2.0, Keep a Changelog 1.1 | PR title, breaking changes, CHANGELOG |

## One severity scale, four vocabularies

| Level | `cr:peer-review` | `cr:pr-review-message` | `qg:feature`, `qg:bug` | `sec:appsec-review` | Conventional Comments | Blocks merge |
|---|---|---|---|---|---|---|
| 1 | blocker | bug | Blocker | Critical, High | `issue (blocking)` | Yes |
| 2 | should | suggestion | Major | Medium | `suggestion (blocking)` or `issue (non-blocking)` | Usually; author may argue with reasons |
| 3 | nit | nit | Minor | Low, Info | `nitpick (non-blocking)` | No |
| — | question | (say "not verified" in the line) | ❓ Unclear | Observation | `question` | Until answered |

Rules that hold in every vocabulary:
- Level 1 needs a concrete failing scenario: the input or state that breaks it. Without one it is level 2 or a question.
- A rule this workflow treats as non-negotiable (secrets in code, swallowed errors, weakened tests, missing authorization) is level 1 however small the diff.
- Formatting that a tool decides is never a finding; run the tool instead.
- One finding per point, filed under one label, never repeated across sections.

## Comment format

```
<label> (<blocking|non-blocking>): <what is wrong and why it matters>
<path>:<line> — <concrete fix or the question to answer>
```

Comment on the code, not the person. Prefer "this query returns other tenants' rows" over "you forgot the tenant filter".

## Size and pace

- Changes over about 400 changed lines get design-level feedback and a split proposal first (`scripts/check_pr_size.sh`). Defect detection drops sharply beyond 200–400 lines per review and 60–90 minutes per session (SmartBear / Cisco study, 2006; Bacchelli and Bird, ICSE 2013).
- The author never approves their own change. A self-review is labelled as one.

## Sources

Google, *Engineering Practices: Code Review* (google.github.io/eng-practices); IEEE Std 1028-2008;
ISO/IEC 20246:2017; Conventional Comments; ISO/IEC 25010:2023; MITRE CWE; OWASP Top 10:2025,
API Security Top 10:2023, ASVS 5.0, Code Review Guide 2.0; Cohen, *Best Kept Secrets of Peer Code
Review* (SmartBear, 2006); Bacchelli and Bird, "Expectations, Outcomes, and Challenges of Modern
Code Review", ICSE 2013.
