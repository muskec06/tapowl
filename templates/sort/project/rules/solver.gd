# SPDX-License-Identifier: AGPL-3.0-or-later
# Sort solver: weighted A* over container states with canonical keys (container order
# does not matter), pruning useless moves. Headless, deterministic, node budget.
# solve(state) -> {"solved": bool, "moves": [Vector2i], "nodes": int, "reason": String}
extends RefCounted

const WEIGHT := 2


## Items the top run of `from` can move onto `to` (0 when the move is illegal).
static func amount(containers: Array, capacity: int, locked: Array, from: int, to: int) -> int:
	if from == to or locked[from] or locked[to]:
		return 0
	var src: Array = containers[from]
	var dst: Array = containers[to]
	if src.is_empty() or dst.size() >= capacity:
		return 0
	var color: int = src.back()
	if not dst.is_empty() and dst.back() != color:
		return 0
	var run := 0
	for i in range(src.size() - 1, -1, -1):
		if src[i] != color:
			break
		run += 1
	return mini(run, capacity - dst.size())


static func key(containers: Array, locked: Array, canonical := true) -> String:
	var parts := PackedStringArray()
	for i in containers.size():
		var s := "#" if locked[i] else ""
		for x in containers[i]:
			s += char(65 + x)
		parts.append(s)
	if canonical:
		parts.sort()
	return "|".join(parts)


static func is_solved(containers: Array, capacity: int) -> bool:
	for c in containers:
		if c.is_empty():
			continue
		if c.size() != capacity:
			return false
		for x in c:
			if x != c[0]:
				return false
	return true


static func heuristic(containers: Array) -> int:
	var h := 0
	var spread := {}
	for c in containers:
		for i in c.size():
			if i > 0 and c[i] != c[i - 1]:
				h += 1
		var seen := {}
		for x in c:
			seen[x] = true
		for x in seen:
			spread[x] = spread.get(x, 0) + 1
	for x in spread:
		h += spread[x] - 1
	return h


static func solve(state: Dictionary, budget := 20000) -> Dictionary:
	var capacity: int = state.capacity
	var locked: Array = state.locked
	var start: Array = state.containers.duplicate(true)
	var start_key := key(start, locked)
	var nodes := {start_key: {"c": start, "g": 0, "parent": "", "move": null}}
	var heap := []  # [f, tie, key]
	var tie := 0
	_push(heap, [WEIGHT * heuristic(start), tie, start_key])
	var closed := {}
	while not heap.is_empty():
		var top: Array = _pop(heap)
		var k: String = top[2]
		if closed.has(k):
			continue
		closed[k] = true
		var node: Dictionary = nodes[k]
		if is_solved(node.c, capacity):
			return {"solved": true, "moves": _path(nodes, k), "nodes": closed.size(), "reason": ""}
		if closed.size() >= budget:
			return {"solved": false, "moves": [], "nodes": closed.size(), "reason": "budget"}
		var cs: Array = node.c
		var n := cs.size()
		for from in n:
			for to in n:
				var amt := amount(cs, capacity, locked, from, to)
				if amt == 0:
					continue
				var src: Array = cs[from]
				# Pruning: moving a whole one-color container onto an empty one changes nothing.
				if amt == src.size() and cs[to].is_empty():
					continue
				var next := cs.duplicate()
				var a: Array = src.duplicate()
				var b: Array = cs[to].duplicate()
				for i in amt:
					b.append(a.pop_back())
				next[from] = a
				next[to] = b
				var nk := key(next, locked)
				var g: int = node.g + 1
				if closed.has(nk) or (nodes.has(nk) and nodes[nk].g <= g):
					continue
				nodes[nk] = {"c": next, "g": g, "parent": k, "move": Vector2i(from, to)}
				tie += 1
				_push(heap, [g + WEIGHT * heuristic(next), tie, nk])
	return {"solved": false, "moves": [], "nodes": closed.size(), "reason": "unsolvable"}


static func _path(nodes: Dictionary, k: String) -> Array:
	var moves := []
	while nodes[k].parent != "":
		moves.push_front(nodes[k].move)
		k = nodes[k].parent
	return moves


static func _push(heap: Array, item: Array) -> void:
	heap.append(item)
	var i := heap.size() - 1
	while i > 0:
		var p := (i - 1) / 2
		if _less(heap[i], heap[p]):
			var t = heap[i]
			heap[i] = heap[p]
			heap[p] = t
			i = p
		else:
			break


static func _pop(heap: Array) -> Array:
	var top: Array = heap[0]
	var last: Array = heap.pop_back()
	if not heap.is_empty():
		heap[0] = last
		var i := 0
		while true:
			var l := 2 * i + 1
			var r := l + 1
			var m := i
			if l < heap.size() and _less(heap[l], heap[m]):
				m = l
			if r < heap.size() and _less(heap[r], heap[m]):
				m = r
			if m == i:
				break
			var t = heap[i]
			heap[i] = heap[m]
			heap[m] = t
			i = m
	return top


static func _less(a: Array, b: Array) -> bool:
	return a[0] < b[0] or (a[0] == b[0] and a[1] < b[1])
