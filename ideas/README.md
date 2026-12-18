# Idea queue

One short file per idea: `NNNN-<slug>.md`, at most 15 lines. The advance task takes the
oldest file, turns it into a game folder and deletes the idea file in the same commit.

```
# <working title>
- Mechanic: <core action in one sentence>
- Template: <built template: sort, block or merge>
- Theme: <original setting; no existing brand, character or game name>
- Hook: <why a player keeps going>
- Monetization fit: <where rewarded video and purchases sit naturally>
- Risk: <one line>
```

`python3 tools/ideas.py check` checks the format (CI runs it; `registry.py next` skips a
failing idea and says why).

Ideas describe mechanics and original themes only. Notes about specific competitor
games do not belong in this repository (D-006).
