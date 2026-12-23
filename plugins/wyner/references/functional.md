# F — Functional

Does the change do what was asked, completely and correctly, without breaking other callers.
ISO/IEC 25010:2023 **Functional suitability**: FS-Completeness, FS-Correctness, FS-Appropriateness.

Severity is fixed. Grade a check only when its *Applies when* matches the diff.

## Feature checks

| ID | Check | Applies when | How to verify | Ref | Sev |
|---|---|---|---|---|---|
| F0 | Change matches the stated requirement; nothing unrelated mixed in | Always | Compare CONTEXT / commit messages with the diff; flag behavior changes hidden in refactors | ISO FS-Appropriateness | Major |
| F1 | Every acceptance criterion is implemented | AC stated | Map each AC to the code that delivers it | ISO FS-Completeness | Blocker |
| F2 | Every AC has a test that fails without the change | AC stated | A test asserts the AC's observable behavior, not just that code runs | ISO FS-Completeness; ISO/IEC/IEEE 29119-4 | Major |
| F3 | No AC is contradicted or only partly met | AC stated | Read the branch for each AC, including error and empty cases | ISO FS-Correctness | Blocker |
| F4 | Main path computes the correct result | Logic changed | Trace one realistic input through the changed code | CWE-682; ISO FS-Correctness | Blocker |
| F5 | Unusual inputs handled: empty, null, zero, max, duplicate | Code processes input or collections | Look for explicit handling or a guard for each case | CWE-754 | Major |
| F6 | Error paths end in a defined result, not a crash or partial state | Code can fail (I/O, parse, validation) | Every `catch`/error branch returns, raises or rolls back deliberately | CWE-755 | Major |
| F7 | Boundaries correct: off-by-one, ranges, time zones, rounding, units | Loops, ranges, dates, money, conversions | Check inclusive/exclusive ends, UTC vs local, decimal type for money | CWE-193; CWE-681 | Major |
| F8 | Concurrent use is safe: no check-then-act, double submit, lost update | Shared state, counters, balances, status transitions | Look for locks, unique constraints, conditional updates or version checks | CWE-362; CWE-367 | Major |
| F9 | Public contract stays compatible, or the break is versioned | Changes an API, event, schema, CLI flag or exported function | Removed/renamed fields, changed types or semantics need a version or migration path | ISO CO-Interoperability; SemVer 2.0 | Blocker |
| F10 | Tests are meaningful and none were weakened | Test files changed | No deleted assertions, new skips, loosened expectations, or snapshot rewrites hiding a change | ISO MA-Testability | Blocker |
| F11 | Other callers of changed code still behave correctly | A function, method, component or query changed signature or behavior | Grep callers; check each still passes valid arguments and handles the new result | CWE-628; ISO FS-Correctness | Major |
| F12 | User-visible states defined: loading, empty, error, success | UI or user-facing message changed | Each state has explicit rendering and copy | ISO IC-Operability (Interaction capability) | Minor |
| F13 | Result stays correct when another party changes state during a wait | Keys, money or permissions, and the code waits for a user or an external call between reading state and acting on it | List what is read before the wait (nonce, balance, role, key status). For each, ask what another holder of the key, session or account can do during the wait. The final step must re-check it or be rejected by the other side | CWE-367; CWE-362 | Blocker |
| F14 | Test doubles enforce the real system's constraints | A test replaces an external system the change depends on with a fake, mock or stub | Name the constraints the code relies on (nonce, order, quota, uniqueness, expiry). The double must reject a call that breaks them. Real behavior unknown → ❓ | ISO/IEC/IEEE 29119-4; ISO MA-Testability | Major |
| F15 | Resumed work is the work the user just asked for | Unfinished work is stored and later resumed, retried or replayed | The stored record names its action and target, and the resume path compares both with the current request before running | CWE-841; ISO FS-Correctness | Major |

## Bug fix

Graded only in `/wyner:qg-bug`, at every level and every severity.

| ID | Check | Applies when | How to verify | Ref | Sev |
|---|---|---|---|---|---|
| B1 | Bug description and root cause are stated | Always (bug mode) | `--issue`, commit messages or CONTEXT name the symptom and the cause | IEEE 1044-2009 (anomaly classification) | Major |
| B2 | Fix addresses the root cause, not only the symptom | Always (bug mode) | The changed line is where the cause lives; no catch-and-ignore, no special-casing the reported input | IEEE 1044-2009; ISO FS-Correctness | Blocker |
| B3 | Same defect pattern checked elsewhere | The cause is a pattern (missing check, wrong API use) | Grep for the same pattern; note other sites or say none found | CWE (same CWE as the bug) | Minor |
| B4 | A regression test reproduces the bug: fails before, passes after | Always (bug mode) | A test uses the reported input/state and asserts the correct result | ISO/IEC/IEEE 29119-4; ISO FS-Correctness | Blocker |

## Notes

- An acceptance criterion states an observable result specific to this issue; error cases read `If <condition>, <result>`. A generic item (tests pass, reviewed, documented) is Definition of Done, not an AC: never grade it under F1–F3.

- F1–F3 are N/A when no acceptance criteria exist (bug mode without AC, or a refactor).
- A missing test is graded once: under F2 (feature) or B4 (bug), not also under F10.
- F8 covers this code racing with itself (double submit, two workers). F13 covers someone else acting while this code waits.
- A test that passes only because its double is too lenient goes under F14, not F2 or F10.
- Sources: ISO/IEC 25010:2023; ISO/IEC/IEEE 29119-4:2021 (test techniques); IEEE 1044-2009; MITRE CWE 4.x; SemVer 2.0.0.
