# Phase 7 / 01 — Release plan and candidate

**Asks the user first:** which demo game goes to the stores first (D-010: release is the
user's decision), and which accounts exist (Google Play Console, AdMob).

**Goal:** One written release checklist and one chosen candidate, so the later steps
know what they build for.

**Tasks**
- docs/RELEASE.md (at most 60 lines): the path demo → release (providers, consent,
  signing, privacy, closed test), what lives in GitHub Secrets (never in the repo,
  D-006), what the user does by hand in the consoles, and the order of the steps.
- Ask the user for the candidate game and record it in docs/RELEASE.md and the game's
  STATUS.md ("Needs the user" lines for every account task).
- tools/stage.py: `release` stays manual; add `stage.py <id> release --confirmed-by-user`
  that only works from demo with all 14 gates passing and writes the date.

**Done when:** RELEASE.md exists; candidate recorded; tool tests green; pushed.

**Out of scope:** plugins, providers, keys (later steps).
