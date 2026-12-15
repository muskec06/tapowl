# SPDX-License-Identifier: AGPL-3.0-or-later
# Hand-made block layouts (rules.from_spec), used by new_game until the generator exists
# and as solver test fixtures. Board rows: "." is a hole, any other char a cell. Pieces
# are rows of text too; "rotate" lets the player turn pieces.
extends RefCounted

const LEVELS := [
	{"board": ["###", "###"], "pieces": [["##", "##"], ["#", "#"]]},
	{"board": ["####", "####"], "pieces": [["###", "#.."], ["..#", "###"]]},
	{"board": ["###", "###", "###"], "pieces": [["###"], ["##", "#."], [".#", "##"]]},
	{"board": ["####", "####", "####"],
			"pieces": [["##", "##"], ["###"], ["#", "#", "#"], ["##"]], "rotate": true},
	{"board": ["#####", "#####", "##.##", "#####"],
			"pieces": [["####"], ["####"], ["##", "##"], ["##", ".#"], ["#", "#", "#", "#"]],
			"rotate": true},
	{"board": ["#####", "#####", "#####", "#####"],
			"pieces": [["###", ".#."], ["##", "##"], ["#", "#", "#"], [".#", "##", "#."], ["##"],
					["###"]], "rotate": true},
]
