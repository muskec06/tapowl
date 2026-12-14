# Phase 0 — history

## Phase 0 — Foundation

| Step | Status | Commit |
| --- | --- | --- |
| [01-toolchain](../steps/phase-0/01-toolchain.md) | done | 74a43a6 |
| [02-manifest-registry](../steps/phase-0/02-manifest-registry.md) | done | f1d5206 |
| [03-scaffold](../steps/phase-0/03-scaffold.md) | done | e25b864 |
| [04-rules-bot-harness](../steps/phase-0/04-rules-bot-harness.md) | done | 9181467 |
| [05-gates-v0](../steps/phase-0/05-gates-v0.md) | done | 123666a |
| [06-web-demo](../steps/phase-0/06-web-demo.md) | done | ef413fd, 5aef93c |
| [07-phase-1-plan](../steps/phase-0/07-phase-1-plan.md) | done | ca15779 |

## Older handoff notes

### bootstrap — done
- Has: CLAUDE.md, docs/ (PROJECT, DECISIONS, SCHEDULED, steps/phase-0), tools/progress.py
  (+ test), .github/workflows/ci.yml, empty games/, ideas/, kit/, templates/
- Next step uses: tools/ for new Python tools; CI job "tools" to extend
- Run: python3 tools/progress.py
- Open/issue: Godot is not installed yet; version is pinned in step 01

### 01-toolchain — done (74a43a6)
- Has: tools/godot-version.json (pin 4.8-stable + sha512), tools/setup_godot.sh
  (`--templates` installs export templates; cache `$TAPOWL_CACHE`, default ~/.cache/tapowl),
  tools/godot.py (`run(args, project, timeout, log)`, `binary_path()`, `error_lines()`)
- Next step uses: `godot.run([...], project=dir)` → (exit_code, log); exit 124 = timeout
- Run: tools/setup_godot.sh && python3 -m unittest discover -s tools -q
- Decision: D-017 Godot 4.8-stable pinned (D-015); upgrade only as an explicit step
- Open/issue: `--templates` path written but not exercised (out of scope until web export)

### 02-manifest-registry — done (f1d5206)
- Has: tools/manifest.py (`load(path)`, `validate(data, path, folder_id)`, `ManifestError.errors`,
  STAGES/TEMPLATES/GATES), tools/registry.py (`build`, `pick_next`, `changed_ids`),
  fixture tools/fixtures/manifests/valid-game/game.json (copy it as the scaffold base)
- Next step uses: game.json v1 fields per manifest.py docstring; `registry.py build` after scaffold
- Run: python3 tools/registry.py next && python3 -m unittest discover -s tools -q
- Decision: D-018 game.json v1 (state active|partial|paused; gates in manifest; `next` prints id,
  `idea:<file>` or `none`)

### 03-scaffold — done (e25b864)
- Has: tools/newgame.py (`create(id, title, template, theme, root)`), tools/scaffold/ (base files),
  templates/blank/ (rules.gd: `new(seed)`, `legal_actions()`, `apply(a)`, `is_won()`), kit/VERSION,
  tools/kit_sync.py (`sync(game_dir)` → change list)
- Next step uses: rules API above; run tests via `godot.run(["--script", <abs tests/x.gd>], project)`
- Run: python3 tools/newgame.py <id> --title T --template blank (no game committed yet)
- Decision: D-019 project layout; runtime script errors exit 0 → gates must check `error_lines`
- Open/issue: export presets parse (Web/Android) but are untested until templates (step 06)

### 04-rules-bot-harness — done (9181467)
- Has: kit/bridge/runner.gd (prints `PLAYTEST {json}`), kit/bridge/bots.gd (random, idle, greedy),
  tools/playtest.py (`run(id, bot, episodes, seed, level, max_steps, root)` → dict),
  rules contract in kit/README.md, implemented by templates/blank/project/rules/rules.gd
- Next step uses: `playtest.run(...)` for the rules/solvable gates; `godot.error_lines` for launch
- Run: python3 tools/playtest.py <id> --bot greedy --episodes 50
- Decision: D-020 rules contract (instance script, dict state, timeout = no win)

### 05-gates-v0 — done (123666a)
- Has: tools/verify.py (`verify(id, gates, root, record)`, `GATES`, `STAGE_GATES`), gates launch,
  rules, solvable, difficulty, i18n, size; templates/<name>/template.json manifest overrides;
  CI job "games" runs `verify.py <id> --stage` for `registry.py changed` ids
- Next step uses: `verify.py <id> --stage` before a web export; log in build/logs/verify-<id>.log
- Run: python3 tools/verify.py <id> [--only launch,size | --stage] [--record]
- Decision: D-021 cumulative stage→gates map; playtest.levels/difficulty in game.json
- Open/issue: games job is a no-op until a game exists; nightly full matrix (D-013) not built yet



### 07-phase-1-plan — done (ca15779)
- Has: docs/steps/phase-1/01..11 (kit flow/save, ui, feel, audio, i18n, monetization, sort
  rules+solver, generator, scenes, UI gates, phase 2 plan); Phase 0 table in docs/history/phase-0.md
- Next step uses: kit/ modules as autoloads registered by tools/scaffold; bump kit/VERSION
- Run: python3 tools/progress.py
- Open/issue: none; Pages live at https://muskec06.github.io/tapowl/ (first deploys failed
  right after enabling, then succeeded on retry)

### 07-phase-1-plan — done (ca15779)
- Has: docs/steps/phase-1/01..11 (kit flow/save, ui, feel, audio, i18n, monetization, sort
  rules+solver, generator, scenes, UI gates, phase 2 plan); Phase 0 table in docs/history/phase-0.md
- Next step uses: kit/ modules as autoloads registered by tools/scaffold; bump kit/VERSION
- Run: python3 tools/progress.py
- Open/issue: none; Pages live at https://muskec06.github.io/tapowl/ (first deploys failed
  right after enabling, then succeeded on retry)

### 06-web-demo — done (ef413fd, 5aef93c)
- Has: tools/export_web.py (`export(id, out, root)` → size report, `build_site(dir, fixture)`),
  tools/shot.py (`shot(export_dir, png)` → {started, errors}), tools/remote_zip.py,
  setup_godot.sh --web, .github/workflows/web.yml (build green; deploy needs Pages)
- Next step uses: blank web export is 30.9 MB (wasm 30.5 MB): slim templates matter later
- Run: tools/setup_godot.sh --web && python3 tools/export_web.py <id> && python3 tools/shot.py <id>
- Decision: D-022 web template by range request, sha512 pinned on first fetch
- Open/issue: USER must set Settings → Pages → Source = "GitHub Actions"; until then the
  web workflow's deploy job fails (404)
