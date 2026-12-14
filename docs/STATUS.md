# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-2/08-game-verified
**Report counter:** 3 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-14-phase-2-interim.md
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
| [08-game-verified](steps/phase-2/08-game-verified.md) | pending | |
| [09-game-demo](steps/phase-2/09-game-demo.md) | pending | |
| [10-phase-3-plan](steps/phase-2/10-phase-3-plan.md) | pending | |

## Latest handoff notes

### 07-store-assets — done (e36fe72)
- Has: tools/scaffold/store/listing.json, tools/store.py (init, shots, check, jpeg_size,
  listing_problems), gate `store` for verified+; web_play.make_plan(phone=(w, h)) and the
  sort web_plan.gd `-- --phone WxH` (PLAN echoes "phone")
- Next step uses: store.py tide-pools init → write listing → shots (needs tide-pools
  tests/web_plan.gd updated from the template) → verify --stage → stage.py advance
- Run: python3 tools/store.py <id> check
- Decision: D-031; screenshots 1080x1920 JPEG q85 (sort sample: 4 shots, 0.26 MB)

### 05-feel-checklist — done (e131078)
- Has: docs/feel-checklist.md, tools/feel.py (shots → build/logs/feel/*.png + events.md,
  record, check, project_hash), gate `feel` in polish+; sort web_plan adds a menu shot
- Fixes found by the review: sort level pointer missed level start (now re-placed per
  frame), kit TapButton press tween ignored reduce motion (kit 0.9.1)
- Next step uses: feel.py tide-pools shots → reviewer agent (checklist + shots + events.md
  only) → feel.py tide-pools record '<json>'; tide-pools must take both fixes (kit_sync, level.gd)
- Decision: D-030; reviewer also gets events.md (sound/haptics cannot show in screenshots)

### 01-brief-rubric — done (eda590c)
- Has: tools/scaffold/design/brief.md (7 sections), docs/rubric.md (6 criteria, pass 22/30,
  min 3), tools/review.py (record, check, brief_hash), verify gate `brief` (brief stage),
  tools/stage.py (advance: stage gates recorded, next stage, game STATUS row, REGISTRY)
- Next step uses: newgame → write brief → reviewer subagent with rubric + brief only →
  `review.py <id> record '<json>'` → `stage.py <id> advance`
- Run: python3 tools/stage.py <id> advance
- Decision: D-029

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
