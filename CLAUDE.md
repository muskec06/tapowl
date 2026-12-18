# tapowl — Claude Code rules

tapowl is a game factory: a pipeline that turns ideas into small, polished 2D mobile
games built with Godot 4, verified in the cloud, published as playable web demos and,
when they pass the gates, shipped to the stores. Detail: docs/PROJECT.md (never read
end to end, see below).

## Core rules
- Godot 4 with GDScript is the only engine (D-001). Quality comes from the shared kit
  (motion, particles, audio, haptics), never from switching engines.
- Rules are separate from rendering (D-002): every game keeps its rules in pure
  GDScript under `project/rules/` that runs headless, is deterministic for a seed and
  is played by bots. Scenes only display state and forward input.
- One folder per game: `games/<id>/` with `game.json` (manifest) and its own
  `STATUS.md` (D-003). Platform work never edits a game folder except through tools.
- Shared code lives in `kit/` and is vendored into a game at scaffold time with a
  pinned version (D-004). Fix shared behavior in `kit/`, never in a game's copy.
- Tests run only in this session's container or in GitHub Actions; no step may depend
  on the user's computer or phone (D-005).
- The repo is public (D-006): no secrets, keystores, ad unit IDs or API keys in the
  repo; no notes about competitor games. Secrets live in GitHub Secrets.
- Monetization, ads, purchases and analytics are reached only through kit interfaces
  with fake providers until the release phase (D-008).
- Every asset is listed in the game's `assets.json` with source and license (D-009).
- Repo size budget: no build outputs committed; at most 5 MB of committed files per
  game (D-014).

## Commands
- `python3 tools/progress.py`            progress summary from docs/STATUS.md
- `python3 -m unittest discover -s tools -q`   tool tests
- More commands are added by the Phase 0 steps; each step records its one-line run
  command in its handoff note.

## Session order

### Two kinds of session
- **Platform step** (default): the next step in docs/STATUS.md.
- **Game step**: when the prompt names a game, or docs/STATUS.md says the next step is
  "advance games". Pick the game as docs/SCHEDULED.md describes, then read only that
  game's `game.json` and `STATUS.md`.

### Reading order (only these)
1. docs/STATUS.md — next step and latest handoff notes
2. docs/DECISIONS.md — lasting decisions
3. docs/steps/<phase>/<NN>-*.md — the step definition (platform step), or
   games/<id>/STATUS.md plus docs/GAME_STEPS.md (game step)
4. Code files named in the handoff note and the files you will touch
Do not read docs/PROJECT.md end to end; grep the section you need. Do not scan the repo.
Do not read other games' folders.

### One step
- Each session does ONE step. Do not touch the step's "Out of scope" list.
- If a step is too large for one session, split its file into NNa/NNb, add both to
  STATUS, do only NNa.
- When unsure, take the most reasonable option, write it in the handoff note and go on.
  A choice with lasting effect also goes to DECISIONS.md.
- Stop and ask when a decision involves product direction, cost, license, an external
  account or paid service, or publishing to a store.

### Token discipline
- Read files with a target (grep, line ranges); never read the same file twice.
- Run commands quietly; write long output to a file and look only at its last lines
  or at errors.
- Never read large files (LICENSE, export templates, build output, imported assets).
- Final message to the user: at most 10 lines — what was done, test status, commit
  hash, next step. Do not repeat code or file contents.

### main is always green
- Push to main only when the tool tests and the gates touched by the step pass.
  No pull requests.
- After a step: tests → commit → `git push origin main`; then check the CI result.

### Unfinished step
If context is nearly full or a problem cannot be solved, before stopping:
- Tests green: commit + push main; mark the step "partial" in STATUS.
- Tests red: commit + push to branch `wip/<step-name>`; on main update only STATUS
  ("partial, code on wip/<step-name>").
- In both cases write a "Remaining" list in the handoff note.

### Handoff note (after every step, in STATUS.md, at most 8 lines)
```
### <step-name> — done|partial (<commit-hash>)
- Has: <file/module> (<key function/class>), ...
- Next step uses: <interface/signature>
- Run: <one command>
- Decision: <if any; lasting ones also in DECISIONS.md>
- Open/issue: <if any>
- Remaining: <only for a partial step>
```

### STATUS.md upkeep (limit growth)
- docs/STATUS.md holds only the current phase table, the LAST 3 handoff notes and
  "Tried and dropped" (at most 5 lines: approach + why it failed).
- Older notes move to docs/history/<phase>.md; so does the table when a phase ends.
- The last step of each phase is "next phase plan": it writes the step files under
  docs/steps/<next-phase>/ from the phase definition in PROJECT.md and sets up the
  STATUS table.
- A game's STATUS.md follows the same limits and keeps only its own notes.

### DECISIONS.md
- One line per decision: `D-NNN | date | step | decision | reason (short)`.
- A changed decision is not deleted; append "→ changed by D-MMM".
- Past 60 lines, move changed decisions to docs/history/decisions-archive.md.

### Reports
- At the end of every phase (required), after every 4 completed steps, or when the
  user asks for a "rapor".
- docs/reports/YYYY-MM-DD-<phase>-<interim|final>.md, at most 40 lines, in the format
  of docs/reports/TEMPLATE.md.
- A report is not a separate session; it goes into the same push as the step that
  triggered it.

### Language
- Everything in the repository is English: code, comments, commits, README, error
  messages, STATUS, handoff notes, decisions, step files and reports (D-012).
- Chat with the user is Turkish.
- In-game text goes through i18n; every game ships at least EN and TR.

### License header
- First line of every source file: `# SPDX-License-Identifier: AGPL-3.0-or-later`
  (copyright: Mustafa Keceli; see NOTICE.md). Do not add a dependency or asset whose
  license is incompatible or unknown (D-007, D-009).
