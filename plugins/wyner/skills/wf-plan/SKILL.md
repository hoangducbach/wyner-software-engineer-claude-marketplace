---
name: wf-plan
description: Turns a request, issue or ticket into a plan before any code is written - a one-line goal, scope, a checklist of acceptance criteria that state observable results (error cases written as "If ..., ..."), each with a manual check, assumptions and open questions, and small vertical slices mapped to the criteria. Use when the user asks to plan, scope, break down or estimate work, write or improve acceptance criteria, review a ticket before starting, or says "lên kế hoạch", "viết AC", "tiêu chí nghiệm thu", "chia task", even if they only paste an issue. Not for writing the code (use wyner:wf-implement-feature) or choosing between design options (use /wyner:qg-decide).
compatibility: Claude Code with the wyner wf plugin. Uses the kb and sec plugins when installed. Read-only, it writes no code.
metadata:
  author: wyner
  version: 1.1.0
---

# Plan

Decide what "done" looks like before building it. A plan is worth writing only if the person
who asked can read the acceptance criteria and say "yes, that's what I want" — and later check
each one by hand.

**Paths:** `references/…` is relative to this skill's directory (`${CLAUDE_SKILL_DIR}`).
`checklists/…` is relative to the plugin root, `${CLAUDE_SKILL_DIR}/../..`. A name like
`wyner:kb-design` is a skill in another wyner plugin: load it with the Skill tool; if it is not
installed, use the project's conventions and say so.

## Standards to load

- `references/acceptance-criteria.md` — always, before writing a single AC. It holds the five rules.
- `references/plan-template.md` — the output shape, slice rules and a filled example.
- `checklists/definition-of-ready.md` — the exit gate; `checklists/definition-of-done.md` — where generic items go.
- `threat-modeling.md` and `privacy-data.md` in `wyner:sec-secure-coding` when the issue adds a service, changes auth, accepts a new kind of input or stores personal data.
- `architecture.md` in `wyner:kb-design` when the issue adds a component, API or data model.

## The five rules for acceptance criteria

1. Write the result, not how to build it.
2. The result is easy to observe.
3. Each AC can be checked even without a test (it carries a `Check:` line).
4. Only what is specific to this issue; anything every issue needs is Definition of Done.
5. Error cases start with "If": `If <condition>, <observable result>.`

List them as a checklist (`- [ ] <result>`, then a `Check:` line), not as `AC1`, `AC2`.

Details, examples and the AC-or-DoD table: `references/acceptance-criteria.md`.

## Depth

| | Light (default) | Deep (asked for, or a large or risky issue) |
|---|---|---|
| Output | Goal, ACs with Check lines, 1–3 slices, in the chat | The full template, written to a file if the user wants one |
| Questions | Only those that block slice 1 | All open questions, each with an owner |
| Gate | Definition of Ready "Always" items | The whole Definition of Ready |

## Steps

1. **Read the issue and the code it touches.** Restate the goal as a result in one line. Find the
   screens, endpoints, jobs and data involved (Grep, Read) so the ACs name real places to observe.
2. **Draft the ACs.** Normal behavior first, then one `If …, …` per error, invalid input, missing
   permission, empty state, limit and timeout that matters for this issue. One result per AC.
3. **Check every AC** against the table in `references/acceptance-criteria.md`. Rewrite or move to
   the DoD until each passes all five rules. Add a `Check:` line to each.
4. **List assumptions and questions.** State assumptions so they can be corrected. Ask only a
   question whose answer changes an AC or the slices; give your recommended answer with it.
5. **Slice.** Vertical, small, ordered by dependency then risk; every AC in exactly one slice.
   Count the packages or layers the change touches. Three or more → propose one stacked PR per
   group that can merge alone (see Troubleshooting).
6. **Flag risks** that need more than a normal review (auth, personal data, money, migration,
   public API) and say whether a threat model, design doc or ADR is needed.
7. **Gate.** Check the Definition of Ready items for this depth; report what is missing.
8. **Hand over.** Output with `references/plan-template.md`. Write no code. When the user approves,
   the next step is `wyner:wf-implement-feature` for slice 1.

## Rules of the road

- Write the plan by `writing-style.md` in `wyner:kb-ops`: short lines, no filler, one result per AC.

- No solution words in the goal or the ACs (table, endpoint name, class, library) unless the
  issue is itself about that interface, such as a public API contract.
- Numbers only when this issue sets them (a time limit, a size); otherwise leave them to the DoD
  or the project's standards.
- Don't invent requirements. An AC the issue does not support goes under Questions.
- A bug report gets ACs too: the corrected behavior, plus `If` cases for the conditions that
  triggered the bug.

## Quality gate

Every AC passes the five rules and has a Check line. Every AC is in exactly one slice, and every
slice delivers at least one AC. Generic items are in the DoD, not the ACs. Open questions that
change the plan are listed with an owner.

## Examples

**Light.** User pastes: "Customers want to reorder a previous order." Output: goal, a checklist of
four ACs (including `If an item is no longer sold, …`), two slices, one question about stock limits. No code.

**Deep.** User: "plan the password reset feature, đầy đủ." Output: full template; ACs cover the
email, token expiry (`If the link is older than 30 minutes, …`), reuse, unknown email (same
message as a known one); threat model flagged as required; four slices; DoR checked.

## Troubleshooting

- **The issue is a solution ("add a Redis cache").** Ask for, or infer and state, the result it is
  meant to achieve, and write the ACs for that result.
- **An AC can only be observed in the database.** Find the user-visible effect (a screen, a
  response, an export) or an operator-visible one (admin page, metric); if none exists, ask
  whether one is needed.
- **Too many ACs (more than about 8).** The issue is too big: propose splitting it into issues.
- **The change touches three or more packages or layers** (contract, worker, db, UI…). Propose
  stacked PRs, one per layer that can merge alone, for example (a) worker and db write the view,
  (b) the contract adds the record, (c) the console page reads it. One wide PR reviews slowly,
  conflicts with main on every merge, and each merge risks dropping something.
