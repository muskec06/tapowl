# Phase 7 — handoff history

### fix-demo-ads — done (eb9126a)
- Has: kit 0.9.8 Ads.demo_mode() (fake provider outside the editor): offer_rewarded gives
  the reward at once without a popup, on_level_end shows nothing; synced to all 4 games
- Why: the web demo asked "watch a short video?" and then showed none (user report)
- Next step uses: phase-7/04 replaces the fake provider, which ends demo mode on Android
- Decision: D-051; store builds keep opt-in rewarded video (D-008)


### 01-release-plan — done (0ea4349)
- Has: docs/RELEASE.md (candidate, who does what, GitHub Secrets names, rules);
  tools/stage.py release(id, root, confirmed, today) and `release --confirmed-by-user`
  (demo only, all gates must pass); patchwork STATUS "Needs the user" for accounts
- Next step uses: tools/export_android.py (gradle AAB build), tools/size.py, kit money
- Run: `python3 tools/stage.py patchwork todo --no-gates`
- Decision: D-052 first candidate patchwork (user); release only through the confirmed command
- Open/issue: Play Console / AdMob accounts not confirmed yet (04-08 wait; 02, 03 can run)

