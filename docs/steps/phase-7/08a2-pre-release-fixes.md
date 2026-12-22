# Phase 7 / 08a2 — Pre-release fixes (no account needed)

**Goal:** The problems found in the project review of 2026-12-22 that would hurt the
closed test are fixed.

**Tasks**
- Ads never hold a level end; rewarded offers show loading, Cancel and a "no video" note.
- Settings show the Play price before the first purchase, never a wrong currency.
- A Licenses screen with the notices of the font, the plugins and the engine.
- The order of stage release, store build and closed test is consistent (RELEASE.md).
- ci verifies games whose changes were in a cancelled run.

**Done when:** kit tests cover each fix; feel reviews renewed; CI green; pushed.

**Out of scope:** any console action (08b); a real ad or purchase on a device.
