# Scheduled tasks

Prompts for the scheduled sessions (created in phase-6/07 with the user's approval; each
fires a fresh cloud session, no connectors; the repository muskec06/tapowl must be
attached in each task's settings, or the run cannot push):
- "tapowl advance (daily)": every day at 03:23 UTC.
- "tapowl scout (weekly)": Mondays at 01:47 UTC.
A change to a prompt here must also be made in the scheduled task itself. Each run starts a fresh session with no memory, so each prompt
is complete on its own.

## advance (daily)

> In muskec06/tapowl read CLAUDE.md, then do one game step: run
> `python3 tools/registry.py next` to get the game id, read only that game's
> game.json and STATUS.md, run `python3 tools/stage.py <id> todo` and do the step for
> its stage as docs/GAME_STEPS.md describes, advance it with `python3 tools/stage.py <id>
> advance`, update its STATUS.md, regenerate games/REGISTRY.md, commit and push to main. When it prints
> `idea:<file>`, run `python3 tools/ideas.py start idea:<file>` (creates the game,
> keeps the idea as design/idea.md, deletes the idea file) and do the game's brief
> step. When it prints `none`, stop without changes. Do one step only.
>
> This run is unattended: nobody answers questions. When a step needs a product
> decision, write "Needs the user: ..." in the game's STATUS.md, commit and push that,
> and stop (see Limits). If main is red before you start, do not add work: write the
> failing check into a short docs/STATUS.md note and stop.

Selection order (implemented by `tools/registry.py next`):
1. a game marked "partial"
2. the game at the latest stage that is not yet "demo"
3. the oldest idea in ideas/ whose template differs from the last two new games (D-016)

## scout (weekly)

> In muskec06/tapowl read CLAUDE.md and ideas/README.md, then add 3 to 5 new idea
> files to ideas/ based on public market data (store charts, public reports: which
> puzzle subgenres and moods grow). Use only the built templates (sort, block, merge),
> spread over at least two of them. Number files from the next number above the highest
> in ideas/; the slug becomes the game id, so it must not match a folder in games/.
> Each idea names the core mechanic, an original theme, its template and one risk.
> For each idea start a fresh reviewer agent that reads only docs/idea-rubric.md and
> that idea file and answers JSON; record it with `python3 tools/ideas.py review
> <file> record '<json>'`; delete an idea that fails. `python3 tools/ideas.py check`
> must pass. Do not copy names, art or level designs of existing games, do not name or
> describe specific competitor games, and do not commit sources or market numbers.
> If ideas/ already holds 8 or more ideas, add none and stop. Commit and push to main.

## Limits

- One step per run. A run that cannot finish follows "Unfinished step" in CLAUDE.md.
- A run never publishes to a store, changes the license, adds a paid service or
  creates an account; it stops and leaves a note in the game's STATUS.md instead.
