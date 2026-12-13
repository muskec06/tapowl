# Phase 1 / 06 — Kit: fake ads, purchases, analytics, consent; monetization gate

**Goal:** Games call monetization only through kit interfaces, backed by fake providers (D-008).

**Tasks**
- Interfaces: Ads (rewarded, interstitial), Iap (products, buy, restore), Analytics
  (event, level_start/end), Consent (status, request); provider chosen at boot,
  fake providers by default (instant success, configurable failure for tests).
- Placement rules from game.json monetization: rewarded only on opt-in, interstitial not
  before `first_level`, every `every_levels`, never for payers, not in the first minutes.
- Fake rewarded flow in blank: "hint" button offers a rewarded video.
- monetization gate: static scan that game code calls ads/iap only via kit interfaces,
  plus a headless run that replays a level sequence and checks placement rules.

**Done when:** tests green; gate fails on a direct provider call and on an early
interstitial in tests; pushed.

**Out of scope:** real AdMob/Play Billing (Phase 7), store setup, prices UI polish.
