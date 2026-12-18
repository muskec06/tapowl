# Phase 6 / 01 — Idea file check

**Goal:** Every file in ideas/ follows ideas/README.md, so the advance task can trust it.

**Tasks**
- tools/ideas.py `check [file...]`: name `NNNN-<slug>.md`, at most 15 lines, title line,
  the six fields present and non-empty, Template is a built template (manifest.TEMPLATES),
  slug usable as a game id, no duplicate number; one line per problem, exit 1 on any.
- tools/test_ideas.py: good file, each broken field, unknown template, too long.
- CI (ci.yml) runs `ideas.py check` when ideas/** changes; registry.py next skips an
  idea that fails the check (with its reason in the output).

**Done when:** tool tests green; CI checks ideas/; pushed.

**Out of scope:** writing ideas (05), the idea review (02), creating games from ideas (03).
