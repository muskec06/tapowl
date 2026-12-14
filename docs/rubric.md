# Brief reviewer rubric

The reviewer is a fresh agent that receives only this file and the game's
design/brief.md (no repository access, no other games). It scores each criterion from
1 (poor) to 5 (excellent) and writes one short note per score below 4.

| Criterion | What earns a 5 |
| --- | --- |
| clarity | Pitch and core loop are understood in one read; win and loss are explicit |
| theme | The setting is original, coherent and easy to show with simple vector art |
| template_fit | Rules stay inside the template's rules contract; variations are small flags |
| hook | A clear reason to play the next level (progress, new rule, visible reward) |
| monetization | Rewarded placements help the player; ads never interrupt a level |
| scope | Buildable in the remaining stages with the kit; no new engine features |

**Pass:** total at least 22 of 30 and no criterion below 3.

Answer format (JSON only):
`{"scores": {"clarity": n, "theme": n, "template_fit": n, "hook": n, "monetization": n,
"scope": n}, "note": "<at most 3 sentences>"}`
