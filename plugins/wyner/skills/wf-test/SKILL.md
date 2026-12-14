---
name: wf-test
description: Writes or improves tests for code that already exists - finds the gaps against the acceptance criteria, error paths and risky branches, adds behavior-focused tests (unit, integration, end-to-end as the project uses them), writes characterization tests before a risky change, and fixes flaky or brittle tests. Use when the user asks to add tests, raise coverage, test a module, check what is untested, fix a flaky test, or says "viết test", "thêm test", "test cho phần này". Not for building new behavior test-first (use wyner:wf-implement-feature) or finding a bug's cause (use wyner:wf-debug).
compatibility: Claude Code with the wyner wf plugin. Uses the kb plugin when installed. Needs git and python3; uses the project's own test runner.
metadata:
  author: wyner
  version: 1.1.0
---

# Test

A test earns its place when it fails for a real defect and survives a refactor. Coverage is a
hint where to look, not the goal.

**Paths:** `scripts/…` is relative to the plugin root, `${CLAUDE_SKILL_DIR}/../..`. A name like
`wyner:kb-code` is a skill in another wyner plugin: load it with the Skill tool; if it is not
installed, use the project's conventions and say so.

## Standards to load

- `testing.md` in `wyner:kb-code` — always: levels, naming, doubles, flaky tests, coverage.
- The language file in `wyner:kb-code` (`languages/<lang>.md`) for the test framework and commands.
- `acceptance-criteria.md` in `wyner:wf-plan` when the tests should cover acceptance criteria.

## Depth

| | Light (default) | Deep (asked for, or a critical module) |
|---|---|---|
| Scope | The code the user named | Plus its callers and the module's error paths |
| Gap list | Top gaps by risk, about 5 | Every AC, branch and error path, with a test or a reason |
| Extras | — | Mutation testing or property-based tests where the project has the tools |

## Steps

1. **Learn the setup.** Run `python3 "${CLAUDE_SKILL_DIR}/../../scripts/detect_stack.py"`. Read
   two existing tests next to the code to copy their layout, naming and fixtures.
2. **List the behaviors** of the code under test: each AC, each branch that changes the result,
   each error path (`If …` cases), boundaries (empty, one, max, invalid, duplicate, concurrent).
3. **Find the gaps.** Compare the list with the existing tests (and coverage, if the project
   reports it). Rank by risk: money, auth, data loss, public contract, then everything else.
4. **Write the tests,** one behavior per test, named for the behavior
   (`rejects_expired_coupon`, not `test_coupon_2`). Assert on outcomes, not on internal calls.
   Use the lowest level that proves the behavior; fake only what crosses a boundary (network,
   clock, randomness, filesystem). Set up data through the production write function, never by
   inserting it directly (`testing.md` in `wyner:kb-code`).
5. **Prove each test can fail.** Break the code under test briefly (or invert the assertion) and
   see it fail, then restore. A test that cannot fail is removed.
6. **Run** the new tests, then the suite, lint and type check, with the project's commands.
7. **Report** in the format below.

## Flaky or brittle tests

Find the source before touching the test: time and time zones, ordering, shared state between
tests, real network, randomness without a seed, sleeps instead of waits. Fix the source. Never
add retries, raise timeouts blindly, or `skip` the test to make it pass.

## Rules of the road

- Don't change production code to make it testable without saying so; a seam (inject the
  clock, pass the client in) is fine and is named in the report.
- Existing tests that insert data by another path than production's: list them under "Risks"
  in the report; they can pass while the real write path is broken.
- The harness cannot create a real state: extend the harness. Never change product behavior so
  the harness can reach it.
- A test that reveals a bug: stop, report it with the failing test, and hand it to `wyner:wf-debug`.
  Don't change the expected value to match wrong output.
- Characterization tests (record what the code does today) are labelled as such, so nobody reads
  them as the specification.
- Commit only when asked (`wyner:wf-ship`).

## Output format

```
Tested: <module or files>
Gaps found: <n> — covered now: <list of behaviors>; left: <list with reason>
Tests added: <n> — <names of the key ones>
Can fail: <how each was checked>
Checks: <command: result> for tests, lint, types
Bugs found: <none, or test name + one line>
Risks: <tests whose setup bypasses the production write path, or none>
```

## Quality gate

Every new test checks one behavior, has a behavior name, and was seen failing once. The suite,
lint and type check pass. No skipped or weakened tests. Gaps left are listed with a reason.

## Examples

**Light.** "Viết test cho `calculateDiscount`." Behaviors: percentage, fixed, expired, stacked,
zero total. Existing tests cover two. Add four, each seen failing by flipping the comparison. Report.

**Deep.** "Test the refund module thoroughly." List every AC and `If` case from the ticket, every
branch in `refund.py`; add integration tests against the test database; property test for
rounding; report one bug found (partial refunds round the wrong way) and hand it to `wyner:wf-debug`.

## Troubleshooting

- **No test framework.** Add the language's standard one (see the `wyner:kb-code` language file) with
  the smallest config, and say so.
- **Code can't be tested without the real service.** Add a seam at the boundary, or write an
  integration test against a local container; say which.
- **Suite is slow.** Run the focused tests while working and the full suite once at the end.
