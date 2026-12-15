# Phase 2 — history

## Phase 2 — First game end to end

Game steps (02, 03, 04, 06, 08, 09) run as CLAUDE.md "Game step" on the game that
`tools/registry.py next` names.

| Step | Status | Commit |
| --- | --- | --- |
| [01-brief-rubric](../steps/phase-2/01-brief-rubric.md) | done | eda590c |
| [02-game-brief](../steps/phase-2/02-game-brief.md) | done | 5ed3752 |
| [03-game-greybox](../steps/phase-2/03-game-greybox.md) | done | 262c0ec |
| [04-game-content](../steps/phase-2/04-game-content.md) | done | 1752187 |
| [05-feel-checklist](../steps/phase-2/05-feel-checklist.md) | done | e131078 |
| [06-game-polish](../steps/phase-2/06-game-polish.md) | done | e2010e3 |
| [07-store-assets](../steps/phase-2/07-store-assets.md) | done | e36fe72 |
| [08-game-verified](../steps/phase-2/08-game-verified.md) | done | 864f9b7 |
| [09-game-demo](../steps/phase-2/09-game-demo.md) | done | 0697917 |
| [10-phase-3-plan](../steps/phase-2/10-phase-3-plan.md) | done | 09b9f0a |

## Older handoff notes

### 01-brief-rubric — done (eda590c)
- Has: tools/scaffold/design/brief.md (7 sections), docs/rubric.md (6 criteria, pass 22/30,
  min 3), tools/review.py (record, check, brief_hash), verify gate `brief` (brief stage),
  tools/stage.py (advance: stage gates recorded, next stage, game STATUS row, REGISTRY)
- Next step uses: newgame → write brief → reviewer subagent with rubric + brief only →
  `review.py <id> record '<json>'` → `stage.py <id> advance`
- Run: python3 tools/stage.py <id> advance
- Decision: D-029

### 05-feel-checklist — done (e131078)
- Has: docs/feel-checklist.md, tools/feel.py (shots → build/logs/feel/*.png + events.md,
  record, check, project_hash), gate `feel` in polish+; sort web_plan adds a menu shot
- Fixes found by the review: sort level pointer missed level start (now re-placed per
  frame), kit TapButton press tween ignored reduce motion (kit 0.9.1)
- Next step uses: feel.py tide-pools shots → reviewer agent (checklist + shots + events.md
  only) → feel.py tide-pools record '<json>'; tide-pools must take both fixes (kit_sync, level.gd)
- Decision: D-030; reviewer also gets events.md (sound/haptics cannot show in screenshots)

### 07-store-assets — done (e36fe72)
- Has: tools/scaffold/store/listing.json, tools/store.py (init, shots, check, jpeg_size,
  listing_problems), gate `store` for verified+; web_play.make_plan(phone=(w, h)) and the
  sort web_plan.gd `-- --phone WxH` (PLAN echoes "phone")
- Next step uses: store.py tide-pools init → write listing → shots (needs tide-pools
  tests/web_plan.gd updated from the template) → verify --stage → stage.py advance
- Run: python3 tools/store.py <id> check
- Decision: D-031; screenshots 1080x1920 JPEG q85 (sort sample: 4 shots, 0.26 MB)

### 08-game-verified — done (864f9b7)
- Has: tide-pools at stage demo; store/listing.json EN/TR, store/screenshots (4 JPEG,
  0.3 MB); tests/web_plan.gd synced with the template (--phone); all 13 gates pass
- Next step uses: web.yml publishes demo-stage games; web_play against the Pages URL
- Run: python3 tools/verify.py tide-pools --stage
- Open/issue: hook/meta reward (brief review) still open; web export 32.5 MB (wasm 32 MB)

### 09-game-demo — done (0697917)
- Has: web_play.py --url (play a published demo; page_url), README "Games" table with links;
  tide-pools demo live at https://muskec06.github.io/tapowl/tide-pools/ (index: sort · demo)
- Pages run 390x844: level 1 won in 7 moves, 3 stars, 0 console errors (result.png kept
  in the session scratchpad only, not in the repo)
- Run: python3 tools/web_play.py tide-pools --url https://muskec06.github.io/tapowl/tide-pools/
- Next step uses: phase-2/10 writes docs/steps/phase-3/ from PROJECT.md (Android)

### fix-touch-tap — done (a965378)
- Bug (user report): on phones a pool tap did nothing useful; Godot sends a touch and an
  emulated mouse click, the tube handled both and deselected itself. Fix: level.gd is_tap()
  ignores DEVICE_ID_EMULATION clicks (templates/sort and tide-pools)
- web_play taps are touches now; level.gd prints "TAPOWL won level N"; web_play.problems()
  fails a run whose plan has moves but no win (used by web_play, store and feel shots)
- Test: test_sort touch_play_wins_level_1; tide-pools feel re-reviewed 12/13. Decision: D-032
- CI: godot job installs Playwright; kit 0.9.2 runner prints "trace" (state hash) so the
  rules gate no longer passes a randomized game by chance (CI flake). tide-pools keeps kit 0.9.1

### 10-phase-3-plan — done (09b9f0a)
- Has: docs/steps/phase-3/01..08 (APK, emulator smoke, AAB, size, slim template build/use,
  game Android, phase-4 plan); Phase 2 table and notes in docs/history/phase-2.md
- Report: docs/reports/2026-12-14-phase-2-final.md
- Next step uses: tools/godot-version.json pins (range fetch as web, D-022); android.yml
- Open/issue: release signing needs GitHub Secrets from the user (Phase 7)
