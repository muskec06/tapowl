# SPDX-License-Identifier: AGPL-3.0-or-later
# Hand-made merge layouts (rules.from_spec), used by new_game until the generator exists
# and as solver test fixtures. Board rows: "1".."9" a tile, "." empty, "#" blocked; queue
# tiles drop into the cell a merge empties; goal [[level, count]]; moves = limit.
extends RefCounted

const LEVELS := [
	{"board": ["11", ".."], "queue": [], "goal": [[2, 1]], "moves": 2},
	{"board": ["11.", "1.."], "queue": [1], "goal": [[2, 2]], "moves": 3},
	{"board": ["11", "11"], "queue": [], "goal": [[3, 1]], "moves": 4},
	{"board": ["1#1", "1.1"], "queue": [2, 1], "goal": [[3, 1]], "moves": 4},
	{"board": ["112", "2.1", "121"], "queue": [1, 2], "goal": [[3, 2]], "moves": 8},
	{"board": ["1122", "2.#1", "1213"], "queue": [2, 1, 3, 2], "goal": [[3, 1], [4, 1]],
			"moves": 9},
]
