# SPDX-License-Identifier: AGPL-3.0-or-later
# Hand-made sort layouts used as solver test fixtures (rules.from_spec). Colors are ints, containers
# list items bottom to top. Optional "locked" (container cannot be used until unlocked)
# and "hidden" (count of bottom items not shown yet).
extends RefCounted

const LEVELS := [
	{"capacity": 4, "containers": [[0, 1, 0, 1], [1, 0, 1, 0], [], []]},
	{"capacity": 4, "containers": [[0, 1, 2, 0], [1, 2, 0, 1], [2, 0, 1, 2], [], []]},
	{"capacity": 4, "containers": [[0, 1, 2, 3], [3, 2, 1, 0], [1, 3, 0, 2], [2, 0, 3, 1],
			[], []]},
	{"capacity": 4, "containers": [[0, 1, 2, 0], [1, 2, 0, 1], [2, 0, 1, 2], [], []],
			"hidden": [3, 3, 3, 0, 0]},
	{"capacity": 4, "containers": [[0, 1, 2, 3], [3, 2, 1, 0], [1, 3, 0, 2], [2, 0, 3, 1],
			[], [], []], "locked": [false, false, false, false, false, false, true]},
]
