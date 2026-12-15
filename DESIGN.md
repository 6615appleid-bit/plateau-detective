---
version: alpha
name: Plateau Detective
description: Direction B "premium minimal", chosen by Mill 2026-12-13 from three rendered directions. Apple/Oura language — an editorial serif conclusion sentence opens every screen, generous whitespace, a light-weight large number against a hairline fact table, an extremely thin trend line, typeface hierarchy (serif/sans/mono, weight, size — never pale grey text; Mill 2026-12-13). Density 3 / Variance 4 / Motion 2.

colors:
  canvas: "#FBFBF9"
  ink: "#1D1D1F"
  secondary: "#2E3440"
  muted: "#333A45"
  faint: "#3D4654"
  hairline: "#E8E8EC"
  divider: "#D9D9DE"
  navy: "#24344E"
  slate: "#5B7FA6"
  negative: "#B3261E"
  volume-bar: "#C9CEDA"

typography:
  conclusion:
    fontFamily: '"Noto Serif", Georgia, "Songti SC", serif'
    fontSize: clamp(42px, 6vw, 68px)
    fontWeight: 300
    lineHeight: 1.12
    letterSpacing: -0.01em
  lift-conclusion:
    fontFamily: '"Noto Serif", Georgia, "Songti SC", serif'
    fontSize: clamp(38px, 5.2vw, 60px)
    fontWeight: 300
    lineHeight: 1.14
  big-number:
    fontFamily: '-apple-system, "Helvetica Neue", "Noto Sans", sans-serif'
    fontSize: clamp(84px, 11vw, 128px)
    fontWeight: 200
    lineHeight: 0.95
    letterSpacing: -0.03em
  lead:
    fontFamily: '-apple-system, "Helvetica Neue", "Noto Sans", sans-serif'
    fontSize: 20px
    fontWeight: 300
    lineHeight: 1.6
  body:
    fontFamily: '-apple-system, "Helvetica Neue", "Noto Sans", sans-serif'
    fontSize: 16px
    fontWeight: 300
    lineHeight: 1.65
  meta:
    fontFamily: '-apple-system, "Helvetica Neue", "Noto Sans", sans-serif'
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: '-apple-system, "Helvetica Neue", "Noto Sans", sans-serif'
    fontSize: 12.5px
    fontWeight: 600
    lineHeight: 1.4

rounded:
  button: 999px

spacing:
  section: 110px
  opening-top: 76px
  focus-gap: 64px
  column-gap: 72px
  gutter: 32px

motion:
  press: "transform 150ms ease-out, scale 0.96"
  hover: "150ms ease-out"

components:
  top-bar:
    backgroundColor: "{colors.canvas}"
    padding: 26px 40px 0
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "#FFFFFF"
    rounded: "{rounded.button}"
    padding: 8px 20px
  button-plain:
    backgroundColor: transparent
    textColor: "{colors.ink}"
    borderColor: "{colors.divider}"
    rounded: "{rounded.button}"
    padding: 8px 20px
  summary-row:
    borderBottom: "1px solid {colors.hairline}"
    padding: 22px 4px
  fact-table:
    borderBottom: "1px solid {colors.hairline}"
    padding: 11px 0
---

# Plateau Detective — Design System (v4, direction B)

## Overview

Mill chose direction B "premium minimal" on 2026-12-13 after
rejecting v1 (rough report), v2 (AI-template look) and v3 (restraint
stripped into flatness). Three directions were rendered from the same
bench-press screen; B won. The whole product now speaks B:

- **Conclusion first.** Every screen opens with one editorial serif
  sentence that states the finding — "Three lifts have stopped
  *moving.*", "Your bench has stopped *moving.*", "Connected. No
  workouts *yet.*", "What the log cannot *show.*" The final word is
  italic in deep navy; that italic word is the memorable element,
  repeated as a signature.
- **One number, set light and large**, against a hairline fact table
  (change / best session / frequency / work sets), split by a 1px
  vertical divider.
- **Whitespace is the layout.** Sections breathe at 110px; nothing is
  boxed, carded or badged. Hairlines and typeface hierarchy (serif/sans/mono, weight, size — never pale grey text; Mill 2026-12-13) do all the
  structural work.
- **The chart is a whisper**: a 2px straight-segment line (no
  smoothing — a spline invents data), labelled only at the first and
  last session, baseline hairline, dates in the label row. Weekly
  volume is a quiet strip of pale bars beneath it.

References (VoltAgent/awesome-design-md, read-only documents):
Apple — typeface hierarchy (serif/sans/mono, weight, size — never pale grey text; Mill 2026-12-13), hairlines, single accent, calm type scale;
Oura — editorial serif headline, flat fills, decisive CTA colour.
Rejected: Oura cream/earth/sage palette and eyebrows, Apple
marketing-hero proportions, any gradient, glow or shadow.

Owner rules: no green anywhere, purple not used at all in v4
(Mill: documents and products do not need much purple), demo data
always labelled, honesty copy unchanged.

## Colors

Nearly no colour. Ink on warm near-white; three dark slate tiers for hierarchy, all clearly readable;
hairlines for structure. Navy appears only in the italic accent word,
links and the plateau trend line. Muted red encodes a negative
change and nothing else; slate encodes progressing. "Not enough
data" is dark slate — a first-class verdict, never an error colour.

## Typography

Two families: a serif for conclusions and lift names, a sans for
everything else. Light weights at display sizes only (300 serif,
200 number); body text is 16–20px at weight 300–400, never below
12.5px. Sentence case everywhere; no eyebrows, no tracked capitals.
Tabular numerals so fact tables align. Headlines use
`text-wrap: balance`, prose `pretty`.

## Layout

Centred editorial column, max 1060px, content measures at 880px
(summary, charts, why/next columns) and 640px (lead prose). Reading
order: top bar → conclusion opening → hairline summary list (each
row anchors to its lift) → one conclusion section per lift → limits
→ footer. Why/Next session sit in two columns 72px apart. Under
760px everything stacks: summary rows become two-line, the big
number centres above its fact table, columns collapse. Checked at
390×844.

## Elevation & Depth

None. No shadows, no cards, no tinted panels. Depth is type scale,
weight and whitespace.

## Shapes

One shape: the pill button (ink fill for the single primary action,
hairline outline for Disconnect). Everything else is type and
hairlines. Chart end points are a filled dot (first) and a hollow
ring (last).

## Motion

Almost none (Motion 2): button press scale 0.96 at 150ms, link and
row-name colour at 150ms. No entrance animation, no smooth-scroll
hijacking, nothing loops.

## Voice & Content Strategy

Plain sentences that state the finding, then the evidence. Causes
keep their confidence in dark mono text; recommendations keep concrete
weights and reps. Demo data is labelled in the top bar and under
the opening lead. No marketing verbs, no exclamation.

## Components

- **Top bar** — wordmark left; status text, Privacy, one pill
  button (Connect Hevy / Disconnect) right. No border, no fill.
- **Summary list** — hairline rows: serif lift name, verdict in
  dark mono verdict, light e1RM number, coloured change. The row is the link.
- **Lift section** — meta line, serif conclusion, lead, big number
  + fact table, trend line, volume strip, Why / Next session.
- **Empty state** — same conclusion opening, numbered hairline
  steps in serif numerals, one pill preview button.
- **Privacy / error** — serif headline ("Privacy, plainly."), narrow
  prose column, same top bar and footer.

## Do's and Don'ts

Do:
- Lead with the conclusion sentence; keep the italic navy word.
- Let whitespace and hairlines carry structure.
- Label demo data wherever it appears.
- Inspect real browser renders (desktop + 390×844) before shipping.

Don't:
- No cards, badges, chips, gradients, shadows, glow or eyebrows.
- No green, no purple scheme, no second accent family.
- No smoothed chart curves, area fills or axis clutter.
- Don't style "not enough data" or an empty account as an error.
