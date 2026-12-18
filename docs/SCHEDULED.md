# Scheduled tasks

Prompts for the scheduled sessions. They are created in Phase 6; until then this file
is the specification. Each run starts a fresh session with no memory, so each prompt
is complete on its own.

## advance (daily)

> In muskec06/tapowl read CLAUDE.md, then do one game step: run
> `python3 tools/registry.py next` to get the game id, read only that game's
> game.json and STATUS.md, run `python3 tools/stage.py <id> todo` and do the step for
> its stage as docs/GAME_STEPS.md describes, advance it with `python3 tools/stage.py <id>
> advance`, update its STATUS.md, regenerate games/REGISTRY.md, commit and push to main. When it prints
> `idea:<file>`, run `python3 tools/ideas.py start idea:<file>` (creates the game,
> keeps the idea as design/idea.md, deletes the idea file) and do the game's brief
> step. Do one step only.

Selection order (implemented by `tools/registry.py next`):
1. a game marked "partial"
2. the game at the latest stage that is not yet "demo"
3. the oldest idea in ideas/ whose template differs from the last two new games (D-016)

## scout (weekly)

> In muskec06/tapowl read CLAUDE.md and ideas/README.md, then add 3 to 5 new idea
> files to ideas/ based on public market data (store charts, public reports). Each
> idea names the core mechanic, an original theme, which built template it uses (sort,
> block or merge) and one risk. A fresh reviewer agent given only docs/idea-rubric.md
> and the idea scores each one; record it with `python3 tools/ideas.py review <file>
> record '<json>'` and commit only ideas that pass `python3 tools/ideas.py check`. Do not copy
> names, art or level designs of existing games and do not write notes about specific
> competitor games. Commit and push to main.

## Limits

- One step per run. A run that cannot finish follows "Unfinished step" in CLAUDE.md.
- A run never publishes to a store, changes the license, adds a paid service or
  creates an account; it stops and leaves a note in the game's STATUS.md instead.
