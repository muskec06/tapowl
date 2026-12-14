# Tide Pools (tide-pools) — status

Template: sort. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | done |
| content | done |
| polish | done |
| verified | done |
| demo | done |

## Latest handoff notes

### demo — done (0697917)
- Link: https://muskec06.github.io/tapowl/tide-pools/ (site index lists it as sort · demo)
- Pages run at 390x844 (web_play --url): level 1 solved in 7 moves, 3 stars, no console errors
- Export: web 32.5 MB (wasm 32.0 MB, pck 0.15 MB); store screenshots 0.3 MB
- Next: release only on the user's decision (stage.py never advances demo → release)
- Open/issue: hook/meta reward (beach collection) from the brief review; idle life not seen
  by the feel reviewer; kit_sync uid churn; wasm size is the engine (Phase 3 size work)

### verified — done (864f9b7)
- Has: store/listing.json EN/TR (from the brief; free-to-play terms match level.gd: 3 undos,
  rewarded hint/undo/gate, interstitial from level 5), store/screenshots 4x1080x1920 (0.3 MB)
- tests/web_plan.gd synced with the template (--phone WxH for store shots)
- Export: web 32.5 MB total (wasm 32.0 MB, pck 0.15 MB); committed game files 0.45 MB
- Next step uses: demo: tools/publish web demo of games at stage demo
- Run: python3 tools/store.py tide-pools check; python3 tools/stage.py tide-pools advance
- Open/issue: hook/meta reward from the brief review still open; uid churn after kit_sync

## Tried and dropped
