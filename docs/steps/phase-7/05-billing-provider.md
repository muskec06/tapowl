# Phase 7 / 05 — Real billing provider

**Asks the user first:** Play Console product setup (remove_ads, prices) and license
testers; prices come from game.json and the user.

**Goal:** remove_ads is bought and restored through Google Play Billing via kit Iap.

**Tasks**
- kit Iap Play Billing provider: query products, buy, acknowledge, restore on start;
  owned remove_ads disables interstitials (rewarded stays, PROJECT.md §8).
- Fake provider stays for web and CI; a scripted fake covers pending, cancelled and
  already-owned purchases in kit tests.
- The game's settings get "Restore purchases"; EN/TR keys.

**Done when:** kit tests and android CI green; pushed. A real purchase is tested by the
user with a license tester account (noted in the handoff).

**Out of scope:** consumables and bundles (Phase 8 tuning), signing (06).
