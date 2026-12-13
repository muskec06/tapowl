# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-0/04-rules-bot-harness
**Report counter:** 3 completed steps (interim report at 4; phase report at phase end)
**Last report:** none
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
| [04-rules-bot-harness](steps/phase-0/04-rules-bot-harness.md) | pending | |
| [05-gates-v0](steps/phase-0/05-gates-v0.md) | pending | |
| [06-web-demo](steps/phase-0/06-web-demo.md) | pending | |
| [07-phase-1-plan](steps/phase-0/07-phase-1-plan.md) | pending | |

## Latest handoff notes

### 03-scaffold — done (e25b864)
- Has: tools/newgame.py (`create(id, title, template, theme, root)`), tools/scaffold/ (base files),
  templates/blank/ (rules.gd: `new(seed)`, `legal_actions()`, `apply(a)`, `is_won()`), kit/VERSION,
  tools/kit_sync.py (`sync(game_dir)` → change list)
- Next step uses: rules API above; run tests via `godot.run(["--script", <abs tests/x.gd>], project)`
- Run: python3 tools/newgame.py <id> --title T --template blank (no game committed yet)
- Decision: D-019 project layout; runtime script errors exit 0 → gates must check `error_lines`
- Open/issue: export presets parse (Web/Android) but are untested until templates (step 06)

### 02-manifest-registry — done (f1d5206)
- Has: tools/manifest.py (`load(path)`, `validate(data, path, folder_id)`, `ManifestError.errors`,
  STAGES/TEMPLATES/GATES), tools/registry.py (`build`, `pick_next`, `changed_ids`),
  fixture tools/fixtures/manifests/valid-game/game.json (copy it as the scaffold base)
- Next step uses: game.json v1 fields per manifest.py docstring; `registry.py build` after scaffold
- Run: python3 tools/registry.py next && python3 -m unittest discover -s tools -q
- Decision: D-018 game.json v1 (state active|partial|paused; gates in manifest; `next` prints id,
  `idea:<file>` or `none`)

### 01-toolchain — done (74a43a6)
- Has: tools/godot-version.json (pin 4.8-stable + sha512), tools/setup_godot.sh
  (`--templates` installs export templates; cache `$TAPOWL_CACHE`, default ~/.cache/tapowl),
  tools/godot.py (`run(args, project, timeout, log)`, `binary_path()`, `error_lines()`)
- Next step uses: `godot.run([...], project=dir)` → (exit_code, log); exit 124 = timeout
- Run: tools/setup_godot.sh && python3 -m unittest discover -s tools -q
- Decision: D-017 Godot 4.8-stable pinned (D-015); upgrade only as an explicit step
- Open/issue: `--templates` path written but not exercised (out of scope until web export)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
