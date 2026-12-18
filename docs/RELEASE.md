# Release path (Phase 7)

A game reaches the stores only by the user's decision (D-010) and only from stage demo
with all 14 gates passing. Nothing here publishes on its own.

## Candidate
- First candidate: **patchwork** (block template), chosen by the user on 2026-12-18.
- It moves to stage `release` with `python3 tools/stage.py patchwork release
  --confirmed-by-user` once its AAB is in a closed test track (step 08).

## Steps and who does what
| Step | Claude (in the repo / CI) | The user (accounts, consoles) |
| --- | --- | --- |
| 02 plugins | pin Godot Android plugins for ads (with UMP) and Play Billing; CI builds them | approve a plugin only if its license is unclear |
| 03 consent | UMP provider behind kit Consent; settings entry | — |
| 04 ads | AdMob provider behind kit Ads; test IDs in CI | AdMob account, app and ad unit IDs → GitHub Secrets |
| 05 billing | Play Billing provider behind kit Iap; restore purchases | Play Console product remove_ads, price, license testers |
| 06 signing | manual release workflow, signed AAB artifact | upload keystore + passwords → GitHub Secrets; Play App Signing |
| 07 privacy | privacy page per game on Pages; data safety answers | publisher name, contact, final wording |
| 08 closed test | listing from store/listing.json; optional API upload | create the app, content rating, testers, start the closed test |

## Secrets (GitHub Secrets only, never in the repo or logs, D-006)
- `ANDROID_UPLOAD_KEYSTORE` (base64), `ANDROID_UPLOAD_KEYSTORE_PASSWORD`,
  `ANDROID_UPLOAD_KEY_ALIAS`, `ANDROID_UPLOAD_KEY_PASSWORD`
- `ADMOB_APP_ID_<GAME>`, `ADMOB_REWARDED_<GAME>`, `ADMOB_INTERSTITIAL_<GAME>`
- `PLAY_SERVICE_ACCOUNT_JSON` (only if the user wants API uploads in 08)
The repo holds only Google's public test ad unit IDs.

### How the AdMob IDs reach a build (phase-7/04)
- `<GAME>` is the game id in upper case with `-` as `_` (patchwork → `PATCHWORK`).
- `python3 tools/export_android.py <id> --aab --store` reads the three secrets from the
  environment (the release workflow of step 06 maps GitHub Secrets to env), checks their
  format and writes them only into the temporary export copy: AdMob app ID as
  `admob/general/android/app_id`, units as `tapowl/ads/{interstitial,rewarded}_unit`.
- Without `--store` (debug, CI, emulator) the build always gets Google's test IDs; a
  store build with a test ID, or any other build with a real ID, fails. Values are never
  printed; errors name only the missing or wrong kind.
- In the game, kit Ads uses the AdMob provider (money/admob_provider.gd) when the plugin
  is present (store candidates) and the fake one everywhere else.

### Billing (phase-7/05)
- Product ids and types come from game.json `monetization.products` (remove_ads is a
  non-consumable). In Play Console the user creates a one-time product with the same id
  and price, and adds license testers; nothing secret is needed in the build.
- Store candidates use Play Billing through kit Iap (purchases acknowledged, restored at
  every start); settings show "Remove ads (price)" and "Restore purchases".
- The user checks one real purchase with a license tester once the app is in a test
  track (step 08).

### Signing (phase-7/06)
- `.github/workflows/release.yml`, manual only (Actions → release → Run workflow, input
  game id). It runs `tools/release_check.py <id>` first: store candidate, stage release,
  version code (from game.json version) not in `games/<id>/store/releases.json`.
- Store mode signs with the upload key from the four `ANDROID_UPLOAD_*` secrets (PKCS12,
  key password = keystore password), takes this game's `ADMOB_*_<GAME>` secrets, checks
  that the AAB is signed by exactly that key (keytool fingerprints) and that bundletool
  validates it, and uploads `release-<id>` (14 days).
- `dry_run`: a throwaway key made in the job and Google's test ad IDs; stage demo is
  allowed. It checks the workflow only; that AAB is never uploaded to Play.
- Making the upload key (user, once, on their own machine; keep a backup outside GitHub):
  `keytool -genkeypair -keystore upload.p12 -storetype PKCS12 -alias upload -keyalg RSA
  -keysize 2048 -validity 10000`, then `base64 -w0 upload.p12` → `ANDROID_UPLOAD_KEYSTORE`.
  Enable Play App Signing when creating the app (step 08); Google keeps the app key.
- After an upload, a session appends the version code to `store/releases.json`.

## Rules that stay true
- Web demos and Android builds without the plugins run the fake providers: rewarded
  placements are free and no ad shows (D-051). Store candidates show AdMob ads (test
  ads until the store build), always behind the "watch a video?" question.
- Release builds: rewarded video is always opt-in; interstitials only between levels,
  from game.json `first_level`, never in the first minutes, never for payers; consent
  before any ad request (PROJECT.md §8).
- A release build fails if it would ship test ad IDs, and debug builds never use real ones.

## Status
- Accounts (2026-12-18): the user has no active Google Play Console or AdMob account yet.
  Steps 02-05 ran without accounts (04 with Google test IDs, 05 with scripted stores,
  user's choice); real AdMob IDs, Play products and 06-08 wait until the user opens them. A new personal Play account needs a closed test (12+ testers,
  14 days) before production, so step 08 is required anyway.
