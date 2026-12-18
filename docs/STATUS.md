# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-7/02c-plugin-size
**Report counter:** 3 completed steps (interim report at 4; phase report at phase end)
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
| [01-release-plan](steps/phase-7/01-release-plan.md) | done | 0ea4349 |
| [02a-android-plugins-pin](steps/phase-7/02a-android-plugins-pin.md) | done | 5a4ca22 |
| [02b-android-plugins-build](steps/phase-7/02b-android-plugins-build.md) | done | 7892c3b |
| [02c-plugin-size](steps/phase-7/02c-plugin-size.md) | pending | |
| [03-consent](steps/phase-7/03-consent.md) | pending | |
| [04-ads-provider](steps/phase-7/04-ads-provider.md) | pending | |
| [05-billing-provider](steps/phase-7/05-billing-provider.md) | pending | |
| [06-signing](steps/phase-7/06-signing.md) | pending | |
| [07-privacy](steps/phase-7/07-privacy.md) | pending | |
| [08-closed-test](steps/phase-7/08-closed-test.md) | pending | |
| [09-phase-8-plan](steps/phase-7/09-phase-8-plan.md) | pending | |

## Latest handoff notes

### 02b-android-plugins-build — done (7892c3b, f12e834)
- Has: export_android.py (uses_plugins, preset_text gradle=), plugins.py (install, enable_editor_plugins, MARKERS), stage.py candidate, manifest `release.android_plugins`; patchwork is the candidate; test_plugins CandidateExportTest (.pck export, no SDK)
- Next step uses: `export_android.export(id, aab=True)` report["download"]; plugins.json install `skip`; AdMob setting `enable_r8_optimization`
- Run: `python3 tools/export_android.py patchwork --aab --out aab` (CI android job)
- Sizes (arm64/v7 download): patchwork 11.9/13.0 -> 20.6/21.7 MB (APK 65.5 MB, x86_64 38.4 MB); others unchanged; emulator smoke PASS with plugins
- Decision: D-054 (candidates only, gradle APK too, export copy only, AdMob public test app ID)
- Open/issue: over the 20 MB android_download budget -> 02c; AdMob sample scene clashes with kit `Consent`, left out

### 02a-android-plugins-pin — done (5a4ca22)
- Has: tools/plugins.json (admob v5.1.0 + android-template-v4.8.0, billing 3.3.0; MIT, sha512), tools/plugins.py (problems, fetch, plan_entries, plan), tools/test_plugins.py
- Next step uses: `plugins.fetch(names)` -> cached zips; `plugins.plan(name)` -> {"zip:entry": "addons/..."} to copy into the export copy
- Run: `python3 tools/plugins.py check && python3 tools/plugins.py fetch`
- Decision: D-053 (plugins and versions); 02 split into 02a/02b. Admob Android libs come from the plugin's own release (android-template-v<godot>.zip), only `ads/` is installed (no mediation adapters)
- Open/issue: admob addon also ships editor assets (donate logos); 02b may add them to `skip`

### 01-release-plan — done (0ea4349)
- Has: docs/RELEASE.md (candidate, who does what, GitHub Secrets names, rules);
  tools/stage.py release(id, root, confirmed, today) and `release --confirmed-by-user`
  (demo only, all gates must pass); patchwork STATUS "Needs the user" for accounts
- Next step uses: tools/export_android.py (gradle AAB build), tools/size.py, kit money
- Run: `python3 tools/stage.py patchwork todo --no-gates`
- Decision: D-052 first candidate patchwork (user); release only through the confirmed command
- Open/issue: Play Console / AdMob accounts not confirmed yet (04-08 wait; 02, 03 can run)


## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
