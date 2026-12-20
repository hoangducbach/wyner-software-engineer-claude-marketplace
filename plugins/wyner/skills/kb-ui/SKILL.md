---
name: kb-ui
description: Wyner UI rules that keep interfaces from looking AI-made ("slop") - less text, one typeface and few sizes, spacing on a scale with proximity and nested-corner radius, color with meaning, one icon set, real messy data, motion only on state change - plus a delete-then-fix slop review, a DESIGN.md template for project-specific tokens, and a map of outside resources (Mobbin, Recent, Checklist Design, affectUI, UI Skills, Lucide, Iconsax, Backgrounds Supply, Shots and more) with when and how to use each. Use when building, changing or reviewing a screen, component, page or stylesheet, when the user says "unslop", "trông như AI làm", "làm đẹp UI", "review UI", asks for a DESIGN.md, or asks where to find UI references, components, icons, backgrounds or mockups. Not for visual brand or marketing art direction, architecture (use wyner:kb-design) or code style (use wyner:kb-code).
metadata:
  author: wyner
  version: 1.1.0
---

# UI (wyner:kb-ui)

A lookup, not a procedure. The project's `DESIGN.md`, tokens and existing screens win over every
file here.

Files are next to this file (`${CLAUDE_SKILL_DIR}`).

| Need | Read |
|---|---|
| Writing or changing UI code | `references/ui.md` |
| Reviewing a screen or UI diff ("unslop") | `references/slop-review.md` |
| Project has no `DESIGN.md`, or asks for one | `templates/design.md` |
| References, components, icons, backgrounds, mockups from outside | `references/resources.md` |

## Steps for UI work

1. Read the project's `DESIGN.md`. Missing → use `references/ui.md` and offer to create one
   from `templates/design.md`, filled from the existing tokens.
2. Read the schema or API limits behind the screen so sample data is real. For a new screen or
   flow, find two or three real references first (`references/resources.md`, section 1).
3. Build. Then run the delete round from `references/slop-review.md` on your own output, and the
   matching Checklist Design list, before showing it.

`references/ui.md` carries a `paths:` block: `/wyner:kb-init` copies it into a project's
`.claude/rules/` so it loads whenever a UI file is touched.
