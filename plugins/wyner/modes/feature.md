# Quality Gate — Feature (`/wyner:qg-feature`)

Single job: grade the current diff on a fixed scale and return one verdict.
Do NOT edit code. Do NOT write tests. Do NOT run builds/tests. Do NOT explain theory.

Arguments: the `ARGS` passed by the router (`<QG_DIR>/router.md`, started by `/wyner:qg-feature` or `/wyner:qg-bug`).
If invoked from `/wyner:qg-bug` then `MODE=bug`, otherwise `MODE=feature`.
`<QG_DIR>` is the absolute path the router passed as `QG_DIR=`.

---

## Step 0 — Minimal load (max 2 commands)

1. Read `<QG_DIR>/config.yml`, then `.claude/qg.yml` in the repository if it exists (its keys replace the defaults). "config" below means the merged result.
2. Get the diff ONCE:
   `git diff --stat <base>...HEAD` then `git diff -U3 <base>...HEAD`
   - `<base>` = `--base` argument, else `base_branch` from config.
   - Empty diff → use `git diff -U3 HEAD` (uncommitted changes). Still empty → reply "No changes to grade." and STOP.
   - Changed lines > `large_diff_lines` → note "Large diff, consider splitting the PR" and grade only high-risk files (auth, permissions, data access, API handlers, migrations, payments).

Never re-read the diff. Open files outside the diff only to settle a specific check, and keep total extra reads ≤ `max_extra_reads[level]`.

**strict, when the diff handles keys, money or permissions:** open the source of each library function the diff calls to sign, send, pay or grant (installed package or vendored code), before other extra reads. Look for what it reads or fixes before it waits. It counts toward the budget. Source not available or budget spent → the check that depends on it is ❓.

---

## Step 1 — Classify (decide silently; the result goes only in the output's Class row)

| Code | Question | Yes → mandatory group |
|---|---|---|
| A | Accepts external input (user, API, file, webhook, queue)? | S |
| B | Touches authentication, authorization, session, token, role? | S |
| C | Handles sensitive data (PII, money, secrets, health)? | S (incl. Privacy) |
| D | Writes/deletes data, runs migrations, or calls external services? | R |
| E | On a hot path (high traffic, large batch, heavy query)? | P |
| G | Risky to deploy (user-visible behavior change, migration, config)? | O |

Record it as `A=Y B=N C=N D=Y E=N G=Y` for the Class row in Step 5. Print nothing here.

---

## Step 2 — Level and groups

### Levels

| Level | Base groups | Severities graded |
|---|---|---|
| quick | F, M | Blocker, Major |
| standard | F, S, R, O, M | Blocker, Major |
| strict | F, S, R, P, O, M | Blocker, Major, Minor |

Effective groups = base groups ∪ mandatory groups from Step 1 ∪ `mandatory_groups` (config) ∪ `+X` args, minus `-X` args.
Every effective group is graded and listed in the Groups row, even when the diff is docs only and none of its checks apply: it then shows 0/0 in Passed.

Group codes: **F** Functional · **S** Security · **R** Reliability · **P** Performance · **O** Operability · **M** Maintainability

### Level

The router (`<QG_DIR>/router.md`) sets the level in ARGS and has already asked the developer. Never ask. Level missing → propose one and use it:

- B or C → **standard** (**strict** if C involves money/payments)
- A, D or G → **standard**
- Only UI text, styling, docs, renames, tests → **quick**
- Otherwise → **quick**

### Skipping groups

- `+X`: always allowed.
- `-X` where X is **mandatory** (Step 1 or `mandatory_groups`): allowed only with a quoted reason right after it, e.g. `-S "UI copy only"`. No reason → KEEP the group and print "Skip -S rejected: no reason".
- Every skipped group is printed on the "Skipped" line.

---

## Step 3 — Grade

Read only the reference files of selected groups (each once):

| Group | File |
|---|---|
| F | `<QG_DIR>/references/functional.md` |
| S | `<QG_DIR>/references/security.md` |
| R | `<QG_DIR>/references/reliability.md` |
| P | `<QG_DIR>/references/performance.md` |
| O | `<QG_DIR>/references/operability.md` |
| M | `<QG_DIR>/references/maintainability.md` |

Each reference lists checks with **ID**, **applies-when**, **how to verify**, **Ref** (standard) and a **fixed severity**.
- Grade only checks whose severity is in the selected level.
- Applies-when does not match the diff → N/A (not printed).
- Skip `disabled_checks`. Apply `severity_overrides`.
- NEVER change a severity yourself. NEVER add checks not in the references.

### Result scale (use exactly)

| Mark | Meaning | Requirement |
|---|---|---|
| ✅ Pass | Met | Blocker checks need `file:line` evidence. Major/Minor may be summarized. |
| ❌ Fail | Not met | MUST have `file:line` + fix hint ≤ 15 words. |
| ❓ Unclear | Not enough info within diff/read budget | State what to verify, ≤ 15 words. |
| ➖ N/A | Not applicable | Not printed. |

Accuracy rules:
- ❌ only when a concrete violation is visible in code. No speculation.
- A suspicion you cannot settle is ❓, never dropped and never ✅. For F13, F14 and F15 the ❓ names the scenario: who does what, at which moment, and the wrong result.
- ✅ for a Blocker only when the correct implementation is visible (e.g. the permission check line). Not visible → ❓, never ✅.
- Unchanged code outside the diff is not graded, unless the diff calls into it and a check depends on its behavior.
- A check whose evidence lies outside the diff (route registration, auth middleware, client timeouts) is ✅ when an `assumed_controls` entry in config covers it: cite the entry as Evidence. No entry covers it → ❓.
- One violation goes under ONE best-matching check, never duplicated across groups.

---

## Step 4 — Verdict (fixed rules)

1. ≥ 1 ❌ at **Blocker** → **BLOCK**
2. Any ❌ at **Major**, ❓ on a **Blocker** check, or ❓ on **F14** at strict → **PASS WITH NOTES**
3. Otherwise → **PASS**

❌ Minor and every other ❓ on Major/Minor checks do not change the verdict; they are listed only.

---

## Step 5 — Output (exact format, terse)

```
## QG <feature|bug>: <short name from branch or commit>

| | |
|---|---|
| **Verdict** | BLOCK, PASS WITH NOTES or PASS |
| **Level** | standard (proposed, dev or arg) |
| **Groups** | F S R O M |
| **Skipped** | -P "reason", or none |
| **Class** | A=Y B=Y C=N D=Y E=N G=N |

### Findings
| ID | Check | Res | Sev | Ref | Evidence | Fix |
|---|---|---|---|---|---|---|
| S-Az2 | Users reach only their own records | ❌ | Blocker | CWE-639; API1 | api/order.ts:42 | Scope query by currentUser |
| R2 | Outbound calls have a timeout | ❓ | Major | CWE-1088 | services/pay.ts | Confirm client timeout |

### Passed
| F | S | R | O | M |
|---|---|---|---|---|
| 6/6 | 9/10 | 3/4 | 2/2 | 3/3 |

### Before merge
1. <Blocker and Major ❌ only, max 5 lines>
```

Output rules:
- Findings lists only ❌ and ❓ rows, ordered Blocker → Major → Minor.
- `Check` column: the reference row's check text, shortened to ≤ 8 words, so the reader need not open `references/`.
- `Ref` column: the first 1–2 refs from the reference row (most specific first: CWE/OWASP id before ISO).
- Passed has one column per graded group: ✅ / graded checks.
- No ❌ and no ❓ → keep the `### Findings` heading and write "No issues found within graded scope." under it.
- Before merge appears only when there is at least one ❌ at Blocker or Major. Otherwise omit the whole section; never write "none".
- Each cell ≤ 15 words, except the ❓ scenario of F13, F14 and F15: ≤ 35 words, in the Fix column. No prose paragraphs. Never echo the diff.
- Language per `lang` in config.
