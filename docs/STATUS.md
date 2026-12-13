# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-1/01-kit-flow-save
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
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
| [01-kit-flow-save](steps/phase-1/01-kit-flow-save.md) | pending | |
| [02-kit-ui-theme](steps/phase-1/02-kit-ui-theme.md) | pending | |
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

### 07-phase-1-plan — done (ca15779)
- Has: docs/steps/phase-1/01..11 (kit flow/save, ui, feel, audio, i18n, monetization, sort
  rules+solver, generator, scenes, UI gates, phase 2 plan); Phase 0 table in docs/history/phase-0.md
- Next step uses: kit/ modules as autoloads registered by tools/scaffold; bump kit/VERSION
- Run: python3 tools/progress.py
- Open/issue: Pages deploy fails fast ("Deployment failed, try again later") after Pages was
  enabled; user to confirm Settings → Pages → Source = GitHub Actions

### 06-web-demo — done (ef413fd, 5aef93c)
- Has: tools/export_web.py (`export(id, out, root)` → size report, `build_site(dir, fixture)`),
  tools/shot.py (`shot(export_dir, png)` → {started, errors}), tools/remote_zip.py,
  setup_godot.sh --web, .github/workflows/web.yml (build green; deploy needs Pages)
- Next step uses: blank web export is 30.9 MB (wasm 30.5 MB): slim templates matter later
- Run: tools/setup_godot.sh --web && python3 tools/export_web.py <id> && python3 tools/shot.py <id>
- Decision: D-022 web template by range request, sha512 pinned on first fetch
- Open/issue: USER must set Settings → Pages → Source = "GitHub Actions"; until then the
  web workflow's deploy job fails (404)

### 05-gates-v0 — done (123666a)
- Has: tools/verify.py (`verify(id, gates, root, record)`, `GATES`, `STAGE_GATES`), gates launch,
  rules, solvable, difficulty, i18n, size; templates/<name>/template.json manifest overrides;
  CI job "games" runs `verify.py <id> --stage` for `registry.py changed` ids
- Next step uses: `verify.py <id> --stage` before a web export; log in build/logs/verify-<id>.log
- Run: python3 tools/verify.py <id> [--only launch,size | --stage] [--record]
- Decision: D-021 cumulative stage→gates map; playtest.levels/difficulty in game.json
- Open/issue: games job is a no-op until a game exists; nightly full matrix (D-013) not built yet

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
