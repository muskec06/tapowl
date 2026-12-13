# Lasting decisions

Every session reads this. One line each: `D-NNN | date | step | decision | reason`.
A changed decision is not deleted; "→ changed by D-MMM" is appended.

| No | Date | Step | Decision | Reason |
| --- | --- | --- | --- | --- |
| D-001 | 2026-12-13 | planning | Godot 4 + GDScript is the only engine; Compatibility renderer; no engine migration plan | Text project files and headless CLI suit agent work and CI; user wants to stay on Godot |
| D-002 | 2026-12-13 | planning | Rules in pure GDScript under project/rules/, headless and deterministic per seed; scenes only render and forward input | Bots and gates can play without a display |
| D-003 | 2026-12-13 | planning | One folder per game (games/<id>/) with game.json and its own STATUS.md; REGISTRY.md generated from manifests | Constant reading cost per session as the number of games grows |
| D-004 | 2026-12-13 | planning | kit/ is vendored into each game at scaffold with a pinned version; a tool syncs updates | Godot addons must live inside the project; games stay reproducible |
| D-005 | 2026-12-13 | planning | Tests run only in the session container or GitHub Actions; Android emulator only in Actions | No dependency on the user's devices; container has no KVM |
| D-006 | 2026-12-13 | planning | Public repo; secrets only in GitHub Secrets or environment; no competitor notes in the repo | Free Actions minutes and Pages demos; avoid leaks |
| D-007 | 2026-12-13 | planning | License AGPL-3.0-or-later, copyright Mustafa Keceli; game names, art and audio are not licensed; commercial licensing reserved. Provisional until the user confirms | Protect rights while public |
| D-008 | 2026-12-13 | planning | Hybrid monetization: rewarded video first, capped interstitials at level end, remove-ads and consumable IAP; no banners by default; all behind kit interfaces with fake providers until the release phase | Standard for casual puzzle; keeps feel and testability |
| D-009 | 2026-12-13 | planning | Art starts as Claude-authored SVG; generated or sourced art and audio come later through a provider interface (user-supplied API or MCP); every asset recorded in assets.json | Small repo, clear licensing, easy to upgrade |
| D-010 | 2026-12-13 | planning | Any game may enter the repo; store release only for games that pass all gates and do well as a web demo, and only on the user's decision | Store policy on repetitive low-quality apps |
| D-011 | 2026-12-13 | planning | First template is a sort puzzle; target cadence one new game per week and one advance step per day, adjustable to the usage limit | Simplest rule set; easiest for bots |
| D-012 | 2026-12-13 | planning | Everything in the repository is English; chat with the user is Turkish; games ship EN and TR | User preference |
| D-013 | 2026-12-13 | planning | CI tests only changed games plus the tools; full matrix runs nightly | Actions time stays flat as games are added |
| D-014 | 2026-12-13 | planning | No build outputs committed; at most 5 MB committed per game | Avoid repo bloat seen in similar projects |
| D-015 | 2026-12-13 | planning | Godot and plugin versions are pinned in the repo and upgraded only as an explicit step | Community plugins break across engine versions |
| D-016 | 2026-12-13 | planning | Templates in order sort, block, merge (all turn-based); block and merge are built before automation; scheduled new games start only with three templates and at most two consecutive games share one; outside projects only with a compatible license and rewritten rules | Avoid near-identical games (store policy) and keep every template bot-verifiable |
| D-017 | 2026-12-13 | phase-0/01 | Godot pinned to 4.8-stable (official Linux build from GitHub releases, sha512-verified) via tools/godot-version.json; cache outside repo | Latest stable at pin time; D-015 |
| D-018 | 2026-12-13 | phase-0/02 | game.json v1 is validated by tools/manifest.py (no third-party deps); step state (active/partial/paused) and gate results live in the manifest; `registry.py next` skips ideas whose template is not built yet or would make three consecutive games of one template | One file per game drives registry, scheduling and CI (D-003, D-016) |
| D-019 | 2026-12-13 | phase-0/03 | Scaffold = tools/scaffold/ base files + templates/<name>/ overlay with {{KEY}} placeholders; translations as gettext .po (en, tr); game tests live in games/<id>/tests/ and run with --script against project/; Godot exit code is not trusted, gates scan the log for errors | .po imports without generated files in the repo; Godot exits 0 on runtime script errors |
| D-020 | 2026-12-13 | phase-0/04 | Rules contract: project/rules/rules.gd, created with new(), pure functions over plain Dictionary state (new_game, legal_actions, apply, is_done, result, optional hint); kit runner prints one PLAYTEST JSON line; an episode that hits max steps is a timeout and not a win | One shape for every template lets the same bots and gates play any game |
| D-021 | 2026-12-13 | phase-0/05 | Gates are cumulative per stage (verify.STAGE_GATES: brief=size; greybox=launch, rules, solvable, size; content and later add difficulty, i18n); difficulty thresholds and level count live in game.json playtest (levels, difficulty.random_max_win/greedy_min_win); a template may override manifest defaults in templates/<name>/template.json | Stage exit is data-driven and tunable per game without code changes |
