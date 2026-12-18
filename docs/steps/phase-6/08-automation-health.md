# Phase 6 / 08 — Automation health

**Goal:** A glance shows whether automation is working, without the user's computer.

**Tasks**
- tools/health.py: from git log and the GitHub API (gh, read-only) report the last
  advance and scout commits, games advanced in the last 7 days, the last nightly Android
  run and its result, red CI on main, ideas left in the queue; exit 1 when advance has
  not pushed for 3 days or main is red.
- Android nightly builds only games at stage verified or later (PROJECT.md section 9);
  confirm the schedule has fired, fix it if not.
- The advance prompt runs health.py first and stops with a STATUS note when main is red.
- Tests with fake git/API data.

**Done when:** tool tests green; health.py on the real repo shows the scheduled runs; pushed.

**Out of scope:** dashboards, notifications.
