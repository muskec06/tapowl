# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-7/08b-closed-test (needs the user's Play Console account)
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-23-phase-7-interim-3.md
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
| [07-privacy](steps/phase-7/07-privacy.md) | done | cc53737 |
| [08a-store-kit](steps/phase-7/08a-store-kit.md) | done | 5f7ff64 |
| [08a2-pre-release-fixes](steps/phase-7/08a2-pre-release-fixes.md) | done | ea9e655 |
| [08a3-age-question](steps/phase-7/08a3-age-question.md) | done (policy sentence waits for the user) | a2fff63 |
| [08b-closed-test](steps/phase-7/08b-closed-test.md) | pending (user's Play account) | |
| [09-phase-8-plan](steps/phase-7/09-phase-8-plan.md) | pending | |

## Latest handoff notes

### 08a3-age-question — done (a2fff63)
- Has: kit 0.13.0: flow/screens/age.tscn, Consent.needs_age/set_age/is_under_age, provider `asks_age`, admob_provider.request_configuration (PG for all, under-age tag); android_smoke plays as adult, then starts as under 18
- Next step uses: console.md (audience 13+); store build only after the privacy sentence is published
- Run: `python3 -m unittest discover -s tools -p test_kit.py`
- Decision: D-066, D-067; feel reviews renewed (13/13 x3, spice-bazaar 12/13)
- Open/issue: UMP answers "obtained" without a form for an under-18 EEA player (emulator, test IDs); the policy sentence about the age answer waits for the user's approval (tools/privacy.py "ads"); answer cannot be changed in settings

### 08a2-pre-release-fixes — done (ea9e655)
- Has: kit 0.12.0: Ads.preload_ads, provider is_ready/prepare/show_failed (AdMob, FakeAds), Consent.is_gathering, Iap.load_prices + prices_changed, flow/screens/licenses.tscn, legal/notices.json; ci.yml games base = last passed ci push
- Next step uses: RELEASE.md "Order" (stage release before the store build); a new plugin needs an entry in kit/legal/notices.json (test fails otherwise)
- Run: `python3 -m unittest discover -s tools -p test_kit.py` (kit test_money/test_flow)
- Decision: D-063, D-064, D-065; feel reviews renewed (13/13 x3, spice-bazaar 12/13)
- Open/issue: ad and price fixes are tested with mocks only, not on a device with real ads; target audience stays 13+ (D-066), ad handling done in 08a3; a refunded purchase is not revoked

### 08a-store-kit — done (5f7ff64)
- Has: patchwork project/icon.svg (own icon), store/feature.svg, store.py (graphics, graphics_problems, png_info), tools/playconsole.py (packet, stale), games/patchwork/store/console.md
- Next step uses: store/console.md for every console field; store/icon-512.png, feature-1024x500.png, screenshots; release.yml store mode for the AAB
- Run: `python3 tools/privacy.py check` (policy + graphics + console.md for candidates)
- Decision: D-062 (08 split into 08a/08b); feel review renewed after the icon change (13/13)
- Open/issue: seed-garden still has the template placeholder icon (gate catches it if it becomes a candidate)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
