# SPDX-License-Identifier: AGPL-3.0-or-later
# The gardener's garden on the menu: each won level plants the plant its goal asks for,
# ten levels make a garden row. Pure data; tests/test_rules.gd checks the table against
# the generator so the menu never has to generate levels (D-002).
extends RefCounted

const ROW := 10  # plots per garden row
## Stage of the first goal of levels 1..30 (Generator.generate(level).goal[0][0]).
const GOAL_STAGES := [2, 2, 3, 2, 3, 3, 3, 3, 3, 4, 3, 4, 4, 3, 4, 3, 5, 4, 3, 3, 3, 4, 5, 3, 3, 5, 3, 4, 4, 4]


static func goal_stage(level: int) -> int:
	return GOAL_STAGES[(maxi(level, 1) - 1) % GOAL_STAGES.size()]


## The garden row the next level belongs to (0-based).
static func row_of(next_level: int) -> int:
	return (maxi(next_level, 1) - 1) / ROW
