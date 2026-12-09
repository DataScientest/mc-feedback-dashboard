# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Decided by the user on 2026-12-09:

- Frontend: SvelteKit 2 + Svelte 5 + TypeScript + Vite, SPA mode (`adapter-static` with a fallback page, `ssr = false`). Built in a Node stage of a multi-stage Docker build; the runtime image stays Python, with no Node at runtime.
- Backend: Flask stays. A read-only JSON layer `/api/v1` reuses the existing functions without changing what they compute. New read-only aggregation endpoints are allowed when a chart needs them, built from existing data, and listed for approval before they are coded.
- Security: same session model plus CSRF protection (header + cookie), which the old frontend did not have. Upload keeps the same server-side validation.
- Tests: pytest on `/api/v1` covering, at minimum, authentication on every route, rejection without a CSRF token, upload validation, and the JSON response format. E2E covers login, navigation, filters and upload.
- `/reeval` stays as it is (own Jinja templates), reachable from the new navigation.

## Users

Ops and pedagogy leads at Liora (ex DataScientest). A small group reviews the dashboard weekly, typically on Monday: who animated well or badly over the last 30 days, which masterclasses drew negative comments, and which recaps to post to Slack. Animateur and masterclass detail pages are opened from there to investigate one person or one session.

## Product Purpose

Turn Nexus post-session survey exports into a weekly quality review of masterclasses and their animateurs: rankings, averages, session counts, written comments, and Slack recaps. Success means a lead spots the people and sessions that need attention in minutes, reads the actual comments, and acts (talks to the animateur, posts the recap).

## Positioning

Internal tool. Its value is the joining of Liora-specific mappings (meeting to masterclass, masterclass to pôle and TechAway verticale/level/TP, animateur to rôle) with raw survey answers, plus a Slack bot that posts the weekly negative-comment recap automatically on Monday 05:00 Europe/Paris.

## Operating Context

- Data comes from Nexus Insights survey exports (`post_meeting_masterclass`, `techaway_post_tp`, FR and EN), fetched through the Nexus API ("Actualiser") or uploaded as CSV as a fallback.
- One shared Nexus login unlocks the app for everyone (credentials encrypted at rest).
- Global FR/EN/all language filter stored in the session.
- Deployed with Docker Compose behind nginx; logs in `logs/`, `make logs`.
- Seasonal theme (Christmas) can be switched on with `SEASONAL_THEME`.

## Capabilities and Constraints

- Pages: dashboard (top animateurs, animateurs under 4, negative comments of the week), leaderboard (two configurable rankings, min sessions, roles, active only), animateurs list by rôle with search, animateur detail, masterclasses by pôle, masterclass detail, comments with grade/length/period filters, TechAway (verticale, level, TP), Slack bot (three recaps), upload, login, error, no data. A separate "Time Reeval" module lives under `/reeval`.
- Business thresholds in the backend: top = average >= 4.8 over 30 days, under 4.0 = attention, negative comment = grade <= 3, leaderboard minimum 20 sessions by default.
- Animateurs are identified by email address in the data.
- Backend computations, data and Slack bot behaviour are fixed; the frontend may change.
- Copy is French, without franglais ("Importer", not "Upload"; "Classement", not "Leaderboard"), French capitalisation ("Se connecter").
- Data history available (masterclass exports, checked 2026-12-09): February 2023 to December 2026, about 200 weeks, of which about 100 have 20 or more grades; recent weeks carry 100 to 200 grades each. Dates at 1970-01-01 are missing values and are never displayed.
- Required behaviours decided on 2026-12-09:
  - Dashboard leads with the negative comments to handle, then weekly KPIs with the change versus the previous week, a weekly average over about 12 weeks, and the grade distribution.
  - Animateur and masterclass pages show the trend over time; animateurs also show their recent sessions and their masterclasses on a fixed scale.
  - Masterclasses grouped by pôle use absolute grade colours, never min-max.
  - TechAway gives a one-click overview (level × TP) and says explicitly when the TechAway export is missing.
  - Rankings show the gap between the 30-day rank and the overall rank (computed client-side from the two existing rankings); the threshold badge follows the table type; the same table cannot be chosen on both sides.
  - Slack sends show a preview of the message and the target channel, and need an explicit confirmation.
  - No `alert()`; toasts and inline states instead. 404 never suggests reloading. The update date stays consistent with the import state. The active FR/EN filter is always visible.
  - Every chart has a tooltip, a clean empty state, an accessible alternative (table or summarising label) and respects reduced motion.
- Decisions on the validated mockups (2026-12-09):
  - Grade type: the animation grade (`Animator Grade`) is the grade shown everywhere, dashboard included. The content grade (`Content Grade`) appears only as the grade of a masterclass itself, for example on its own page and in masterclass lists. The backend thresholds stay as they are (the negative comments of the week are still selected on the content grade by the existing function).
  - Bars encode a grade by length on a fixed 1 to 5 scale, with marks at 3, 4 and 4.8.
  - Light theme only for now; tokens are organised by role so a dark mode stays possible later.
  - Text is set smaller than in the mockups (user feedback): 14 px body, 12 px floor.
  - Weekly KPIs compare the last two complete weeks (Monday to Sunday, Europe/Paris); the current week is partial.
- New read-only endpoints approved on 2026-12-09: weekly trend, grade distribution, animateur trend, masterclass trend, and `recent_sessions` in the animateur list.

## Brand Commitments

Follow the Liora brand (confirmed by the user, 2026-12-09). Public brand tokens observed on liora.io: ink navy `#1A1A33` (with `#2A2A52`, `#373771`), orange `#FF6745` / `#FB5A37`, warm grey `#E8E7E1`, light lavender `#DEDEFC` / `#F5F5FF`; headings in Work Sans, body in Inter; logo is a white "liora" wordmark with a cherub symbol (`liora-ex-datascientest-cherubin.svg`). No official press kit was found. Until the user confirms the official logo may be used internally, the app shows "liora" as text in Work Sans.

Grade colour rule (user decision, 2026-12-09): one colour scale for every grade in the product, readable with colour-vision deficiencies and anchored on the business thresholds (<= 3 negative, < 4.0 attention, >= 4.8 top). Orange means "à surveiller" and nothing else. A grade is always written as a number, never shown by colour alone.

Kept from the old frontend: the shared grade badge logic (number always visible), the "aucune donnée" and error pages' guidance, and the Christmas seasonal theme as an optional layer loaded only when enabled.

## Evidence on Hand

- Real Nexus masterclass exports (FR, EN) in `data/uploads/` locally, never committed (personal data: names, emails, comments).
- No TechAway export locally yet.
- No testimonials, metrics or claims beyond what the data computes. Never fabricate data in the UI.

## Product Principles

1. Attention first: what needs action this week comes before what is going well.
2. Every number carries its time window and its threshold.
3. Comments are the evidence: they must be readable, not decoration.
4. Actions with outside effects (Slack posts, shared login, data refresh) are previewed and confirmed.
5. Quiet by default: the tool is used weekly by a few people and should feel calm and precise.

## Accessibility & Inclusion

WCAG 2.2 AA required (contrast, visible focus, full keyboard use, reduced motion). Score colours must not rely on red/green hue alone.
