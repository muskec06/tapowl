# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-7/01-release-plan
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-18-phase-6-final.md
**Completed phases:** 0, 1, 2, 3, 4, 5, 6 (tables in docs/history/phase-0.md … phase-6.md; 4/06 open)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | done |
| 3 | Android (build, emulator, size) | done |
| 4 | Asset pipeline (audio, generated art) | done |
| 5 | More templates (block, merge) | done |
| 6 | Automation (idea queue, scheduled tasks) | done |
| 7 | Release (ads, billing, consent, closed test) | active |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 7 — Release (ads, billing, consent, closed test)

Most steps start with a question to the user (accounts, keys, license, store; marked
"Asks the user first" in each step file). The scheduled advance task keeps working on
games meanwhile. Carried over: phase-4/06-external-providers waits on the user.

| Step | Status | Commit |
| --- | --- | --- |
| [01-release-plan](steps/phase-7/01-release-plan.md) | pending | |
| [02-android-plugins](steps/phase-7/02-android-plugins.md) | pending | |
| [03-consent](steps/phase-7/03-consent.md) | pending | |
| [04-ads-provider](steps/phase-7/04-ads-provider.md) | pending | |
| [05-billing-provider](steps/phase-7/05-billing-provider.md) | pending | |
| [06-signing](steps/phase-7/06-signing.md) | pending | |
| [07-privacy](steps/phase-7/07-privacy.md) | pending | |
| [08-closed-test](steps/phase-7/08-closed-test.md) | pending | |
| [09-phase-8-plan](steps/phase-7/09-phase-8-plan.md) | pending | |

## Latest handoff notes

### 09-phase-7-plan — done (2cb3f78)
- Has: docs/steps/phase-7/01..09 (release plan, Android plugins, UMP consent, AdMob and
  Play Billing providers, signing, privacy, closed test, Phase 8 plan); Phase 6 table in
  docs/history/phase-6.md; docs/reports/2026-12-18-phase-6-final.md
- Next step uses: PROJECT.md §4 (release stage) and §8; D-008, D-010, D-026; tools/stage.py
- Run: `python3 tools/progress.py`
- Open/issue: 01 asks the user for the release candidate and existing accounts

### 08-automation-health — done (81bb17a)
- Has: tools/health.py (classify(commit), git_commits, stage_changes, gh_runs,
  report(commits, runs, advanced, queue, next, now) -> (lines, ok)); exit 1 on red main or
  no game step for 3 days while work waits; tests in tools/test_health.py
- Scheduled prompts (SCHEDULED.md and both tasks) run health.py first and end commits with
  `Scheduled-Task: advance|scout`; nightly Android fired 2026-12-18 and builds verified+ only
- Run: `python3 tools/health.py [--offline]`

### 07-scheduled-tasks — done (4313778)
- Has: scheduled tasks "tapowl advance (daily)" 03:23 UTC and "tapowl scout (weekly)"
  Mon 01:47 UTC (user approved; fresh session per run, repository muskec06/tapowl attached
  by the user); prompts in docs/SCHEDULED.md
- Proof: hand-fired advance pushed 4313778 (spice-bazaar greybox → content), CI green
- Next step uses: git log of scheduled commits, gh api actions runs (read-only)
- Decision: a scheduled task gets its repository in the task settings (only the user can set it)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
