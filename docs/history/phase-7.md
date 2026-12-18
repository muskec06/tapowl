# Phase 7 — handoff history

### fix-demo-ads — done (eb9126a)
- Has: kit 0.9.8 Ads.demo_mode() (fake provider outside the editor): offer_rewarded gives
  the reward at once without a popup, on_level_end shows nothing; synced to all 4 games
- Why: the web demo asked "watch a short video?" and then showed none (user report)
- Next step uses: phase-7/04 replaces the fake provider, which ends demo mode on Android
- Decision: D-051; store builds keep opt-in rewarded video (D-008)

