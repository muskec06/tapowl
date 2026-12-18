# Game steps (runbook)

One game step = one stage, then `python3 tools/stage.py <id> advance` (runs the stage's
gates, moves the game on, updates REGISTRY). `python3 tools/stage.py <id> todo` prints
the current stage's section and the gates that still fail. Godot: `tools/setup_godot.sh --web --slim` (cache in
$TAPOWL_CACHE, default ~/.cache/tapowl); every tool finds it there.
A product decision (theme pick, license, paid asset, store) is never guessed: write
"Needs the user: ..." in the game's STATUS.md and stop. Reviewers are fresh agents that
get only the named files, never the repository.

## brief
- New game from the queue: `python3 tools/ideas.py start idea:<file>` (design/idea.md
  holds the idea); by hand: `python3 tools/newgame.py <id> --title T --template X --theme "..."`.
- Run `python3 tools/levels.py <id> --dump 30` first and write the level plan from what
  the generator makes; name the template's knobs (e.g. sort: kinds, empty containers,
  capacity) and promise no rule the generator does not produce.
- Write design/brief.md (at most 60 lines) with sections Pitch, Core loop, Theme, Level
  plan, Feel, Monetization, Risks; stars and monetization as in rules.gd and game.json.
- Reviewer gets docs/rubric.md and design/brief.md → `python3 tools/review.py <id> record '<json>'`;
  fix a factual error the reviewer finds and review again (an edit voids the review).
- Gates: brief, size.

## greybox
- Check the generator against the level plan: `python3 tools/levels.py <id> --dump 30`;
  set game.json playtest.levels to the plan's level count.
- Change rules or generator only as the brief says (template code is fixed in templates/
  first, then copied); rules tests in tests/ stay deterministic.
- Gates: launch, rules, solvable, size (difficulty runs in the next stage: check it now).

## content
- Themed EN/TR text in project/i18n/*.po (TR title too); every new key in both.
- One intro line per new rule (level.gd intro_key) and a menu meta view of progress.
- Labels inside an HBox need autowrap off; texts must fit 390x844.
- Gates: greybox set + difficulty, i18n, monetization, assets.

## polish
- Art: hand-written SVG `python3 tools/asset_add.py <id> authored-svg <file> [--replace]`;
  every SVG color is in design/style.json colors, the palette or the items.
- design/style.json contrast pairs for every text color on its background (4.5; 3.0 at
  >= 24 px); text >= 14 css px.
- Sounds: `asset_add.py <id> synth tap|pop|success|fail`, then the OGG set (copy
  audio/sounds.json from a demo game, drop the synth: entries from assets.json).
- Feel: `python3 tools/feel.py <id> shots`; reviewer gets docs/feel-checklist.md, the
  shots and events.md → `python3 tools/feel.py <id> record '<json>'`.
- Look at the shots yourself (menu, level start, a late level) before advancing.
- Gates: content set + input, onboarding, readability, feel.

## verified
- `python3 tools/store.py <id> init`, then store/listing.json EN/TR: title, short (<= 80
  chars), full text true to the game (level count, undo count, rewarded placements,
  interstitials from game.json, remove-ads purchase).
- `python3 tools/store.py <id> shots` and `check`; game folder stays within 5 MB.
- Gates: polish set + store (14/14). advance → demo.

## demo
- Push; the web workflow publishes Pages. Check it:
  `python3 tools/web_play.py <id> --url https://muskec06.github.io/tapowl/<id>/`.
- The android workflow builds APK/AAB and runs the emulator smoke for verified+ games;
  check its log for `PASS android <id>`.
- demo → release is the user's decision; never advance it.

## Pitfalls
- Block generator: levels past the last CURVE row clamp (fixed in templates/block).
- CI checks a changed game with the gates it already passed (verify.py --passed, D-049).
- One-move level 1 makes the "level mid" store shot show a won level (cosmetic).
- Keep build/ out of git; never commit an export.
- A kit bump changes project/ and voids every polished game's feel review: run feel.py shots + a fresh review + record for each before pushing (CI games job fails otherwise).
