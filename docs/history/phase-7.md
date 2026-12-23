# Phase 7 — handoff history

### fix-demo-ads — done (eb9126a)
- Has: kit 0.9.8 Ads.demo_mode() (fake provider outside the editor): offer_rewarded gives
  the reward at once without a popup, on_level_end shows nothing; synced to all 4 games
- Why: the web demo asked "watch a short video?" and then showed none (user report)
- Next step uses: phase-7/04 replaces the fake provider, which ends demo mode on Android
- Decision: D-051; store builds keep opt-in rewarded video (D-008)


### 01-release-plan — done (0ea4349)
- Has: docs/RELEASE.md (candidate, who does what, GitHub Secrets names, rules);
  tools/stage.py release(id, root, confirmed, today) and `release --confirmed-by-user`
  (demo only, all gates must pass); patchwork STATUS "Needs the user" for accounts
- Next step uses: tools/export_android.py (gradle AAB build), tools/size.py, kit money
- Run: `python3 tools/stage.py patchwork todo --no-gates`
- Decision: D-052 first candidate patchwork (user); release only through the confirmed command
- Open/issue: Play Console / AdMob accounts not confirmed yet (04-08 wait; 02, 03 can run)


### 02a-android-plugins-pin — done (5a4ca22)
- Has: tools/plugins.json (admob v5.1.0 + android-template-v4.8.0, billing 3.3.0; MIT, sha512), tools/plugins.py (problems, fetch, plan_entries, plan), tools/test_plugins.py
- Next step uses: `plugins.fetch(names)` -> cached zips; `plugins.plan(name)` -> {"zip:entry": "addons/..."} to copy into the export copy
- Run: `python3 tools/plugins.py check && python3 tools/plugins.py fetch`
- Decision: D-053 (plugins and versions); 02 split into 02a/02b. Admob Android libs come from the plugin's own release (android-template-v<godot>.zip), only `ads/` is installed (no mediation adapters)
- Open/issue: admob addon also ships editor assets (donate logos); 02b may add them to `skip`


### 02b-android-plugins-build — done (7892c3b, f12e834)
- Has: export_android.py (uses_plugins, preset_text gradle=), plugins.py (install, enable_editor_plugins, MARKERS), stage.py candidate, manifest `release.android_plugins`; patchwork is the candidate; test_plugins CandidateExportTest (.pck export, no SDK)
- Next step uses: `export_android.export(id, aab=True)` report["download"]; plugins.json install `skip`; AdMob setting `enable_r8_optimization`
- Run: `python3 tools/export_android.py patchwork --aab --out aab` (CI android job)
- Sizes (arm64/v7 download): patchwork 11.9/13.0 -> 20.6/21.7 MB (APK 65.5 MB, x86_64 38.4 MB); others unchanged; emulator smoke PASS with plugins
- Decision: D-054 (candidates only, gradle APK too, export copy only, AdMob public test app ID)
- Open/issue: over the 20 MB android_download budget -> 02c; AdMob sample scene clashes with kit `Consent`, left out


### 02c-plugin-size — done (add0a74)
- Has: tools/size.py BUDGETS android_download 25 MB; patchwork game.json `size` (22.8 MB max ABI download, AAB 32.1 MB)
- Next step uses: kit money interfaces (consent.gd) and the AdMob plugin's UMP API, still behind fake providers
- Run: `python3 tools/size.py patchwork --android apk/sizes.json aab/sizes.json --record` (sizes.json from CI artifacts)
- Decision: D-055 (user approved the wider budget; no R8 for now)

### 03-consent — done (c77e36a)
- Has: kit 0.9.9 money/consent.gd (gather, can_request_ads, privacy_options_required, open_privacy_options, reset), money/ump_provider.gd (AdMob plugin singletons, 15 s timeouts), FakeConsent (geography, answer, fail_update, fail_form); Ads._show refuses without consent; settings "Privacy options" (KIT_PRIVACY_OPTIONS EN/TR); boot starts gather
- Next step uses: `await Consent.gather()` before any AdMob request; provider swap like ump_provider.create() (singleton check); export_android.emulator_consent
- Run: `python3 -m unittest discover -s tools -p test_kit.py` (kit test_money/test_flow)
- Emulator smoke: patchwork "consent not_required via ump", others via fake; feel reviews renewed (13/13 x3)
- Decision: D-056

### 04-ads-provider — done with test IDs (f7b88fc)
- Has: kit 0.10.0 money/admob_provider.gd (create, show, _load, _warm; TEST_UNITS), Ads picks it when plugin singletons exist; export_android.py ad_ids/check_ad_ids/secret_names/project_settings/candidate_settings, `--store`; kit test_money MockCore/MockFormat
- Next step uses: same pattern for billing (singleton check in create(), mock plugin in kit test), `export_android.project_settings`
- Run: `python3 tools/export_android.py patchwork --aab --out aab` (test IDs); `--store` needs ADMOB_*_PATCHWORK env
- Decision: D-057; secret wiring in RELEASE.md; feel reviews renewed (13/13 x3)
- Open/issue: real IDs wait for the user's AdMob account; emulator smoke does not reach an ad (level 1 only); store build workflow comes with 06

### 05-billing-provider — done without account (236583d)
- Has: kit 0.11.0 money/play_billing_provider.gd (buy, restore, price; acknowledges), Iap (last_result, pending signal, store_available, price_text; restores at start with Play), FakeIap (queue, store_owned), settings "Remove ads"/"Restore purchases" (6 EN/TR keys); kit test MockBilling
- Next step uses: export_android `--store` (signing joins it), RELEASE.md secrets list
- Run: `python3 -m unittest discover -s tools -p test_kit.py`
- Decision: D-058; feel reviews renewed (13/13 x3)
- Open/issue: real purchase test with a license tester waits for Play Console (user); emulator smoke does not open settings

### 06-signing — done, store run waits for keystore (5127e07)
- Has: .github/workflows/release.yml (dispatch: game, dry_run), tools/release_check.py (problems), export_android `--upload-key` (upload_key, signing_env, check_signed), tools/test_signing.py
- Next step uses: RELEASE.md secrets list; game.json version → version_code; store/releases.json for used codes
- Run: `gh api -X POST repos/muskec06/tapowl/actions/workflows/release.yml/dispatches -f ref=main -f "inputs[game]=patchwork" -F "inputs[dry_run]=true"`
- Decision: D-059; report docs/reports/2026-12-18-phase-7-interim-2.md
- Verified: dry run 50388980133 (owner-approved) built a signed AAB, version_code 100, signer = upload key, bundletool valid, 33.6 MB artifact; no secret in the log
- Open/issue: runs dispatched from a session need the owner's approval in Actions; store run waits for keystore secrets + stage release

### 07-privacy — done (cc53737)
- Has: tools/privacy.py (render, write, problems, sections, DATA_SAFETY, plugin_gaps), docs/publisher.json, pages via export_web.build_site, store gate + CI "privacy.py check", RELEASE.md data safety table
- Next step uses: policy URL https://muskec06.github.io/tapowl/<id>/privacy/ (live for patchwork, EN + TR); DATA_SAFETY for the console form
- Run: `python3 tools/privacy.py check`
- Decision: D-061 (publisher "tapowl (Mustafa Keceli)", contact chosen by the user); also kit 0.11.1 Feel fix (D-060, 7372810) from the user's hint bug report
- Wording approved by the user (2026-12-20), including "not directed at children under 13"; Play target audience must match
