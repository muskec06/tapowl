# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-7/04-ads-provider
**Report counter:** 1 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-18-phase-7-interim.md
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
| [01-release-plan](steps/phase-7/01-release-plan.md) | done | 0ea4349 |
| [02a-android-plugins-pin](steps/phase-7/02a-android-plugins-pin.md) | done | 5a4ca22 |
| [02b-android-plugins-build](steps/phase-7/02b-android-plugins-build.md) | done | 7892c3b |
| [02c-plugin-size](steps/phase-7/02c-plugin-size.md) | done | add0a74 |
| [03-consent](steps/phase-7/03-consent.md) | done | c77e36a |
| [04-ads-provider](steps/phase-7/04-ads-provider.md) | pending | |
| [05-billing-provider](steps/phase-7/05-billing-provider.md) | pending | |
| [06-signing](steps/phase-7/06-signing.md) | pending | |
| [07-privacy](steps/phase-7/07-privacy.md) | pending | |
| [08-closed-test](steps/phase-7/08-closed-test.md) | pending | |
| [09-phase-8-plan](steps/phase-7/09-phase-8-plan.md) | pending | |

## Latest handoff notes

### 03-consent — done (c77e36a)
- Has: kit 0.9.9 money/consent.gd (gather, can_request_ads, privacy_options_required, open_privacy_options, reset), money/ump_provider.gd (AdMob plugin singletons, 15 s timeouts), FakeConsent (geography, answer, fail_update, fail_form); Ads._show refuses without consent; settings "Privacy options" (KIT_PRIVACY_OPTIONS EN/TR); boot starts gather
- Next step uses: `await Consent.gather()` before any AdMob request; provider swap like ump_provider.create() (singleton check); export_android.emulator_consent
- Run: `python3 -m unittest discover -s tools -p test_kit.py` (kit test_money/test_flow)
- Emulator smoke: patchwork "consent not_required via ump", others via fake; feel reviews renewed (13/13 x3)
- Decision: D-056

### 02c-plugin-size — done (add0a74)
- Has: tools/size.py BUDGETS android_download 25 MB; patchwork game.json `size` (22.8 MB max ABI download, AAB 32.1 MB)
- Next step uses: kit money interfaces (consent.gd) and the AdMob plugin's UMP API, still behind fake providers
- Run: `python3 tools/size.py patchwork --android apk/sizes.json aab/sizes.json --record` (sizes.json from CI artifacts)
- Decision: D-055 (user approved the wider budget; no R8 for now)

### 02b-android-plugins-build — done (7892c3b, f12e834)
- Has: export_android.py (uses_plugins, preset_text gradle=), plugins.py (install, enable_editor_plugins, MARKERS), stage.py candidate, manifest `release.android_plugins`; patchwork is the candidate; test_plugins CandidateExportTest (.pck export, no SDK)
- Next step uses: `export_android.export(id, aab=True)` report["download"]; plugins.json install `skip`; AdMob setting `enable_r8_optimization`
- Run: `python3 tools/export_android.py patchwork --aab --out aab` (CI android job)
- Sizes (arm64/v7 download): patchwork 11.9/13.0 -> 20.6/21.7 MB (APK 65.5 MB, x86_64 38.4 MB); others unchanged; emulator smoke PASS with plugins
- Decision: D-054 (candidates only, gradle APK too, export copy only, AdMob public test app ID)
- Open/issue: over the 20 MB android_download budget -> 02c; AdMob sample scene clashes with kit `Consent`, left out


## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
