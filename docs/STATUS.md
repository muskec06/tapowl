# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-4/08-phase-5-plan (06 waits on the user: external/paid providers)
**Report counter:** 3 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-15-phase-4-interim.md
**Completed phases:** 0, 1, 2, 3 (tables in docs/history/phase-0.md … phase-3.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | done |
| 3 | Android (build, emulator, size) | done |
| 4 | Asset pipeline (audio, generated art) | active |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 4 — Asset pipeline

Step 06 needs the user's decision (external services, cost, license); without it, mark it
"waiting on user" and continue with 07 on the offline providers. Step 07 is a game step.

| Step | Status | Commit |
| --- | --- | --- |
| [01-asset-manifest-gate](steps/phase-4/01-asset-manifest-gate.md) | done | fe2bd3a |
| [02-provider-interface](steps/phase-4/02-provider-interface.md) | done | 1eb2009 |
| [03-audio-pipeline](steps/phase-4/03-audio-pipeline.md) | done | 1b43a40 |
| [04a-art-rules-export-filter](steps/phase-4/04a-art-rules-export-filter.md) | done | b8f3100 |
| [04b-style-sheet](steps/phase-4/04b-style-sheet.md) | done | eee76d5 |
| [05-licensed-font](steps/phase-4/05-licensed-font.md) | done | 51ae313 |
| [06-external-providers](steps/phase-4/06-external-providers.md) | waiting on user | |
| [07-game-assets](steps/phase-4/07-game-assets.md) | done | 4f58380 |
| [08-phase-5-plan](steps/phase-4/08-phase-5-plan.md) | pending | |

## Latest handoff notes

### 07-game-assets — done (4f58380)
- Has: kit 0.9.6 Feel.drift(node, offset, time) / Feel.breathe(node, amount, time) (looping
  idle tweens, null under reduce motion); tide-pools OGG sfx + audio/sounds.json, idle life
- Next step uses: games/tide-pools/STATUS.md (sizes, feel 13/13), docs/history/phase-4.md
- Run: python3 tools/verify.py tide-pools (14/14)
- Decision: 06-external-providers waits on the user (external/paid service choice)
- Open/issue: android nightly cron still unconfirmed; GDScript-set colors not style-checked

### 05-licensed-font — done (51ae313)
- Has: kit 0.9.5 kit/ui/fonts (nunito.ttf: Nunito 700 subset 30 KB, OFL.txt, fonts.json,
  .import); UI.load_font() → theme default + ThemeDB.fallback_font; tools/font.py (build,
  cmap, missing, check_project); gate_i18n fails on glyphs the kit font lacks
- Next step uses: font.cmap(path), font.missing(texts, points), kit/ui/fonts/fonts.json
- Run: python3 tools/font.py check [<id>] | build <source.ttf> (fonttools 4.55.3, dev only)
- Decision: D-045. tide-pools hint text lost "→" (not in Nunito); web download +20 KB
- Open/issue: source fetched from google/fonts main (sha256 pinned in fonts.json)

### 04b-style-sheet — done (eee76d5)
- Has: tools/style.py (load, check, off_palette, resolve, contrast, luminance; verify uses
  them); assets.check runs style checks (required from polish); asset_add rejects
  off-palette SVGs; scaffold design/style.json; templates/sort template.json "style"
- tide-pools: design/style.json (11 art colors, 3 contrast pairs), 16 SVGs pass
- Run: python3 tools/style.py <id>
- Decision: D-044. Open/issue: colors set in GDScript (BEACH_TINTS, modulate) are not
  checked, only SVG files

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
