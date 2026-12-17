---
name: wf-plan
description: Turns a request, issue or ticket into a short spec before any code is written - a one-line goal, scope, an acceptance-criteria checklist of observable results (errors as "If ..., ...") each with a manual check, open questions, and small vertical slices. Use when the user asks to plan, scope, break down or estimate work, write or improve acceptance criteria, review a ticket before starting, or says "lên kế hoạch", "viết AC", "tiêu chí nghiệm thu", "chia task", even if they only paste an issue. Not for writing the code (use wyner:wf-implement-feature) or choosing between design options (use /wyner:qg-decide).
compatibility: Claude Code with the wyner wf plugin. Uses the kb and sec plugins when installed. Read-only, it writes no code.
metadata:
  author: wyner
  version: 1.3.0
---

# Plan

Define "done" before building. The person who asked must be able to read the ACs, agree, and
later tick each one by hand.

**Paths:** `references/…` is relative to `${CLAUDE_SKILL_DIR}`; `checklists/…` to the plugin root
(`${CLAUDE_SKILL_DIR}/../..`). `wyner:kb-design`-style names are skills in other wyner plugins: load
them with the Skill tool, or use the project's conventions if missing.

## Load

- `references/acceptance-criteria.md` — always, before the first AC.
- `references/plan-template.md` — output shape and slice rules.
- `checklists/definition-of-ready.md` (exit gate), `checklists/definition-of-done.md` (generic items).
- `threat-modeling.md`, `privacy-data.md` in `wyner:sec-secure-coding` — new service, auth, input type or personal data.
- `architecture.md` in `wyner:kb-design` — new component, API or data model.

## AC rules

1. Result, not implementation.
2. Observable: say where to look.
3. Checkable by hand: one `Check:` line.
4. Specific to this issue; generic items go to the DoD.
5. Errors: `If <condition>, <result>.`

Write them as a checklist (`- [ ] …`), never `AC1`, `AC2`.

## Keep it short

A spec is read, not studied.

- One line per AC, about 15 words. One line per Check.
- No prose paragraphs, no background the issue already says, no restated rules.
- Drop empty sections. No "N/A".
- Light plan fits on one screen.

## Depth

| | Light (default) | Deep (asked, or large or risky) |
|---|---|---|
| Output | Goal, ACs, 1–3 slices, in chat | Full template, to a file if wanted |
| Questions | Only those blocking slice 1 | All, each with an owner |
| Gate | DoR "Always" items | Whole DoR |

## Steps

1. **Read** the issue and the code it touches. Goal = one result line.
2. **Draft ACs.** Happy path, then one `If …` per error, bad input, no permission, empty state,
   limit or timeout that matters here.
3. **Check** each AC against the five rules; rewrite or move to the DoD.
4. **Questions:** only those that change an AC or a slice, each with your recommended answer.
5. **Slice:** vertical, small, ordered by dependency then risk; each AC in exactly one slice.
   3+ packages or layers → propose stacked PRs.
6. **Flag risks** (auth, personal data, money, migration, public API) and whether a threat
   model, design doc or ADR is needed.
7. **Gate** on the DoR for this depth; name what is missing.
8. **Hand over** with the template. No code. Next: `wyner:wf-implement-feature` for slice 1.

## Rules

- Style: `writing-style.md` in `wyner:kb-ops`.
- No solution words (table, endpoint, class, library) unless the issue is that interface.
- Numbers only when this issue sets them.
- Don't invent requirements; unsupported ACs go under Questions.
- Bug reports get ACs too: the fixed behavior plus `If` cases for the trigger.

## Quality gate

Every AC passes the five rules, fits one line and has a Check. Each AC is in one slice; each
slice delivers one or more. Generic items are in the DoD.

## Examples

**Light.** "Customers want to reorder a previous order." → goal, 4 ACs (one `If an item is no
longer sold, …`), 2 slices, 1 question on stock limits.

**Deep.** "plan password reset, đầy đủ." → full template; ACs for email, expiry (`If the link is
older than 30 minutes, …`), reuse, unknown email; threat model required; 4 slices.

## Troubleshooting

- **Issue is a solution ("add Redis").** Write ACs for the result it should achieve.
- **Only visible in the DB.** Find a user- or operator-visible effect; none → ask.
- **More than ~8 ACs.** Too big: propose splitting the issue.
- **3+ packages or layers.** One stacked PR per part that merges alone, e.g. (a) worker + db,
  (b) contract, (c) UI. Wide PRs review slowly and conflict on every merge.
