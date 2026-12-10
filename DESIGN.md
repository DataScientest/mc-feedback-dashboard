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

<!-- impeccable:design-map -->
Name: Qualité des masterclasses
Colors: ground #F7F7FB, surface #FFFFFF, surface-sunken #F0F0F6, line #E4E3EE, line-strong #CFCDE0, ink #1A1A33, ink-2 #34344F, muted #55556E, lavender #DEDEFC, lavender-2 #F0F0FE, focus #5A5AAB, rail #1A1A33, rail-current #2E2E5C (+14 more in the frontmatter)
Fonts: Work Sans Variable (page, section, title, figure, grade-margin); Inter Variable (comment, body, table, meta, caption); Gloock (seasonal-display)
Spacing: 1 4px, 2 8px, 3 12px, 4 16px, 5 20px, 6 24px, 8 32px, 10 40px, 12 48px, 16 64px
Radius: xs 3px, sm 6px, md 8px, lg 12px, pill 999px
North Star: "La copie corrigée"
Rules:
- The Written Grade Rule. A grade is always written as a number.
- The One Scale Rule. Bars encode a grade by length on a fixed 1 to 5 scale with marks at 3, 4 and 4.8.
Elevation:
- Overlay: 0 12px 32px -8px rgb(26 26 51 / .24), 0 2px 6px rgb(26 26 51 / .08)
- Tip: 0 6px 16px rgb(26 26 51 / .18)
Don't:
- Don't use `alert()`, "voir console", or English UI copy.
- Don't show red/green alone, or min-max colours for grades.
- Don't add eyebrows above headings, nested cards, gradient text or decorative shadows.
- Don't display 1970-01-01 dates: they are missing values.
Do:
- Do write every grade as a number with a French decimal comma (4,71).
- Do state the window and threshold of every figure ("30 derniers jours", "20 sessions minimum").
- Do use the animation grade everywhere except for the grade of a masterclass itself.
- Do use toasts and inline states for feedback; confirm actions with outside effects in a dialog that shows what will happen.
Map: frontend/src/lib/styles/tokens.css
Map: frontend/src/lib/themes/christmas/
Full: .impeccable/design-full.md (read a section when you need its detail)
