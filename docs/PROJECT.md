# tapowl — project design

Reference document. Sessions grep the section they need; they do not read it whole.

## 1. Goal

A repeatable pipeline that produces small, polished 2D mobile games (Android first,
iOS later) with Godot 4, and earns money from the ones that prove themselves. The
product is the pipeline; a single game is one of its outputs.

Success is measured per game by: days from idea to playable web demo, share of gates
passed on the first try, and (after release) day-1 and day-7 retention.

## 2. Principles

- Godot 4 only. Professional feel is a property of the kit and the gates, not of the
  engine. There is no engine migration plan.
- Rules separate from rendering, so bots can play thousands of runs headless.
- Many games may enter the repo; only games that pass every gate and do well as a
  web demo go to a store (D-010).
- Everything testable in the session container or GitHub Actions.
- Small committed footprint: vector art, short audio, no build outputs.

## 3. Repository layout

```
CLAUDE.md             session rules
docs/                 STATUS, DECISIONS, PROJECT, SCHEDULED, steps/, history/, reports/
tools/                Python tools: scaffold, registry, verify gates, bots, progress
kit/                  shared Godot addon (vendored into each game, version pinned)
templates/            genre templates (sort, block, merge, ...)
ideas/                idea queue, one short file per idea
games/REGISTRY.md     one line per game: id, stage, gate summary
games/<id>/           game.json, STATUS.md, design/, project/, tests/, store/, assets.json
.github/workflows/    ci (changed games only), web (Pages demos), android (APK + emulator)
```

## 4. Game lifecycle

```
idea → brief → greybox → content → polish → verified → demo → (selected) release
```

| Stage | Output | Exit condition |
| --- | --- | --- |
| idea | ideas/NNNN-*.md | picked by the advance task |
| brief | design/brief.md, game.json | reviewer rubric score above threshold |
| greybox | playable rules + plain shapes | launch, rules and solvable gates pass |
| content | levels, difficulty curve, i18n | difficulty and i18n gates pass |
| polish | art, motion, audio, onboarding | feel checklist and readability gate pass |
| verified | all gates green, store assets | size budget met |
| demo | web build on GitHub Pages | link works on phone-size viewport |
| release | AAB in closed test | user decision; never automatic |

A game's stage is stored in `game.json`; `games/REGISTRY.md` is regenerated from the
manifests by a tool, never edited by hand.

## 5. Gates (`tools/verify`)

Each gate prints one line: `PASS|FAIL <gate> <game> <short reason>`.

- launch: project imports and the main scene starts headless without errors
- rules: rule unit tests pass; same seed gives the same run
- solvable: a solver or scripted bot finishes every shipped level
- difficulty: random bot rarely wins, informed bot usually wins, steps grow with level
- input: every action reachable by touch-sized targets; no dead ends in scene flow
- onboarding: first level completable by a bot that only follows on-screen hints
- readability: text and targets meet minimum sizes on a 390x844 viewport
- i18n: no missing keys in EN and TR; no clipped labels
- size: committed files and export size within budget
- monetization: ad and purchase calls go only through kit interfaces; placement rules
  (section 8) hold

Ideas borrowed from HKUDS/Game-Anything (MIT): per-game manifest, shared headless
rules, verification gates, design-before-template with an independent reviewer, and
changed-games-only CI.

## 6. Kit (shared Godot addon)

- flow: boot, menu, level, result, pause; scene transitions
- save: versioned save data, settings
- ui: theme, safe-area layout, buttons with press feedback, popups
- feel: tween presets, particles, screen shake, haptics, hit-stop
- audio: buses, SFX pool, music crossfade, mute settings
- i18n: key lookup, language switch at runtime
- ads / iap / analytics / consent: interfaces with fake providers first; real
  providers (AdMob, Google Play Billing) arrive in the release phase
- bridge: headless hooks used by bots and gates

## 7. Assets

- Phase 1: vector art authored as SVG by Claude, one palette and style sheet per game.
- Later (Phase 4): provider interface for generated or sourced assets — raster art,
  animation sheets, SFX and music. The user may supply an API key or an MCP server;
  each provider is one small module, keys come from environment or GitHub Secrets.
- Every file is recorded in the game's `assets.json`: path, source (authored,
  generated with <provider>, or third party URL), license, checksum.
- Audio is short OGG; music loops are optional and counted in the size budget.

## 8. Monetization

Hybrid model, the standard for casual puzzle games.

| Method | Use | Notes |
| --- | --- | --- |
| Rewarded video | hints, undo, extra move, continue after fail | main ad format; always opt-in |
| Interstitial | natural breaks only (level end) | not before level 5; frequency capped |
| Remove ads (one-time IAP) | removes interstitials | rewarded stays available |
| Coin and booster packs (IAP) | consumables | prices set per game |
| Starter bundle (IAP) | one-time offer after early levels | remove ads + boosters |
| Level packs | optional content bundles | never a paywall on core progress |
| Banner | off by default | lowest value, hurts feel |
| Subscription, offerwall | not planned | revisit only for a proven game |

Rules: payers never see interstitials; no ad during the first session's first minutes;
consent (GDPR/UMP) before any ad request; all prices and placements are data in
`game.json`, so they can be tuned without code changes.

## 9. Automation

See docs/SCHEDULED.md for the scheduled task prompts.

- scout (weekly): adds ideas to `ideas/` from public market data.
- advance (daily): picks the game furthest from done per REGISTRY order, does ONE
  game step, pushes.
- Actions nightly: Android build and emulator smoke test for games at stage
  "verified" or later.

## 10. Phases

| Phase | Name | Content |
| --- | --- | --- |
| 0 | Foundation | toolchain, manifest and registry, scaffold, bot harness, gates v0, web demo workflow |
| 1 | Kit and first template | kit core, feel, fake monetization providers, sort puzzle template, level generator and solver |
| 2 | First game end to end | idea to verified to web demo; store text and screenshots |
| 3 | Android | APK/AAB in Actions, emulator smoke test, size measurement, slim export template |
| 4 | Asset pipeline | audio and generated-art providers, asset manifest checks |
| 5 | More templates | block and merge templates on the same kit and gates; one game from each |
| 6 | Automation | idea queue, reviewer rubric, scheduled scout and advance tasks |
| 7 | Release | real ad and billing providers, consent, signing, closed test |
| 8 | Scale | further templates (match-3, word, current trends), tuning from demo metrics, iOS |

### Template policy (D-016)

- Order: sort, then block, then merge. All are turn-based, so bots and solvers can
  verify them; real-time genres wait until Phase 8 and need their own bot approach.
- Scheduled new-game creation starts only when three templates exist, and never puts
  more than two consecutive new games on the same template.
- A template owns rules, generator, solver and scenes; theme and art are per game.
- Open-source Godot projects may inspire a template only when their license is
  compatible (MIT, CC0 or similar); rules are rewritten to the rules contract.

## 11. Risks

- Store policy on repetitive, low-quality apps: release only gated, distinct games.
- Public source can be copied: AGPL, names and art excluded from the license.
- Plugin fragility across Godot versions: engine and plugin versions pinned (D-015).
- Scheduled runs consume the usage limit: one step per run, cadence adjustable.
