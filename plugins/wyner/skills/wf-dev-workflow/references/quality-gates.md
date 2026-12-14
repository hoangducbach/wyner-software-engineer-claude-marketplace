# Quality gates

A gate is a question with an observable answer. Pass it with evidence, fail it honestly. The
gates below run in order; a task only needs the gates for the phases its depth includes.

## Contents
- Gate table
- Evidence rules
- When a gate fails

## Gate table

| Gate | Passes when | Evidence to show | Checked by |
|---|---|---|---|
| **Ready** | Goal, scope and acceptance criteria that pass the five rules (`wyner:wf-plan`) are written down | The criteria list; `checklists/definition-of-ready.md` items (light: the "Always" group) | you |
| **Design approved** | A design exists for the change, and the user (or owner) accepted it | Design doc or short written proposal, plus the user's go-ahead | you, then the user |
| **Tests written** | Acceptance criteria each map to a test, and new tests fail for the right reason before the code | Test names, and the failing run (red) output | you (`wyner:wf-implement-feature`) |
| **Implementation checks** | Project's format, lint, type check and tests pass | The exact commands and their summary lines (for example `pytest -q: 41 passed`) | you |
| **Code review** | Verdict is not BLOCK (no Blocker) from a reviewer who did not write the code | The review report with verdict | `wyner:code-reviewer` agent (`wyner:cr-peer-review`), then `/wyner:qg-feature` or `/wyner:qg-bug` |
| **Security review** | Verdict is not BLOCK (no Blocker); scanners ran (or are named as skipped) | The report, scanner summary, verdict | `wyner:security-auditor` agent (`wyner:sec-appsec-review`) |
| **CI green** | The pipeline passes on the final commit | Link or status of the run | you |
| **Docs updated** | README, API docs, CHANGELOG and runbooks match the behavior | The changed doc files | you |
| **Release** | `checklists/release-checklist.md` and the pre-release security checklist are complete | The checked lists | you |

## Evidence rules

- **Run it yourself.** Another agent's "tests pass" doesn't count until you've seen the output, or it's clearly quoted.
- **Quote the command and the result.** "Ran `npm test`: 58 passed, 0 failed" beats "tests pass".
- **State what was not run.** A scanner that isn't installed is "skipped", never "clean". A test suite that doesn't exist is "no tests", never "passes".
- **A zero is a claim too.** "0 failures", "0 unresolved threads" or an empty search result
  counts only after you looked at the raw data once and confirmed the filter reads real fields.
  A typo in a `jq` field name (`.resolved` for `.isResolved`) returns 0 forever.
- **Wait for the real end.** A loop that waits for a job matches the exact final line
  (`grep -E '^(PASS|FAIL)'`, `^Done$`) and the failure line too. A loose pattern such as
  `grep "worker test"` can match the echoed command and stop the wait early.
- **Independence.** Review gates count only when the reviewer is not the author (a separate agent, or the user).

## When a gate fails

1. Read the failure; don't skim it. Find the cause.
2. Fix the cause, then re-run the gate. Don't re-run hoping for a different result, except for a flaky test, which you report as flaky.
3. Do not weaken the gate: no deleting or loosening tests, adding skips or ignores, `--no-verify`, or disabling a scanner. These hide the problem and the hooks block them.
4. After three attempts, stop. Report: the gate, the command, the output, what you tried, your current hypothesis, and what you need from the user.
5. A finding you disagree with (review or scanner) gets a written reason and the user's call, not silent dismissal.
