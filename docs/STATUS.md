# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-2/10-phase-3-plan
**Report counter:** 1 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-14-phase-2-interim-2.md
**Completed phases:** 0, 1 (tables in docs/history/phase-0.md, phase-1.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | active |
| 3 | Android (build, emulator, size) | pending |
| 4 | Asset pipeline (audio, generated art) | pending |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 2 — First game end to end

Game steps (02, 03, 04, 06, 08, 09) run as CLAUDE.md "Game step" on the game that
`tools/registry.py next` names.

| Step | Status | Commit |
| --- | --- | --- |
| [01-brief-rubric](steps/phase-2/01-brief-rubric.md) | done | eda590c |
| [02-game-brief](steps/phase-2/02-game-brief.md) | done | 5ed3752 |
| [03-game-greybox](steps/phase-2/03-game-greybox.md) | done | 262c0ec |
| [04-game-content](steps/phase-2/04-game-content.md) | done | 1752187 |
| [05-feel-checklist](steps/phase-2/05-feel-checklist.md) | done | e131078 |
| [06-game-polish](steps/phase-2/06-game-polish.md) | done | e2010e3 |
| [07-store-assets](steps/phase-2/07-store-assets.md) | done | e36fe72 |
| [08-game-verified](steps/phase-2/08-game-verified.md) | done | 864f9b7 |
| [09-game-demo](steps/phase-2/09-game-demo.md) | done | 0697917 |
| [10-phase-3-plan](steps/phase-2/10-phase-3-plan.md) | pending | |

## Latest handoff notes

### fix-touch-tap — done (a965378)
- Bug (user report): on phones a pool tap did nothing useful; Godot sends a touch and an
  emulated mouse click, the tube handled both and deselected itself. Fix: level.gd is_tap()
  ignores DEVICE_ID_EMULATION clicks (templates/sort and tide-pools)
- web_play taps are touches now; level.gd prints "TAPOWL won level N"; web_play.problems()
  fails a run whose plan has moves but no win (used by web_play, store and feel shots)
- Test: test_sort touch_play_wins_level_1; tide-pools feel re-reviewed 12/13. Decision: D-032
- CI: godot job installs Playwright; kit 0.9.2 runner prints "trace" (state hash) so the
  rules gate no longer passes a randomized game by chance (CI flake). tide-pools keeps kit 0.9.1

### 09-game-demo — done (0697917)
- Has: web_play.py --url (play a published demo; page_url), README "Games" table with links;
  tide-pools demo live at https://muskec06.github.io/tapowl/tide-pools/ (index: sort · demo)
- Pages run 390x844: level 1 won in 7 moves, 3 stars, 0 console errors (result.png kept
  in the session scratchpad only, not in the repo)
- Run: python3 tools/web_play.py tide-pools --url https://muskec06.github.io/tapowl/tide-pools/
- Next step uses: phase-2/10 writes docs/steps/phase-3/ from PROJECT.md (Android)

### 08-game-verified — done (864f9b7)
- Has: tide-pools at stage demo; store/listing.json EN/TR, store/screenshots (4 JPEG,
  0.3 MB); tests/web_plan.gd synced with the template (--phone); all 13 gates pass
- Next step uses: web.yml publishes demo-stage games; web_play against the Pages URL
- Run: python3 tools/verify.py tide-pools --stage
- Open/issue: hook/meta reward (brief review) still open; web export 32.5 MB (wasm 32 MB)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
