# UI resources

Sixteen outside sources, grouped by the job they do. Use them to start from real work instead of
inventing a look, then hold the result to `ui.md` and the project's `DESIGN.md`.

**Rules for every source**

- Reference, don't copy. Take the pattern (layout, flow, state), not the brand, art or copy.
- Check the license before shipping anything downloaded. Free and paid tiers differ per source.
- A source never overrides `DESIGN.md`: an effect, icon set or background the project didn't pick
  is not added.
- Pages behind a login (Mobbin, Cosmos boards, paid tiers) can't be read by the agent: ask the
  user for screenshots or links.
- Installing a third-party skill, CLI or package needs the user's yes (supply-chain rules in
  `wyner:sec-secure-coding`).

## 1. Look before drawing: real references

| Source | Use it for | Note |
|---|---|---|
| [Mobbin](https://mobbin.com) | Real mobile and web screens and flows: onboarding, navigation, empty and error states | Mostly behind a login |
| [Recent](https://recent.design) | Daily gallery of current web, app, motion and brand work (formerly Godly) | Free |
| [Spotted in Prod](https://spottedinprod.com) | Standout iOS apps and interaction clips | iOS only |
| [Cosmos](https://cosmos.so) | Saving and grouping visual references; search by color | Mood boards, not specs |
| [Deck Gallery](https://deck.gallery) | Pitch decks, reports, talks and brand guidelines | For slides and guidelines |

**How to use:** pick two or three references for the screen's job (an empty state, a settings
page), name what each shows, and write down the pattern you'll follow before writing code.

## 2. Check before shipping

| Source | Use it for | Note |
|---|---|---|
| [Checklist Design](https://checklist.design) | Checklists per page, component and flow (login, checkout, settings…) | Free |

**How to use:** open the checklist for the component or flow you built and run it after the
delete round of `slop-review.md`. Missing states (loading, empty, error, disabled) are Major.

## 3. Build: components, effects, agent skills

| Source | Use it for | Note |
|---|---|---|
| [affectUI](https://affectui.com) | React components and screens for AI-agent and SaaS UIs (approval cards, agent trees), one `.tsx` each, shadcn CLI | 75 items free (MIT), the rest paid (Pro) |
| [libraries.dev](https://libraries.dev) | A few React visual effects (beam, orb, gooey, metal) added by pasting a prompt into the agent | Effects, not components |
| [UI Skills](https://www.ui-skills.com) | Open-source agent skills for UI (`baseline-ui`, `improve-ui`, …) routed by `npx ui-skills start`; also an MCP server | MIT; third-party instructions |

- Prefer the project's own components; take a library component only for a piece the project
  lacks, and restyle it to `DESIGN.md` tokens.
- Effects (glow, orb, gooey, WebGL) are marketing-page art. In product UI they break rule 7 of
  `ui.md` (motion only on state change) unless `DESIGN.md` allows them.
- UI Skills overlaps `wyner:kb-ui`. When both load, the project's `DESIGN.md` and `ui.md` win; read a
  third-party skill before letting it change code.

## 4. Assets: icons, backgrounds, generative art

| Source | Use it for | Note |
|---|---|---|
| [Lucide](https://lucide.dev) | Open-source stroke icon set, packages for most frameworks | ISC license; the most common AI default |
| [Iconsax](https://iconsax.io) | Large icon set with several styles, packages for React, Vue, Svelte, Flutter | Free subset; most icons paid |
| [Backgrounds Supply](https://backgrounds.supply) | Gradient and generated backgrounds, wallpapers | Paid files; sales final |
| [Gradient Lab](https://backgrounds.supply/gradient-lab) | Animated gradients from shader presets, export PNG or MP4 | Free tool |
| [playgrnd.tools](https://playgrnd.tools) | Small in-browser generative tools for one-off visuals | Free, runs locally |
| [ASCII Magic](https://ascii-magic.com) | Turn an image or video into ASCII, pixel, halftone, glitch and similar styles | Free tier; Pro for full set |

- **One icon set** (`ui.md` rule 5): pick Lucide *or* Iconsax (or another) in `DESIGN.md`, never
  both. Lucide alone reads as "AI default": match stroke width and size to the type, or choose a
  set that fits the brand.
- **Backgrounds and gradients** are hero or marketing art only, from the palette in `DESIGN.md`.
  Never behind dense product UI, never purple-by-default.
- Export at the size used and compress (WebP or AVIF for images, MP4 for motion), with a static
  fallback under `prefers-reduced-motion`.

## 5. Present the work

| Source | Use it for | Note |
|---|---|---|
| [Shots](https://shots.so) | Device and browser mockups from screenshots, for launches, stores and social posts | Free tier; 4K and video on paid plans |

**How to use:** frame real screenshots with real data (rule 6 of `ui.md`), not placeholder
content.

## Quick map

| I need… | Go to |
|---|---|
| How others solved this screen or flow | Mobbin, Recent, Spotted in Prod |
| A visual direction or mood | Cosmos, Recent, Deck Gallery |
| Did I miss a state or detail? | Checklist Design |
| A missing component (AI agent UI) | affectUI |
| One striking effect for a marketing page | libraries.dev, Gradient Lab |
| Icons | Lucide or Iconsax, the one `DESIGN.md` names |
| A background or texture | Backgrounds Supply, playgrnd.tools, ASCII Magic |
| Launch or store images | Shots |
