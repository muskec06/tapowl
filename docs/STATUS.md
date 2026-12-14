# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-1/03-kit-feel
**Report counter:** 2 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-13-phase-0-final.md
**Completed phases:** 0 (table in docs/history/phase-0.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | active |
| 2 | First game end to end | pending |
| 3 | Android (build, emulator, size) | pending |
| 4 | Asset pipeline (audio, generated art) | pending |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 1 — Kit and first template

| Step | Status | Commit |
| --- | --- | --- |
| [01-kit-flow-save](steps/phase-1/01-kit-flow-save.md) | done | 5e74025 |
| [02-kit-ui-theme](steps/phase-1/02-kit-ui-theme.md) | done | aa39746 |
| [03-kit-feel](steps/phase-1/03-kit-feel.md) | pending | |
| [04-kit-audio](steps/phase-1/04-kit-audio.md) | pending | |
| [05-kit-i18n](steps/phase-1/05-kit-i18n.md) | pending | |
| [06-kit-monetization](steps/phase-1/06-kit-monetization.md) | pending | |
| [07-sort-rules-solver](steps/phase-1/07-sort-rules-solver.md) | pending | |
| [08-sort-generator](steps/phase-1/08-sort-generator.md) | pending | |
| [09-sort-scenes](steps/phase-1/09-sort-scenes.md) | pending | |
| [10-gates-ui](steps/phase-1/10-gates-ui.md) | pending | |
| [11-phase-2-plan](steps/phase-1/11-phase-2-plan.md) | pending | |

## Latest handoff notes

### 02-kit-ui-theme — done (aa39746)
- Has: kit/ui/ui.gd (UI: `px`, `min_touch`, `font_size()`, `color()`, `button()`, `popup()`,
  `toast()`, `screen_root()`), kit/ui/safe_area.gd, kit/ui/tap_button.gd, kit/ui/palette.json,
  templates/blank/project/ui/palette.json; blank screens use UI; kit 0.3.0
- Next step uses: TapButton tween is the only motion so far; feel presets go in kit/feel
- Run: python3 tools/shot.py <id> (after export_web) to check screens by eye
- Decision: D-024 sizes in CSS px at a 390-wide reference phone; palette as data per game
- Open/issue: default Godot font only; a licensed font comes with Phase 4 assets

### 01-kit-flow-save — done (5e74025)
- Has: kit/save/save.gd (Save), kit/flow/flow.gd (Flow), kit/flow/boot.tscn (main scene),
  kit/autoloads.json + kit_sync `ensure_autoloads()`, kit/tests/ (run by tools/test_kit.py),
  blank screens menu/level/result; kit 0.2.0
- Next step uses: screens built in code under templates/blank/project/scenes/; theme goes in kit/ui
- Run: python3 -m unittest discover -s tools -q (with TAPOWL_REQUIRE_GODOT=1 for kit tests)
- Decision: D-023 kit autoloads via autoloads.json; launch gate = --fixed-fps 60, 120 frames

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

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
