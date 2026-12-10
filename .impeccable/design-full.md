---
name: Qualité des masterclasses
description: Revue hebdomadaire de la qualité des masterclasses Liora, sur le modèle d'une copie corrigée.
colors:
  ground: "#F7F7FB"
  surface: "#FFFFFF"
  surface-sunken: "#F0F0F6"
  line: "#E4E3EE"
  line-strong: "#CFCDE0"
  ink: "#1A1A33"
  ink-2: "#34344F"
  muted: "#55556E"
  lavender: "#DEDEFC"
  lavender-2: "#F0F0FE"
  focus: "#5A5AAB"
  rail: "#1A1A33"
  rail-current: "#2E2E5C"
  rail-ink: "#EDEDF8"
  rail-muted: "#A9A9C8"
  grade-critical: "#B93A1C"
  grade-watch: "#DD6A36"
  grade-ok: "#8F8DA3"
  grade-top: "#3B3B8C"
  grade-critical-tint: "#FBE1D9"
  grade-watch-tint: "#FDE9DC"
  grade-ok-tint: "#EEEDF3"
  grade-top-tint: "#E4E4F8"
  grade-critical-ink: "#8F2A12"
  grade-watch-ink: "#8A3B12"
  grade-ok-ink: "#3E3D55"
  grade-top-ink: "#2E2E78"
typography:
  page:
    fontFamily: "Work Sans Variable, system-ui, sans-serif"
    fontSize: "1.625rem"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  section:
    fontFamily: "Work Sans Variable, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Work Sans Variable, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
    lineHeight: 1.35
  figure:
    fontFamily: "Work Sans Variable, system-ui, sans-serif"
    fontSize: "1.625rem"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "-0.02em"
  grade-margin:
    fontFamily: "Work Sans Variable, system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "-0.02em"
  comment:
    fontFamily: "Inter Variable, system-ui, sans-serif"
    fontSize: "0.90625rem"
    fontWeight: 400
    lineHeight: 1.6
  body:
    fontFamily: "Inter Variable, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.55
  table:
    fontFamily: "Inter Variable, system-ui, sans-serif"
    fontSize: "0.84375rem"
    fontWeight: 400
    lineHeight: 1.45
  meta:
    fontFamily: "Inter Variable, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.45
  caption:
    fontFamily: "Inter Variable, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.4
  seasonal-display:
    fontFamily: "Gloock, ui-serif, Iowan Old Style, Palatino Linotype, Palatino, Georgia, serif"
    fontSize: "1.625rem"
    fontWeight: 400
    lineHeight: 1.15
rounded:
  xs: "3px"
  sm: "6px"
  md: "8px"
  lg: "12px"
  pill: "999px"
spacing:
  "1": "4px"
  "2": "8px"
  "3": "12px"
  "4": "16px"
  "5": "20px"
  "6": "24px"
  "8": "32px"
  "10": "40px"
  "12": "48px"
  "16": "64px"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.surface}"
    rounded: "{rounded.md}"
    height: "36px"
    padding: "0 12px"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    height: "36px"
    padding: "0 12px"
  panel:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.lg}"
  grade-chip-critical:
    backgroundColor: "{colors.grade-critical-tint}"
    textColor: "{colors.grade-critical-ink}"
    rounded: "{rounded.sm}"
  grade-chip-top:
    backgroundColor: "{colors.grade-top-tint}"
    textColor: "{colors.grade-top-ink}"
    rounded: "{rounded.sm}"
  nav-item-current:
    backgroundColor: "{colors.rail-current}"
    textColor: "{colors.rail-ink}"
    rounded: "{rounded.md}"
---

# Design System: Qualité des masterclasses

Source of truth for code: `frontend/src/lib/styles/tokens.css`. This file explains the tokens; change both together.

## Overview

**Creative North Star: "La copie corrigée"**

The tool reads like a marked exam paper: the learners' words take the page, and the grade sits in the margin, written large in figures, with a short verdict under it. Everything else (rankings, trends, distributions) is the teacher's summary sheet: quiet, aligned, measured on one fixed scale so that a bar in one table means the same as a bar in another.

It is an Operate surface used weekly by a handful of ops and pedagogy leads. Density is medium; the page is light and airy; brand lives in the navy rail, the Work Sans headings and the precise details rather than in decoration. Attention comes first: what needs action this week is above what is going well.

**Key Characteristics:**
- Comments are the evidence and get the most room and the best typography.
- One grade scale everywhere, anchored on the business thresholds, never colour alone.
- Every number carries its time window and its threshold.
- Flat panels with hairline borders; shadows only on floating layers.
- Text set small and calm (14 px body, 12 px floor), at the user's request.

## Colors

Restrained: navy ink and lavender neutrals carry the interface; colour is spent on grades.

### Primary
- **Ink navy** (#1A1A33): text, primary buttons, the navigation rail, the active language segment.

### Grade scale (the only saturated colours)
- **Critique** (#B93A1C fill, #FBE1D9 tint, #8F2A12 ink): grade of 3 or less.
- **À surveiller** (#DD6A36 fill, #FDE9DC tint, #8A3B12 ink): under 4.0. Orange means this and nothing else.
- **Correct** (#8F8DA3 fill, #EEEDF3 tint, #3E3D55 ink): 4.0 up to 4.8.
- **Excellent** (#3B3B8C fill, #E4E4F8 tint, #2E2E78 ink): 4.8 and above.

Palette checked with the dataviz validator for colour-vision deficiencies (adjacent pairs separated in lightness as well as hue). Fills are for marks (bars, heatmap cells, histogram), tints for chips, inks for text on tints.

### Neutral
- **Ground** (#F7F7FB): page background.
- **Surface** (#FFFFFF): panels, dialogs, inputs.
- **Line / line strong** (#E4E3EE / #CFCDE0): hairlines between rows, control borders.
- **Muted** (#55556E): secondary text, at 7:1 on the ground.
- **Lavender** (#DEDEFC): selection and the comment margin rule.
- **Focus** (#5A5AAB): the 2 px focus ring.

### Named Rules
**The Written Grade Rule.** A grade is always written as a number. Colour only repeats what the figure says.

**The One Scale Rule.** Bars encode a grade by length on a fixed 1 to 5 scale with marks at 3, 4 and 4.8. Never rescale a bar to the min and max of its table.

## Typography

**Display Font:** Work Sans Variable (self-hosted via Fontsource)
**Body Font:** Inter Variable (self-hosted via Fontsource)

**Character:** Work Sans gives headings and figures the Liora voice; Inter carries comments, tables and labels with tabular numerals.

### Hierarchy
- **Page** (600, 26 px, 1.15, -0.02em): one h1 per page.
- **Section** (600, 17 px, 1.3, -0.01em): h2 above each block.
- **Title** (600, 15 px, 1.35): panel and chart titles, masterclass names in comment groups.
- **Figure** (600, 26 px, -0.02em): key figures in the stats band.
- **Grade margin** (600, 24 px): the grade beside a comment (18 px on mobile).
- **Comment** (400, 14.5 px, 1.6, max 70ch): learner comments.
- **Body** (400, 14 px, 1.55).
- **Table** (400, 13.5 px, tabular numerals).
- **Meta** (13 px) and **Caption** (12 px, the floor): windows, dates, legends, axis labels.

### Seasonal theme
**Gloock** (400, self-hosted, SIL OFL 1.1) exists only inside the optional Christmas theme (`SEASONAL_THEME=christmas`, `frontend/src/lib/themes/christmas/`). It replaces Work Sans on the page h1, the login title and dialog titles, nowhere else. It is loaded with the theme chunk, so it costs nothing when the theme is off. Grades, figures, tables and body text never change face.

### Named Rules
**The Twelve Pixel Floor.** No text below 12 px, charts included (axis labels 11.5 px are the single exception inside SVG).

## Layout

A 232 px navy rail on the left (208 px under 1100 px), content up to 1240 px with 40 px side padding. Under 900 px the rail becomes a sticky top bar with a "Menu" button opening a navigation drawer. Grids stack to one column under 1100 px. Spacing follows a 4 px step; sections are separated by 40 px, more space above a heading than below it. No horizontal scroll at 390 px.

## Elevation & Depth

Flat by default: panels have a 1 px border and no shadow. Only floating layers (dialogs, toasts, tooltips, the mobile drawer) carry a shadow, and they carry no border.

### Shadow Vocabulary
- **Overlay** (`0 12px 32px -8px rgb(26 26 51 / .24), 0 2px 6px rgb(26 26 51 / .08)`): dialogs, toasts, login card.
- **Tip** (`0 6px 16px rgb(26 26 51 / .18)`): chart tooltips.

## Shapes

Panels 12 px, controls 8 px, chips 6 px, bars 3 px, pills fully rounded and only for small controls (language filter, filter chips, window badges). No one-sided borders on rounded boxes; the comment margin rule is a straight hairline in an unrounded column.

## Components

### Buttons
- **Shape:** 8 px radius, 36 px high (30 px small).
- **Primary:** ink background, white text. **Secondary:** white with a strong hairline. **Ghost:** no border. **Danger:** critique fill, only for confirmed destructive or outward actions.
- **States:** border darkens on hover, 0.98 scale on press, spinner and `aria-busy` while loading, 55 % opacity when disabled.

### Chips
- **Grade chip:** tint background, ink text, "4,71/5", band name for screen readers.
- **Pill:** hairline outline, caption text, for windows and thresholds ("30 derniers jours", "20 sessions minimum"); the watch variant is reserved for "à surveiller".

### Cards / Containers
- **Panel:** white, 12 px radius, 1 px line border, 16–20 px padding. Never nested.

### Inputs / Fields
- **Style:** 38 px high, 8 px radius, strong hairline, white. Label above, hint or error below, linked with ids.
- **Focus:** 2 px focus ring. **Error:** critique border and ink message.

### Navigation
- Rail items 14 px, 8 px radius; current item on #2E2E5C and bold; secondary tools (Réévaluation des temps, Récaps Slack, Importer des fichiers) under a separator in muted lavender.

### Signature: the corrected comment
The comment text on the left (14.5 px, up to 70ch) and the grade in a right margin column: large figure, "/5", band name, date, separated by a lavender hairline. On mobile the margin moves above the text as one line.

### Charts
Custom SVG on d3-scale/d3-shape, redrawn at the real width. Every chart has a title, a caption with its window, a tooltip, keyboard exploration where it has points, a "Voir le tableau" alternative, an empty state, and no motion under reduced motion. Trend lines show the 4.0 threshold dashed in watch orange.

## Do's and Don'ts

### Do:
- **Do** write every grade as a number with a French decimal comma (4,71).
- **Do** state the window and threshold of every figure ("30 derniers jours", "20 sessions minimum").
- **Do** use the animation grade everywhere except for the grade of a masterclass itself.
- **Do** use toasts and inline states for feedback; confirm actions with outside effects in a dialog that shows what will happen.

### Don't:
- **Don't** use `alert()`, "voir console", or English UI copy.
- **Don't** show red/green alone, or min-max colours for grades.
- **Don't** add eyebrows above headings, nested cards, gradient text or decorative shadows.
- **Don't** display 1970-01-01 dates: they are missing values.
