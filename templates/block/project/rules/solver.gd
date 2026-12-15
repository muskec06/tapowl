# SPDX-License-Identifier: AGPL-3.0-or-later
# Block puzzle solver: backtracking that always covers the first empty cell (row by row),
# so each piece orientation has one possible anchor there. Identical unplaced pieces are
# tried once per node, and an empty region smaller than every unplaced piece cuts the
# branch. solve(state, budget) -> {solved, moves, nodes, backtracks}; moves are rules
# actions Vector4i(piece, x, y, rot) that finish the board from the given state.
extends RefCounted

const Shapes := preload("res://rules/shapes.gd")
const EMPTY := -1


static func solve(state: Dictionary, budget := 50000) -> Dictionary:
	var ctx := {"w": state.width, "h": state.height, "cells": state.cells.duplicate(),
			"budget": budget, "nodes": 0, "backtracks": 0, "moves": [], "options": []}
	var free := 0
	for c in ctx.cells:
		if c == EMPTY:
			free += 1
	var need := 0
	var unplaced := []
	for i in state.pieces.size():
		var opts := []
		for rot in Shapes.orientations(state.pieces[i], state.rotate):
			opts.append([rot, Shapes.rotated(state.pieces[i], rot)])
		ctx.options.append(opts)
		if state.placed[i] == Vector3i(-1, -1, -1):
			unplaced.append(i)
			need += state.pieces[i].size()
	if need != free:
		return {"solved": false, "moves": [], "nodes": 0, "backtracks": 0}
	var solved := _search(ctx, unplaced, state.pieces)
	return {"solved": solved, "moves": ctx.moves if solved else [], "nodes": ctx.nodes,
			"backtracks": ctx.backtracks}


static func _search(ctx: Dictionary, unplaced: Array, pieces: Array) -> bool:
	var target: int = ctx.cells.find(EMPTY)
	if target < 0:
		return unplaced.is_empty()
	if ctx.nodes >= ctx.budget or not _regions_ok(ctx, unplaced, pieces):
		return false
	var w: int = ctx.w
	var t := Vector2i(target % w, target / w)
	var tried := []
	for i in unplaced:
		if tried.has(pieces[i]):
			continue
		tried.append(pieces[i])
		for opt in ctx.options[i]:
			var shape: Array = opt[1]
			var at: Vector2i = t - shape[0]
			if not _fits(ctx, shape, at):
				continue
			ctx.nodes += 1
			_mark(ctx, shape, at, i)
			ctx.moves.append(Vector4i(i, at.x, at.y, opt[0]))
			var rest := unplaced.duplicate()
			rest.erase(i)
			if _search(ctx, rest, pieces):
				return true
			ctx.moves.pop_back()
			_mark(ctx, shape, at, EMPTY)
			ctx.backtracks += 1
			if ctx.nodes >= ctx.budget:
				return false
	return false


static func _fits(ctx: Dictionary, shape: Array, at: Vector2i) -> bool:
	var w: int = ctx.w
	for c in shape:
		var p: Vector2i = at + c
		if p.x < 0 or p.y < 0 or p.x >= w or p.y >= ctx.h or ctx.cells[p.y * w + p.x] != EMPTY:
			return false
	return true


static func _mark(ctx: Dictionary, shape: Array, at: Vector2i, value: int) -> void:
	var w: int = ctx.w
	for c in shape:
		var p: Vector2i = at + c
		ctx.cells[p.y * w + p.x] = value


## Every connected empty region can hold at least the smallest unplaced piece.
static func _regions_ok(ctx: Dictionary, unplaced: Array, pieces: Array) -> bool:
	var smallest := 1 << 30
	for i in unplaced:
		smallest = mini(smallest, pieces[i].size())
	var w: int = ctx.w
	var h: int = ctx.h
	var seen := {}
	for start in ctx.cells.size():
		if ctx.cells[start] != EMPTY or seen.has(start):
			continue
		var size := 0
		var stack := [start]
		seen[start] = true
		while not stack.is_empty():
			var i: int = stack.pop_back()
			size += 1
			var x := i % w
			var y := i / w
			for n in [i - 1 if x > 0 else -1, i + 1 if x < w - 1 else -1,
					i - w if y > 0 else -1, i + w if y < h - 1 else -1]:
				if n >= 0 and not seen.has(n) and ctx.cells[n] == EMPTY:
					seen[n] = true
					stack.append(n)
		if size < smallest:
			return false
	return true
