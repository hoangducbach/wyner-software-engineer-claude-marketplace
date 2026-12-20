# Slop review

A pass over a screen or a UI diff before anyone polishes it. First delete, then fix. Rules and
reasons: `ui.md`.

## Round 1: delete

| Look for | Action |
|---|---|
| Eyebrow text, section names above sections | Delete |
| Text repeating a chart, number or heading | Delete |
| Paragraphs over two lines in product UI | Cut to one or delete |
| Emoji, `→` or `·` used as UI | Delete or replace with the icon set |
| Section separators between already-spaced blocks | Delete |
| Pulse, ping or glow on things that are not live | Delete |
| Scroll-reveal on main content | Delete |
| Library effect (glow, orb, gooey, WebGL) in product UI that `DESIGN.md` doesn't allow | Delete |
| Gradient or stock background behind dense content | Delete or move to marketing art |

## Round 2: fix

| Look for | Fix |
|---|---|
| A second typeface, or a serif `DESIGN.md` does not allow here | Use the product typeface |
| Font sizes off the scale, heading bigger than the page needs | Nearest scale size; one heading level down |
| Spacing off the scale (18, 22, 13 px) | Nearest scale step |
| Label farther from its input than from the field above | Tighten the label gap |
| Same radius on nested boxes | Outer = inner + padding |
| Color outside the palette, purple gradient, accent on more than one meaning | Palette neutral or the one accent |
| Two icon sets, or custom SVGs beside the set | One set |
| Icon bigger than adjacent text; tiny icon-only button | Cap-height icon; 24 × 24 px hit area |
| Vague token names (`quiet`, `soft`, `subtle-2`) | Role names (`button-hover`) |
| Best-case sample data only | Add empty, overflow and error states |
| A state the Checklist Design list for this component expects is missing | Add it |
| State change with no feedback | Short eased transition, reduced-motion safe |

## Severity in review

- **Major:** breaks hierarchy or use: off-scale spacing that breaks grouping, accent meaning two
  things, unreadable contrast, hit area under 24 px, no empty or error state.
- **Minor:** everything else in the tables.
- A finding the project's `DESIGN.md` explicitly allows is not a finding.

## Output

```
Delete: <element — file:line>, …
Fix: <element — rule — file:line>, …
DESIGN.md: <present / missing — offer the template>
```
