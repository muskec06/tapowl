# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-7/07-privacy
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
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
| [04-ads-provider](steps/phase-7/04-ads-provider.md) | done (test IDs) | f7b88fc |
| [05-billing-provider](steps/phase-7/05-billing-provider.md) | done (no account) | 236583d |
| [06-signing](steps/phase-7/06-signing.md) | done (dry run verified) | 5127e07 |
| [07-privacy](steps/phase-7/07-privacy.md) | pending | |
| [08-closed-test](steps/phase-7/08-closed-test.md) | pending | |
| [09-phase-8-plan](steps/phase-7/09-phase-8-plan.md) | pending | |

## Latest handoff notes

### 06-signing — done, store run waits for keystore (5127e07)
- Has: .github/workflows/release.yml (dispatch: game, dry_run), tools/release_check.py (problems), export_android `--upload-key` (upload_key, signing_env, check_signed), tools/test_signing.py
- Next step uses: RELEASE.md secrets list; game.json version → version_code; store/releases.json for used codes
- Run: `gh api -X POST repos/muskec06/tapowl/actions/workflows/release.yml/dispatches -f ref=main -f "inputs[game]=patchwork" -F "inputs[dry_run]=true"`
- Decision: D-059; report docs/reports/2026-12-18-phase-7-interim-2.md
- Verified: dry run 50388980133 (owner-approved) built a signed AAB, version_code 100, signer = upload key, bundletool valid, 33.6 MB artifact; no secret in the log
- Open/issue: runs dispatched from a session need the owner's approval in Actions; store run waits for keystore secrets + stage release

### 05-billing-provider — done without account (236583d)
- Has: kit 0.11.0 money/play_billing_provider.gd (buy, restore, price; acknowledges), Iap (last_result, pending signal, store_available, price_text; restores at start with Play), FakeIap (queue, store_owned), settings "Remove ads"/"Restore purchases" (6 EN/TR keys); kit test MockBilling
- Next step uses: export_android `--store` (signing joins it), RELEASE.md secrets list
- Run: `python3 -m unittest discover -s tools -p test_kit.py`
- Decision: D-058; feel reviews renewed (13/13 x3)
- Open/issue: real purchase test with a license tester waits for Play Console (user); emulator smoke does not open settings

### 04-ads-provider — done with test IDs (f7b88fc)
- Has: kit 0.10.0 money/admob_provider.gd (create, show, _load, _warm; TEST_UNITS), Ads picks it when plugin singletons exist; export_android.py ad_ids/check_ad_ids/secret_names/project_settings/candidate_settings, `--store`; kit test_money MockCore/MockFormat
- Next step uses: same pattern for billing (singleton check in create(), mock plugin in kit test), `export_android.project_settings`
- Run: `python3 tools/export_android.py patchwork --aab --out aab` (test IDs); `--store` needs ADMOB_*_PATCHWORK env
- Decision: D-057; secret wiring in RELEASE.md; feel reviews renewed (13/13 x3)
- Open/issue: real IDs wait for the user's AdMob account; emulator smoke does not reach an ad (level 1 only); store build workflow comes with 06

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
