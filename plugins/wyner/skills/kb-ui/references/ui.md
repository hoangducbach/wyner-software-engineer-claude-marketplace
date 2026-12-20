---
paths:
  - "**/*.{tsx,jsx,vue,svelte,astro}"
  - "**/*.{css,scss,sass,less}"
  - "**/*.html"
  - "**/tailwind.config.*"
  - "**/DESIGN.md"
---

# UI

> **Precedence:** the project's `DESIGN.md` (template: `templates/design.md` in skill `wyner:kb-ui`),
> design tokens and existing screens win over this file. No `DESIGN.md` → follow these rules and
> offer to create one.

AI-made UI looks the same everywhere: extra text, extra type, off-scale spacing, color without
meaning, mixed icons, perfect data, no motion. Each rule below removes one of those.

## 1. Less text

**Rule:** every word must earn its place. Cut eyebrows, section labels, supporting lines and
captions that repeat what a chart, number or heading already shows.

- No symbols standing in for UI: `→` instead of an icon, `·` as a separator ("Acme · 3h").
- No emoji in product UI.
- Token and class names say the role: `button-hover`, not `button-quiet`.

✅ A card with a title and a chart. ❌ The same card plus "📈 Trends" eyebrow and "This chart
shows revenue rising over time."

**Verify:** delete each text block; if nothing is lost, leave it deleted.

## 2. One typeface, few sizes

**Rule:** one typeface in product UI unless `DESIGN.md` allows another, and only where it allows
it. About three sizes (e.g. 20 title, 16 heading and body, 14 small) from the type scale.

- Hierarchy by color (a lighter neutral) as well as size and weight.
- Headings sized to the page: one short question above a chat box is a regular heading, not h1.
- A brand serif allowed only for marketing h1 never leaks into the product.

**Verify:** `grep -oE 'font-size:[^;]+|text-(xs|sm|base|lg|[0-9]?xl)' -r src | sort | uniq -c`
shows only scale values; one `font-family` stack.

## 3. Spacing on the scale

**Rule:** every padding, margin, gap and size comes from the spacing scale. A value between two
steps (18 when the scale goes 16 → 20) is a bug.

- **Proximity:** related items closer to each other than to anything else; a label sits nearer
  its input than the previous field.
- **Nested corners:** outer radius = inner radius + padding between them. Same radius on both
  looks wrong.
- Control heights from the scale too; buttons in one row share a height.

✅ `outer: 16px radius, 8px padding → inner: 8px radius`. ❌ both 12px.

**Verify:** grep for raw `px` values and arbitrary Tailwind values (`p-[18px]`); each one is
on the scale or has a comment saying why.

## 4. Color means something

**Rule:** accent color is rare and always means one thing (primary action, selection, status).
Neutrals carry the hierarchy in steps.

- Only palette colors. No purple gradients, glows or glowing text unless `DESIGN.md` has them.
- Too loud → one neutral step down. Too faint or needs focus → one step up.
- Status colors (error, warning, success) used only for status.

**Verify:** grep for hex, `rgb(`, `hsl(` outside the token file → zero.

## 5. One icon set

**Rule:** one icon set, the one `DESIGN.md` names (for example Lucide or Iconsax; see
`resources.md`). No hand-drawn SVG icons next to it, no
second set for "just this one".

- Icon beside text: no larger than the text's cap height (arrows included).
- Icon-only button: icon large enough to aim at, hit area at least 24 × 24 px (WCAG 2.5.8),
  with an accessible label.
- No pulse or ping icons unless something is live right now.

**Verify:** one icon package in `package.json`; grep for inline `<svg` in components.

## 6. Real data

**Rule:** design and test with data as messy as production. Read the schema and the backend's
limits before drawing.

- Longest allowed name, empty state, one item, 10,000 items, missing avatar, zero, negative,
  error, slow load.
- Real logos and names only with permission; otherwise plain placeholders, not fake brands.
- Charts with gaps, spikes and flat lines, not smooth curves.

**Verify:** each screen has a story or test with empty, overflow and error data.

## 7. Motion where something changes

**Rule:** animate state changes (open, close, add, remove, load, success, error), not page
decoration. No scroll-reveal on content the user came for.

- Short: about 100–250 ms for UI feedback, eased.
- Respect `prefers-reduced-motion`.
- No change in state, no animation; a change with no feedback is a bug.

**Verify:** toggle `prefers-reduced-motion: reduce`; every state change still has feedback.

## Sources

WCAG 2.2 (1.4.3 contrast, 2.5.8 target size, 2.3.3 animation from interactions); Material Design
3 and Apple HIG (type scale, spacing, motion durations); Gestalt principle of proximity; Hewar
Saber, "How I unslop design"; outside sources: `resources.md`.
