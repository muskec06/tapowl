# Phase 7 / 08b — Closed test

**Asks the user first:** every console action (app creation, listing, content rating,
testers); publishing to a store track is the user's decision and is never automatic.

**Goal:** The candidate is in a Play closed test track with its listing and screenshots.

**Tasks**
- With the user: create the app in Play Console and fill it from store/console.md
  (08a); fill the listing from
  store/listing.json and store/screenshots, content rating, data safety from 07.
- Optional with the user's approval: release.yml uploads the signed AAB to the closed
  track through the Play Developer API (service account JSON as a GitHub Secret).
- Record in the game's STATUS.md: track, version, testers count, review result.

**Done when:** the user confirms the build is available to testers; STATUS updated; pushed.

**Out of scope:** production rollout (the user's decision after the closed test).
