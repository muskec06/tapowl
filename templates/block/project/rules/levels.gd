# SPDX-License-Identifier: AGPL-3.0-or-later
# Hand-made block layouts (rules.from_spec), used as rules and solver test fixtures;
# new_game uses generator.gd. Board rows: "." is a hole, any other char a cell. Pieces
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
