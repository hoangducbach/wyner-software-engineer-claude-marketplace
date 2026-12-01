---
name: wf-refactor
description: Restructures code without changing what it does - pins current behavior with tests first, then renames, extracts, moves, splits or simplifies in small steps that each keep the tests green, with no behavior change mixed in. Use when the user asks to refactor, clean up, simplify, split a large file or function, remove duplication, rename across the codebase, or says "refactor", "dọn code", "tách hàm", "làm gọn". Not for adding behavior (use wyner:wf-implement-feature) or fixing a bug (use wyner:wf-debug).
compatibility: Claude Code with the wyner wf plugin. Uses the kb and cr plugins when installed. Needs git and python3; uses the project's own test, lint and type-check commands.
metadata:
  author: wyner
  version: 1.0.0
---

# Refactor

Same behavior, better structure. The tests are the contract: they pass before, after and
between every step, without being edited.

**Paths:** `scripts/…` is relative to the plugin root, `${CLAUDE_SKILL_DIR}/../..`. A name like
`wyner:kb-code` is a skill in another wyner plugin: load it with the Skill tool; if it is not
installed, use the project's conventions and say so.

## Standards to load

- `principles.md` and `code-structure.md` in `wyner:kb-code` — what "better" means here.
- `testing.md` in `wyner:kb-code` — characterization tests.
- `design-patterns.md` in `wyner:kb-design` only when a pattern is the target (strategy, adapter, …).

## Depth

| | Light (default) | Deep (asked for, or a wide change) |
|---|---|---|
| Steps | A few in one change | A sequence, one commit per step |
| Safety net | Existing tests, plus characterization tests where thin | Coverage of every touched path first |
| Review | Self-check that the diff is structure only | `wyner:cr-peer-review`, told the change is behavior-preserving |

## Steps

1. **State the goal** in one line: what gets easier (testing, reading, changing X), and the
   target shape. No goal → ask; refactoring for its own sake is churn.
2. **Pin behavior.** Run the tests for the code you will touch
   (`python3 "${CLAUDE_SKILL_DIR}/../../scripts/detect_stack.py"` for the commands). Thin or missing
   → write characterization tests that record today's outputs first, including error paths.
3. **Plan the steps:** a list of small, named moves (rename, extract function, move module,
   inline, replace conditional with polymorphism, …), each safe on its own.
4. **One step at a time.** Apply it, run the tests, lint and type check. Green → next step.
   Red → undo the step, don't patch forward.
5. **Check the diff is structure only.** Same inputs, same outputs, same errors, same side
   effects, same public interface (unless changing it is the stated goal, with every caller updated).
6. **Report** in the format below.

## Rules of the road

- Never change a test's assertions during a refactor. Moving or renaming a test is fine.
- Found a bug? Don't fix it here. Note it, finish the refactor, then `wyner:wf-debug` in a separate change.
- Prefer the IDE-safe mechanical move (rename symbol, extract) over hand edits.
- Abstract on the third repetition, not the first. Don't add layers the goal doesn't need.
- Keep each change reviewable (about 400 changed lines). Bigger → split into a sequence.
- Commit or open a PR only when asked (`wyner:wf-ship`); one commit per step reads best.

## Output format

```
Goal: <what is easier now>
Steps: <numbered list of moves>
Behavior pinned by: <existing tests | n characterization tests added>
Tests changed: none (or: moved/renamed only)
Checks: <command: result> after the last step
Bugs noticed (not fixed): <list or none>
```

## Quality gate

Tests passed before the first step and after every step, with no assertion edited. Lint and type
check pass. The diff changes structure only. Bugs noticed are listed, not fixed.

## Examples

**Light.** "Tách hàm `processOrder` 120 dòng." Tests cover it. Steps: extract `validate`,
`priceLines`, `persist`; rename `tmp` to `subtotal`. Tests green after each. Report.

**Deep.** "Refactor the payment module to use an adapter per provider." Characterization tests
for both providers first; eight steps, one commit each; `wyner:cr-peer-review` told it is
behavior-preserving; one rounding bug noticed and listed for `wyner:wf-debug`.

## Troubleshooting

- **No tests and the code is hard to test.** Start with the safest mechanical moves (rename,
  extract) to create a seam, then write characterization tests, then continue.
- **A step breaks tests in a way you can't explain.** Undo it and take a smaller step.
- **The refactor keeps growing.** Stop at a green step, ship it, and plan the rest.
