# Idea reviewer rubric

The reviewer is a fresh agent that receives only this file and one idea file from ideas/
(no repository access, no other ideas or games). It scores each criterion from 1 (poor)
to 5 (excellent).

| Criterion | What earns a 5 |
| --- | --- |
| originality | The theme is fresh and coherent; it is not a known game, brand or character |
| template_fit | The mechanic is the named template (sort, block or merge) with at most small flags |
| hook | A clear reason to play the next level (visible progress, new twist, reward) |
| monetization | Rewarded video helps a stuck player; ads never interrupt a level |
| scope | Simple vector art, short sounds and the kit are enough; no new engine features |
| store_safety | No existing game, brand, character or trademark name; nothing a store would reject |

The templates in one line each: sort = move items between containers until each holds
one kind; block = cover every cell of a board with given pieces; merge = tap two equal
neighbors to make the next level, reach goal levels within a move limit.

**Pass:** total at least 22 of 30, no criterion below 3 and store_safety at least 4.

Answer format (JSON only):
`{"scores": {"originality": n, "template_fit": n, "hook": n, "monetization": n,
"scope": n, "store_safety": n}, "note": "<at most 2 sentences>"}`
