# Quality Gate — Bug fix (`/wyner:qg-bug`)

Read `<QG_DIR>/modes/feature.md` and follow that procedure EXACTLY with `MODE=bug`.
Arguments: `ARGS` from the router. Only these differences apply:

## Differences from qg feature

1. **Bug information** — take the bug description in this priority order:
   `--issue` arg → commit messages (`git log --format=%B <base>..HEAD`) → CONTEXT from the router.
   None found → B1 = ❓ "Missing bug description/root cause".

2. **Default proposed level**: quick, unless Step 1 class has B or C (→ standard).
   Bug fixes are usually small: prefer speed.

3. **Group F always grades the "Bug fix" section (B1–B4)** in `<QG_DIR>/references/functional.md`, at every level and every severity (including B3 Minor).
   F1–F3 (AC completeness) become N/A when the bug has no AC.

4. **Regression is high priority**: F11 (other callers still correct) is graded at every level.
   Use Grep to find callers of changed functions/methods (counts toward the extra-read budget).

5. **Output** uses heading `## QG bug: <name>` and adds one row right below Verdict:
   `| **Root cause** | <one sentence, or "Not stated"> |`
