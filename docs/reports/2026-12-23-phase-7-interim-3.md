# Report — phase-7 interim 3 (2026-12-23)

## Summary
Everything for the closed test that needs no account is ready: signing, privacy page,
store texts and graphics, the fixes from a full project review, and age-aware ads.
The next step needs the user's Play Console and AdMob accounts.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 07-privacy | tools/privacy.py, privacy page per game on Pages, data safety answers | cc53737 |
| 08a-store-kit | icon, feature graphic, console.md with every Play Console answer | 5f7ff64 |
| 08a2-pre-release-fixes | kit 0.12.0: ads never hold a level end, prices, licenses, ci gap | ea9e655 |
| 08a3-age-question | kit 0.13.0: age question before ads, under-age ad requests | a2fff63 |

## Numbers
- Tool tests: 237, CI: green
- Games: 4 demo (patchwork, seed-garden, tide-pools, spice-bazaar), 1 block (moving-day)

## Decisions taken
- D-061 to D-065 privacy pages, store kit, ads loaded ahead, ci base, release order
- D-066 audience stays 13+; D-067 age question before consent

## Problems and risks
- Ads, prices and purchases are tested with mocks and Google's test IDs only.
- A refunded purchase is not revoked; a wrong age answer can only be reset by reinstalling.

## Needs the user
- Wording of the age sentence for the privacy policy (before the store build).
- Play Console account, AdMob account, upload keystore secrets (08b).

## Next
- phase-7/08b-closed-test
