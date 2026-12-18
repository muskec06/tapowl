# Report — phase-7 interim 2 (2026-12-18)

## Summary
The store candidate (patchwork) now has the full monetization stack behind kit
interfaces: UMP consent, AdMob ads (Google test IDs) and Play Billing, plus a manual
release workflow that signs the AAB with an upload key from GitHub Secrets. Everything
that needs no account is done; the rest waits for the user's Play and AdMob accounts.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 03-consent | kit 0.9.9 Consent + UMP provider, "Privacy options" in settings | c77e36a |
| 04-ads-provider | kit 0.10.0 AdMob provider, IDs written into the export copy | f7b88fc |
| 05-billing-provider | kit 0.11.0 Play Billing provider, Remove ads / Restore | 236583d |
| 06-signing | release.yml, release_check.py, `--upload-key` with signer check | 5127e07 |

## Numbers
- Steps: 8/11 done in phase 7 (02 counted as 02a-c)
- Tool tests: 206 (29 skipped without Godot/Android locally), CI: green
- Games: 3 demo (patchwork, seed-garden, tide-pools), 1 content (spice-bazaar)
- Export size: patchwork Play download 20.6/21.7 MB (arm64/v7), budget 25 MB

## Decisions taken
- D-056 consent gathered once per session; no ad request before it
- D-057 AdMob provider on candidates; test IDs unless --store with secrets
- D-058 Play Billing provider; purchases acknowledged and restored at start
- D-059 signed AABs only from the manual release workflow; dry run with a throwaway key

## Problems and risks
- Workflow runs started by this session's token wait for the owner's approval in
  Actions; the release dry run needs one click.
- No real ad, purchase or signed store build can be checked before the accounts exist.

## Needs the user
- Approve the release dry run; later the upload keystore secrets, AdMob and Play accounts.

## Next
- phase-7/07-privacy (privacy page per game on Pages; data safety answers)
