# DESIGN.md

<!-- Copy to the repo root as DESIGN.md and fill in. Agents read it before any UI work.
     Keep each line a rule or a value. Delete rows that don't apply. -->

## Type

- Typeface: <Inter> for all product UI.
- Other typefaces: <none> | <Serif X, marketing h1 only — never in the product>
- Sizes: <20 title · 16 heading and body · 14 small>. No other sizes.
- Hierarchy: size, weight, then neutral step.

## Spacing and shape

- Spacing scale (px): <4 8 12 16 20 24 32 48>. No other values.
- Radius: <4 8 12 16>. Nested: outer = inner + padding.
- Control heights: <32 · 40>.

## Color

- Tokens live in: <src/styles/tokens.css>. No raw hex outside it.
- Neutrals: <neutral-50 … neutral-900>, step up or down one level to adjust emphasis.
- Accent: <brand-500> — means <primary action> only.
- Status: <error, warning, success> — status only.
- Banned: <gradients, glows, purple outside the palette>.

## Icons

- Set: <Lucide | Iconsax Linear | Phosphor Regular>, stroke <1.5>. No other sets, no hand-drawn SVGs.
- Size: <16 beside 14–16 text · 20 in icon-only buttons>. Hit area ≥ 24 × 24.

## Text

- Banned: eyebrow text, emoji, `→` and `·` as UI, section labels above obvious sections.
- Token names state the role: `button-hover`, `input-border-focus`.

## Motion

- Duration: <150 ms> UI feedback, <250 ms> panels. Easing: <ease-out>.
- Only on state change. Respect `prefers-reduced-motion`.

## References

- Screens we follow: <Mobbin / Recent links, one line each on what to take>.
- Allowed outside parts: <affectUI components X, Y> · <none>.
- Backgrounds and effects: <marketing pages only, from Backgrounds Supply / Gradient Lab> · <none>.

## Data

- Sample data from: <schema / fixtures path>. Include empty, overflow and error states.
- Logos: <real, licensed> | <neutral placeholders>.
