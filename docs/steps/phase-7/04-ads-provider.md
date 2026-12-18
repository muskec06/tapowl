# Phase 7 / 04 — Real ads provider

**Asks the user first:** AdMob account and app IDs. Real ad unit IDs are GitHub Secrets
(D-006) injected at build time; the repo holds only Google's public test IDs.

**Goal:** Rewarded and interstitial ads come from AdMob through kit Ads, with the
placement rules unchanged.

**Tasks**
- kit Ads AdMob provider: rewarded (always offered first), interstitial at level end
  only; rules kept from game.json: not before first_level, every_levels cap, none in the
  first minutes of the first session, none for players who bought remove_ads.
- Build: release builds read unit IDs from secrets; debug and CI builds use test IDs;
  a check fails the build when a release build would ship test IDs or vice versa.
- The monetization gate and the ad replay (kit bridge ads_replay) still pass.

**Done when:** android CI green with test IDs; secret wiring documented in RELEASE.md; pushed.

**Out of scope:** billing (05), signing (06).
