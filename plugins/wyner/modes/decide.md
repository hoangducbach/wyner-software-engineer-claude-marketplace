# Quality Gate — Decide (`/wyner:qg-decide`)

Single job: from 2–4 options, return ONE decision on a fixed scale.
Do NOT write code. Do NOT invent new options (unless every option is knocked out). Do NOT explain theory.

Method refs:
- `ATAM` Kazman, Klein, Clements — *ATAM: Method for Architecture Evaluation*, CMU/SEI-2000-TR-004 (lite: business drivers → utility tree → scenarios → analysis; outputs sensitivity points, tradeoff points, risks)
- `Pugh` Pugh, *Total Design* (1991) — concept selection against a datum with +/=/−
- `ADR` Nygard, "Documenting Architecture Decisions" (2011)
- Attributes follow ISO/IEC 25010:2023 and the Quality Gate references.

Arguments: `ARGS` from the router. `<QG_DIR>` is the absolute path the router passed as `QG_DIR=`.

---

## Step 0 — Load (max 3 files)

1. Read `<QG_DIR>/config.yml`, then `.claude/qg.yml` in the repository if it exists (its keys replace the defaults): `decide_constraints`, `adr_dir`, `lang`.
2. Read `<QG_DIR>/decide/weights.md`.

Read repo code only when an option depends on something existing (e.g. "reuse the existing Redis") and that must be confirmed. Max 3 Grep/Read calls.

## Step 1 — Collect options

- From args; otherwise from CONTEXT, where the router copied the options from the conversation.
- Label A, B, C, D in order of appearance. Summarize each in ≤ 12 words.
- < 2 options → reply "Need at least 2 options to compare." and STOP.
- > 4 options → keep the first 4 and state which were dropped.

## Step 2 — Context and weights (ATAM: business drivers + utility tree)

1. One-line feature summary: what it does, primary goal.
2. Pick a profile from `weights.md` (or `--profile`). Several match → take the highest weight per row.
3. Apply `--w` overrides.
4. Never ask the user. `--ask` is answered by the router, which passes the answer as `--profile <name>`.

## Step 3 — Risk scenarios (ATAM: quality attribute scenarios)

Write 2–3 scenarios for the hardest **H**-weighted attributes. One line each:
`<Source> <stimulus> → system must <response> (<measure>)`
Example: `Stolen token → must be revocable (≤ 5 min)`

## Step 4 — Knock-out

An option is eliminated if it violates ANY of:

| Code | Rule | Ref |
|---|---|---|
| K1 | Design forces a violation of a Blocker check in Security (e.g. no server-side authorization possible, secret must live on client, trusts client-supplied values) | Quality Gate `references/security.md` Blocker checks |
| K2 | Cannot satisfy a Step 3 scenario even with good code | ATAM (risk) |
| K3 | Irreversible data loss/corruption risk without mitigation | ISO/IEC 25010 RE-Recoverability |
| K4 | Violates `decide_constraints` in config | Project constraint |

Knock out only when a concrete mechanism is identified. Suspected but unsure → keep the option, list under "Residual risk".
All options knocked out → reply "No option qualifies", list the required conditions, suggest at most one fix for the closest option, then STOP.

## Step 5 — Compare (weighted Pugh)

1. **Datum (baseline)**: `--base` if given; else the option the developer said they lean toward; else the lowest-effort option.
2. For each other option and each attribute with weight > 0, compare to the datum:
   - **+** clearly better · **=** same or negligible difference · **−** clearly worse · **?** insufficient information
   - Every + or − needs a mechanism reason ≤ 12 words (e.g. "+ instant token revocation via DB"). No reason → mark =.
3. Score = Σ (sign × weight), with + = +1, − = −1, = and ? = 0. Datum = 0.

## Step 6 — Decision (fixed rules)

1. Pick the highest score (datum counts as 0).
2. Gap between rank 1 and rank 2:
   - ≥ 5 → confidence **High**
   - 3–4 → **Medium**
   - ≤ 2 → **Low**; tie-break: better RV wins; still tied → better EF; still tied → keep datum.
3. Any ? on an H-weighted attribute → lower confidence one level.
4. Confidence Low → add one line "Confirm: <which fact would change the result>".

## Step 7 — Output (exact format, terse)

```
## Decision: <problem, ≤ 10 words>

| | |
|---|---|
| **Pick** | <X> — <option name> |
| **Confidence** | <High, Medium or Low> (gap <n> to <next option>) |
| **Profile** | <profile> |
| **Datum** | <X> |

### Ranking
| Rank | Option | Score |
|---|---|---|
| 1 ✅ | A — <summary> | 0 (datum) |
| 2 | C — <summary> | −2 |
| ✗ | D — <summary> | Knocked out — K1: <reason ≤ 12 words> |

### Scenarios
1. <Source> <stimulus> → <response> (<measure>)
2. ...

### Comparison vs <datum>
| Attribute (weight) | B | C |
|---|---|---|
| Access control (H=3) | + instant token revocation | = |
| Effort (L=1) | − extra refresh-token table | − new endpoint |
| **Score** | **+2** | **−1** |

### Takeaways
- **Tradeoff accepted:** <gain vs cost>
- **Watch when coding:** <sensitive parameter or decision>
- **Choose another option if:** <condition>
- **Confirm:** <fact that would change the result>   (only when confidence is Low)
- **Residual risk:** <suspected risk not knocked out>   (only when there is one)
```

Output rules:
- Ranking lists every option, best first, knocked-out options last with ✗.
- Only one option survives knock-out → Confidence is "High (only option left)", and Comparison is replaced by one line: "Only <X> remains after knock-out."
- Comparison shows only attributes where at least one option is not "=". Write the attribute's full name, not its code. Always end with the bold Score row.
- Several remaining options → one column per option.
- Each cell ≤ 12 words. No prose paragraphs.
- Language per `lang` in config.

## Step 8 — ADR (only with `--adr`)

- Read `<QG_DIR>/decide/adr-template.md` and fill it from the result above.
- ADR number = highest number in `adr_dir` + 1 (Glob `<adr_dir>/*.md`; none → 0001).
- Write `<adr_dir>/<number>-<slug>.md` (requires developer permission to write). Print the file path.
- No `--adr` → write nothing, mention nothing.
