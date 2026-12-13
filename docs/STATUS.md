# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-0/01-toolchain
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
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
| [01-toolchain](steps/phase-0/01-toolchain.md) | pending | |
| [02-manifest-registry](steps/phase-0/02-manifest-registry.md) | pending | |
| [03-scaffold](steps/phase-0/03-scaffold.md) | pending | |
| [04-rules-bot-harness](steps/phase-0/04-rules-bot-harness.md) | pending | |
| [05-gates-v0](steps/phase-0/05-gates-v0.md) | pending | |
| [06-web-demo](steps/phase-0/06-web-demo.md) | pending | |
| [07-phase-1-plan](steps/phase-0/07-phase-1-plan.md) | pending | |

## Latest handoff notes

### bootstrap — done
- Has: CLAUDE.md, docs/ (PROJECT, DECISIONS, SCHEDULED, steps/phase-0), tools/progress.py
  (+ test), .github/workflows/ci.yml, empty games/, ideas/, kit/, templates/
- Next step uses: tools/ for new Python tools; CI job "tools" to extend
- Run: python3 tools/progress.py
- Open/issue: Godot is not installed yet; version is pinned in step 01

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
