# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-5/09c-merge-content
**Report counter:** 3 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-16-phase-5-interim-3.md
**Completed phases:** 0, 1, 2, 3, 4 (tables in docs/history/phase-0.md … phase-4.md; 4/06 open)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | done |
| 3 | Android (build, emulator, size) | done |
| 4 | Asset pipeline (audio, generated art) | done |
| 5 | More templates (block, merge) | active |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 5 — More templates (block, merge)

Steps 08 and 09 are game steps (one stage per session; split into NNa.. as needed); theme
proposals go to the user first. Carried over: phase-4/06-external-providers waits on the
user (external/paid services) and runs when the user decides.

| Step | Status | Commit |
| --- | --- | --- |
| [01-template-contract](steps/phase-5/01-template-contract.md) | done | 18bc766 |
| [02-block-rules-solver](steps/phase-5/02-block-rules-solver.md) | done | 785e95c |
| [03-block-generator](steps/phase-5/03-block-generator.md) | done | e4d586c |
| [04-block-scenes](steps/phase-5/04-block-scenes.md) | done | c58717e |
| [05-merge-rules-solver](steps/phase-5/05-merge-rules-solver.md) | done | b7d0275 |
| [06-merge-generator](steps/phase-5/06-merge-generator.md) | done | a54762d |
| [07-merge-scenes](steps/phase-5/07-merge-scenes.md) | done | f1a1c32 |
| [08a-block-brief](steps/phase-5/08a-block-brief.md) | done | e43909c |
| [08b-block-greybox](steps/phase-5/08b-block-greybox.md) | done | cf89bd9 |
| [08c-block-content](steps/phase-5/08c-block-content.md) | done | 809980e |
| [08d-block-polish](steps/phase-5/08d-block-polish.md) | done | 7fcd43c |
| [08e-block-verified](steps/phase-5/08e-block-verified.md) | done | 2bd8949 |
| [08f-block-demo](steps/phase-5/08f-block-demo.md) | done | 26ce6b6 |
| [09a-merge-brief](steps/phase-5/09a-merge-brief.md) | done | f485e82 |
| [09b-merge-greybox](steps/phase-5/09b-merge-greybox.md) | done | ab85e28 |
| [09c-merge-content](steps/phase-5/09c-merge-content.md) | pending |  |
| [09d-merge-polish](steps/phase-5/09d-merge-polish.md) | pending |  |
| [09e-merge-verified](steps/phase-5/09e-merge-verified.md) | pending |  |
| [09f-merge-demo](steps/phase-5/09f-merge-demo.md) | pending |  |
| [10-phase-6-plan](steps/phase-5/10-phase-6-plan.md) | pending | |

## Latest handoff notes

### 09b-merge-greybox — done (ab85e28)
- Has: games/seed-garden at stage content; no code change (template rules match the brief)
- Next step uses: level.gd intro line (as patchwork intro_key), menu meta view (as patchwork menu.gd)
- Run: `python3 tools/levels.py seed-garden --dump 30`
- Open/issue: goals reach stage 5 only; stages 6-9 are a bonus beyond the goal

### 09a-merge-brief — done (f485e82)
- Has: games/seed-garden (merge, kit 0.9.7), design/brief.md + review.json (24/30), stage greybox
- Next step uses: games/seed-garden/STATUS.md review notes; tools/levels.py seed-garden --dump 30
- Run: `python3 tools/stage.py seed-garden advance`
- Decision: theme Seed Garden, hand-written SVG art (user); step 09 split into 09a..09f
- Open/issue: stages 8-9 may be unreachable with the curve (max 7 merges): check in greybox

### 08f-block-demo — done (26ce6b6)
- Has: patchwork Pages demo (web_play --url won level 1) and Android CI green (APK/AAB,
  emulator level 1 won); no code change in this step
- Next step uses: 09-merge-game: theme proposals to the user first, then 09a..09f as in 08
- Run: `python3 tools/web_play.py patchwork --url https://muskec06.github.io/tapowl/patchwork/`
- Open/issue: Google API key is a network secret of the cloud environment (host
  generativelanguage.googleapis.com, injected by the proxy; never in the repo); tested
  2026-12-17: text and image generation work; provider tool is phase-4/06; CI godot 13/20 min

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
