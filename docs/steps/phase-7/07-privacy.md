# Phase 7 / 07 — Privacy policy and data safety

**Asks the user first:** the publisher name and contact shown in the policy, and the
final wording; legal text is the user's decision.

**Goal:** Every released game has a privacy policy URL and data safety answers that
match what the build actually does.

**Tasks**
- A privacy policy page per game on GitHub Pages (EN/TR), generated from a template and
  game.json (ads, consent, purchases, no own analytics server).
- docs/RELEASE.md: the data safety answers (what AdMob and Billing collect), checked
  against the plugins in tools/plugins.json.
- The store gate also checks that a release game has its privacy page.

**Done when:** pages live for the candidate; store gate updated; tests green; pushed.

**Done (2026-12-19):** tools/privacy.py (render, write, problems, DATA_SAFETY), pages in
build_site and linked from the index, store gate + CI check, RELEASE.md data safety table.
Publisher and contact chosen by the user; wording still open for the user's review.

**Out of scope:** store upload (08).
