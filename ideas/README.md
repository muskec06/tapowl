# Idea queue

One short file per idea: `NNNN-<slug>.md`, at most 15 lines; the slug becomes the game id.
The advance task takes the oldest passing idea (`registry.py next`) and runs
`python3 tools/ideas.py start idea:<file>`: it creates games/<slug>/, keeps the idea as
design/idea.md and deletes the idea file, all in the same commit.

```
# <working title>
- Mechanic: <core action in one sentence>
- Template: <built template: sort, block or merge>
- Theme: <original setting; no existing brand, character or game name>
- Hook: <why a player keeps going>
- Monetization fit: <where rewarded video and purchases sit naturally>
- Risk: <one line>
- Review: <written by tools/ideas.py review; never by hand>
```

Before an idea is committed, a fresh reviewer agent that gets only docs/idea-rubric.md
and the idea file scores it; `python3 tools/ideas.py review <file> record '<json>'`
writes the Review line, bound to the idea text (edit it and it needs a new review).
`python3 tools/ideas.py check` checks the format and a passing review (CI runs it;
`registry.py next` skips a failing idea and says why). Delete an idea that fails review.

Ideas describe mechanics and original themes only. Notes about specific competitor
games do not belong in this repository (D-006).
