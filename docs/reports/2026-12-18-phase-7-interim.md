# Report — phase-7 interim (2026-12-18)

## Summary
Phase 7 has a release plan and the first store candidate (patchwork). Its Android
builds now carry pinned AdMob (with UMP) and Play Billing plugins while every game still
runs the fake providers; CI and the emulator smoke are green.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 01-release-plan | docs/RELEASE.md, `stage.py release --confirmed-by-user` | 0ea4349 |
| 02a-android-plugins-pin | tools/plugins.json (sha512), plugins.py check/fetch/plan | 5a4ca22 |
| 02b-android-plugins-build | plugins in candidates' gradle APK/AAB, `stage.py candidate` | 7892c3b |
| 02c-plugin-size | android_download budget 25 MB, patchwork size recorded | add0a74 |

## Numbers
- Steps: 4/11 done in phase 7
- Tool tests: 195 (29 skipped without Godot/Android locally), CI: green
- Games: 3 demo (patchwork, seed-garden, tide-pools), 1 content (spice-bazaar)
- Export size: patchwork Play download 20.6/21.7 MB (arm64/v7) with plugins; others 11.9–13.1 MB

## Decisions taken
- D-052 patchwork is the first candidate; release only with the user's confirmation
- D-053 AdMob plugin v5.1.0 and Play Billing 3.3.0 (MIT), pinned, never committed
- D-054 plugins only for candidates, export copy only, AdMob public test app ID
- D-055 android_download budget 25 MB (user approval)

## Problems and risks
- The AdMob sample scene clashed with the kit's Consent class; it is left out and a
  headless .pck test now catches such clashes.

## Needs the user
- Play Console and AdMob accounts (steps 04–08); phase-4/06 stays on hold.

## Next
- phase-7/03-consent (UMP consent flow behind the kit interface; no account needed)
