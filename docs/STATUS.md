# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-0/06-web-demo
**Report counter:** 1 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-13-phase-0-interim.md
**Completed phases:** none

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | active |
| 1 | Kit and first template (sort puzzle) | pending |
| 2 | First game end to end | pending |
| 3 | Android (build, emulator, size) | pending |
| 4 | Asset pipeline (audio, generated art) | pending |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 0 — Foundation

| Step | Status | Commit |
| --- | --- | --- |
| [01-toolchain](steps/phase-0/01-toolchain.md) | done | 74a43a6 |
| [02-manifest-registry](steps/phase-0/02-manifest-registry.md) | done | f1d5206 |
| [03-scaffold](steps/phase-0/03-scaffold.md) | done | e25b864 |
| [04-rules-bot-harness](steps/phase-0/04-rules-bot-harness.md) | done | 9181467 |
| [05-gates-v0](steps/phase-0/05-gates-v0.md) | done | 123666a |
| [06-web-demo](steps/phase-0/06-web-demo.md) | pending | |
| [07-phase-1-plan](steps/phase-0/07-phase-1-plan.md) | pending | |

## Latest handoff notes

### 05-gates-v0 — done (123666a)
- Has: tools/verify.py (`verify(id, gates, root, record)`, `GATES`, `STAGE_GATES`), gates launch,
  rules, solvable, difficulty, i18n, size; templates/<name>/template.json manifest overrides;
  CI job "games" runs `verify.py <id> --stage` for `registry.py changed` ids
- Next step uses: `verify.py <id> --stage` before a web export; log in build/logs/verify-<id>.log
- Run: python3 tools/verify.py <id> [--only launch,size | --stage] [--record]
- Decision: D-021 cumulative stage→gates map; playtest.levels/difficulty in game.json
- Open/issue: games job is a no-op until a game exists; nightly full matrix (D-013) not built yet

### 04-rules-bot-harness — done (9181467)
- Has: kit/bridge/runner.gd (prints `PLAYTEST {json}`), kit/bridge/bots.gd (random, idle, greedy),
  tools/playtest.py (`run(id, bot, episodes, seed, level, max_steps, root)` → dict),
  rules contract in kit/README.md, implemented by templates/blank/project/rules/rules.gd
- Next step uses: `playtest.run(...)` for the rules/solvable gates; `godot.error_lines` for launch
- Run: python3 tools/playtest.py <id> --bot greedy --episodes 50
- Decision: D-020 rules contract (instance script, dict state, timeout = no win)

### 03-scaffold — done (e25b864)
- Has: tools/newgame.py (`create(id, title, template, theme, root)`), tools/scaffold/ (base files),
  templates/blank/ (rules.gd: `new(seed)`, `legal_actions()`, `apply(a)`, `is_won()`), kit/VERSION,
  tools/kit_sync.py (`sync(game_dir)` → change list)
- Next step uses: rules API above; run tests via `godot.run(["--script", <abs tests/x.gd>], project)`
- Run: python3 tools/newgame.py <id> --title T --template blank (no game committed yet)
- Decision: D-019 project layout; runtime script errors exit 0 → gates must check `error_lines`
- Open/issue: export presets parse (Web/Android) but are untested until templates (step 06)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
