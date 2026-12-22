# Severity levels

Every finding carries one severity. It tells the author what blocks the merge, so choosing it
well matters more than anything else in the report. The same scale is used by every wyner
review: `wyner:cr-peer-review`, `wyner:cr-pr-review-message`, `wyner:sec-appsec-review` and `wyner:qg-*`.

## Contents
- Severities
- Labels on a pull request
- Verdict
- How to decide
- Examples per severity

## Severities

| Severity | Meaning | Blocks the merge? |
|---|---|---|
| **Blocker** | Merging this would cause a defect, a security or data risk, or a broken contract | Yes |
| **Major** | A real problem in design, robustness or readability; the code works without the fix | Usually; the author may push back with reasons |
| **Minor** | Polish the author would actually change; rare, and `0` is a normal count | No |
| **Question** | You can't tell whether something is a problem | Until answered |

`Praise` is allowed as a note, never as a severity, and only when it is specific.

## Labels on a pull request

Comments posted on a PR use labels that tell the author what to do. There is no `Question`
label on a PR, and `FYI` exists only here.

| Label on the PR | Severity | What the author does |
|---|---|---|
| **Blocker** | Blocker | Fix it before the merge |
| **Should** | Major | Fix it in this PR, or reply with the reason not to |
| **Nit** | Minor | Optional; may ignore it without replying |
| **FYI** | none | Nothing in this PR: a real problem outside its scope, worth a follow-up issue |

A Question becomes a **Should** that says what breaks if the assumption is wrong and what to
confirm; if nothing would break, drop it.

`FYI` never changes the verdict. A problem this PR causes or makes worse is never an `FYI`.

## Verdict

On a GitHub PR, `wyner:cr-pr-review-message` uses the review state itself as the verdict. Every other
review uses the first column.

| Verdict | When | Verdict on a pull request |
|---|---|---|
| **BLOCK** | Any Blocker | **Request changes** |
| **PASS WITH NOTES** | No Blocker, but a Major, or a Question that could turn out to be a Blocker | **Comment** |
| **PASS** | Only Minor findings, or none | **Approve** |

## How to decide

Ask in this order and stop at the first yes:

1. **Can I describe a concrete input or state that makes it fail, lose data, expose data or violate a requirement?** Then it is a **Blocker**. If you can't describe one, it isn't a Blocker; it is a Major or a Question.
2. **Would a future maintainer be meaningfully slowed down or misled, or is a cheap failure mode left open?** Then it is a **Major**.
3. **Is it polish the author would change, that no formatter enforces?** Then it is a **Minor**. Many in one place are noise: pick the pattern, mention it once.
4. **Am I unsure what the code is meant to do?** Then it is a **Question**.

Escalation: something normally Major becomes a **Blocker** if it breaks a rule this workflow
treats as non-negotiable (swallowed errors, secrets in code, tests weakened to pass, missing
tests for new behavior, missing authorization, AI attribution in commits).

## Examples per severity

**Blocker**
- `GET /invoices/{id}` returns any invoice to any signed-in user. (Authorization missing; user B reads user A's data.)
- A migration drops a column the running version still reads. (Deploy breaks during rollout.)
- A new test is added with `skip` so CI passes. (A weakened check.)
- The retry loop catches `Exception` and returns `None`, so a failed payment looks successful.

**Major**
- A 90-line function mixes validation, database access and formatting; split along those lines.
- The new helper duplicates `formatMoney` in `utils/currency.ts`; reuse it so the rules stay in one place.
- Error messages say "failed" with no context; include the order id so the logs are searchable.
- The test asserts on a mock call count, so it breaks on any refactor; assert on the outcome.

**Minor**
- Rename `data` to `pendingOrders`.
- This comment restates the code; drop it or explain why.
- Prefer early return to the nested `if` (the code is correct either way).

**Question**
- Is the 30-second timeout intentional? The upstream SLA is 10 seconds.
- Does this path run for imported orders too, or only manual ones?

**Praise (note, not a severity)**
- Good call isolating the clock behind an interface; the test for expiry is now deterministic.
