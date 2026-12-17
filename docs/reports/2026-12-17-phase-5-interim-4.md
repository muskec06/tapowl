# Report — phase-5 interim 4 (2026-12-17)

## Summary
Patchwork is live as a Pages demo and passes Android CI. The second game, Seed Garden
(merge template, theme chosen by the user), went from brief to stage polish. A Google
API key is now available to the cloud environment for later asset generation.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 08f-block-demo | Patchwork Pages demo won by web_play; APK/AAB and emulator green | 26ce6b6 |
| 09a-merge-brief | games/seed-garden, brief 24/30, step 09 split into 09a..09f | f485e82 |
| 09b-merge-greybox | 30 levels match the brief; greybox gates pass | ab85e28 |
| 09c-merge-content | themed EN/TR, intro lines, garden row on the menu | 6a974bd |

## Numbers
- Steps: 16/21 in phase 5
- Tool tests: 171 green with Godot, slim templates and ffmpeg (~7-11 min locally);
  CI ci, web, android green
- Games: patchwork and tide-pools at demo (14/14); seed-garden at polish
- Seed Garden: 0.20 MB folder, 30 levels, best solution 1..7 merges

## Decisions taken
- None new (themes and art method chosen by the user, recorded in the game STATUS files)

## Problems and risks
- Google API: the key cannot be saved through the session form (Gemini reads
  x-goog-api-key); the user added it as a network secret. Text and image calls work.
  Using it for assets needs the provider tool (phase-4/06) and a license decision.
- Merge goals reach stage 5 only; stages 6-9 are a bonus beyond the goal.
- CI godot job takes ~13 of its 20 minutes.

## Needs the user
- Phase-4/06: license terms for generated assets before a Gemini provider is used.

## Next
- phase-5/09d-merge-polish: plant art (hand-written SVG), palette, sounds, feel review.
