---
name: wf-debug
description: Finds the root cause of a bug and fixes it with a regression test - reproduce, isolate, form and test hypotheses one at a time, write a test that fails for the reported reason, apply the smallest fix, and check the same pattern elsewhere. Use when something is broken, wrong, flaky, slow or crashing and the cause is unknown, when the user pastes an error, stack trace, failing test or bug report, or says "debug", "tìm nguyên nhân", "sửa bug", "lỗi này là sao". Not for a new feature (use wyner:wf-implement-feature) or a change with no behavior change (use wyner:wf-refactor).
compatibility: Claude Code with the wyner wf plugin. Uses the kb, cr and qg plugins when installed. Needs git and python3; uses the project's own test and run commands.
metadata:
  author: wyner
  version: 1.0.0
---

# Debug

Fix the cause, not the symptom. A fix without a reproduction is a guess; a fix without a
regression test comes back.

**Paths:** `scripts/…` is relative to the plugin root, `${CLAUDE_SKILL_DIR}/../..`. A name like
`wyner:kb-code` is a skill in another wyner plugin: load it with the Skill tool; if it is not
installed, use the project's conventions and say so.

## Standards to load

- `testing.md` in `wyner:kb-code` before writing the regression test.
- `error-handling.md` in `wyner:kb-code` when the bug is a swallowed or mishandled error.
- `logging-observability.md` in `wyner:kb-ops` when the evidence is in logs, metrics or traces.
- `performance.md` in `wyner:kb-design` when the bug is slowness: measure before changing anything.

## Depth

| | Light (default) | Deep (asked for, production incident, security or data bug) |
|---|---|---|
| Report | Root cause in one line, fix, test | Plus timeline of evidence, why it wasn't caught, prevention |
| Pattern check | Grep the obvious spots | Grep the codebase and the same library usage everywhere |
| Review | Self-check | `wyner:cr-peer-review`, then `/wyner:qg-bug` (suggest it; the user runs it) |

## Steps

1. **Restate the bug** in one line: expected result, actual result, where. Missing → ask for the
   error, steps or input.
2. **Reproduce.** Get a failing command, request or test. Run
   `python3 "${CLAUDE_SKILL_DIR}/../../scripts/detect_stack.py"` for the project's commands. Can't
   reproduce → say so, collect evidence (logs, versions, data shape) and stop guessing.
3. **Isolate.** Shrink the case: smallest input, fewest steps. Use `git log -p` on the files
   involved and `git bisect` when it used to work.
4. **Hypothesize and test, one at a time.** Write the hypothesis, the check that would disprove
   it, and the result. Change one thing per experiment. Read the code path end to end before
   blaming a library.
5. **Name the root cause:** the line or decision that is wrong, and why it produces the symptom.
   "Added a null check" is not a root cause; "the importer writes `null` prices for free items" is.
6. **Red.** Write a regression test that fails for the reported reason (the assertion, not a setup
   error). Keep the output as evidence.
7. **Fix** with the smallest change at the cause. No drive-by cleanups.
8. **Green and verify.** The new test passes; the full suite, lint and type check pass; the
   original reproduction is gone.
9. **Pattern check.** Grep for the same mistake elsewhere. Fix it in scope, or list it.
10. **Report** in the format below.

## Rules of the road

- Never weaken or skip a test to get green. Never catch-and-ignore to hide the error.
- Remove temporary logging and debug code before reporting.
- A flaky test is a bug: find the source (time, order, shared state, network), don't add retries.
- Stay local: no experiments on production data or shared environments without the user's go-ahead.
- Commit or open a PR only when asked (`wyner:wf-ship`).

## Output format

```
Bug: <expected vs actual, one line>
Root cause: <file:line — what is wrong and why it causes the symptom>
Reproduced: <command or test — failing line>
Fix: <what changed, one or two lines>
Regression test: <name> — red before, green after
Checks: <command: result> for tests, lint, types
Same pattern: <other places fixed or listed, or "none found">
Next: /wyner:qg-bug (merge verdict), or what is still unknown
```

## Quality gate

The bug was reproduced. The root cause names a line and a mechanism. A regression test failed
before the fix and passes after. The full suite, lint and type check pass. No debug code left.

## Examples

**Light.** User pastes `TypeError: Cannot read properties of undefined (reading 'price')`.
Reproduce with the cart test and an item without a price. Root cause: `importer.ts:88` writes
`undefined` for free items. Test, fix the importer, grep two other readers of `price`. Report.

**Deep.** "Payments are charged twice sometimes, kỹ." Reproduce with concurrent retries in a test.
Root cause: retry sends a new idempotency key (`pay/client.py:41`). Test, fix, grep all clients,
explain why monitoring missed it, propose an alert. Recommend `/wyner:qg-bug strict`.

## Troubleshooting

- **Can't reproduce.** Report what was tried and the evidence still needed (logs, version, input).
- **Several causes.** Fix and test each separately; report them as separate findings.
- **The cause is in a dependency.** Pin or work around it at the boundary, link the upstream
  issue, and add a test at your boundary.
