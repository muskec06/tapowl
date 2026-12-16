# Report — phase-5 interim 3 (2026-12-16)

## Summary
The first block game, Patchwork (Yamalı Yorgan), went from greybox to stage demo with
14/14 gates: 40 levels, themed EN/TR text, a quilt that grows on the menu, fabric art
with prints, sounds, a 13/13 feel review and a store listing with screenshots.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 08b-block-greybox | 40 levels; block generator fixed past its last curve row | cf89bd9 |
| 08c-block-content | themed EN/TR, intro lines, quilt view on the menu | 809980e |
| 08d-block-polish | fabric prints, hoop, buttons, linen, OGG sounds, feel 13/13 | 7fcd43c |
| 08e-block-verified | store listing EN/TR, 4 screenshots, 14/14 gates | 2bd8949 |

## Numbers
- Steps: 12/20 in phase 5 (08 split into 08a..08f)
- Tool tests: 171 green with Godot, slim templates and ffmpeg (~10 min locally);
  CI ci, web, android green
- Games: 2 at demo (tide-pools 14/14, patchwork 14/14)
- Patchwork: committed folder 1.2 MB (screenshots 0.8 MB), pck 0.18 MB, web 16 MB

## Decisions taken
- D-049 CI checks a changed game with the gates it already passed (verify --passed)

## Problems and risks
- CI games job went red when patchwork entered polish (feel not yet reviewed); fixed by
  D-049. Regressions of passed gates are still caught.
- The block template's generator failed past level 30; fixed in template and game.
- Levels 28-40 share one difficulty (brief caps at 8 patches); no new rule after 14.
- Tray prints are small (18 css px per block); color and footprint carry them.

## Needs the user
- Phase-4/06: external or paid art/sound providers (still waiting).
- Step 09 (merge game) starts with theme proposals.

## Next
- phase-5/08f-block-demo: Pages demo and Android build/emulator smoke in CI.
