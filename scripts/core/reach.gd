## Which squares around a piece something is about: the small maps in the piece panel, on cards
## and in the compendium. All squares count from the anchor of the piece, forward for White is +y.
##
## A map is {"cells": {square: kind}, "also": [squares], "arrows": [[from, to], ...]}, or empty
## if the text has nothing to do with squares. Kinds:
##   move    it can go there          foe     enemies there are hit
##   both    it can go or strike      friend  allies there are helped
##   new     something appears there  scrap   Scrap there is used
##   king    the King may be there    aim     an example of a target; "also" is hit with it
class_name Reach
extends RefCounted

const ONE := [Vector2i.ZERO]
## How far moves without an end are drawn.
const VIEW := 4
const UP := Vector2i(0, 1)

static var _moves := {}  ## what a piece looks like -> its map

static func _map(cells: Dictionary, also: Array = [], arrows: Array = []) -> Dictionary:
	return {"cells": cells, "also": also, "arrows": arrows}

static func _of_kind(cells: Array, kind: String) -> Dictionary:
	var out := {}
	for c in cells:
		out[c] = kind
	return out

static func _far(offsets: Array, c: Vector2i) -> int:
	var best := 99
	for o in offsets:
		best = mini(best, GameState.dist(o, c))
	return best

## Every square up to `reach` away from the body.
static func around(offsets: Array, reach: int) -> Array:
	var out: Array = []
	for o in offsets:
		for x in range(-reach, reach + 1):
			for y in range(-reach, reach + 1):
				var c: Vector2i = o + Vector2i(x, y)
				if not c in offsets and not c in out:
					out.append(c)
	return out

## Straight lines in all eight directions from every square of the body.
static func lines(offsets: Array, reach: int) -> Array:
	var out: Array = []
	for o in offsets:
		for d in MoveFunctions.ALL8:
			if offsets.has(o + d):
				continue
			for i in range(1, reach + 1):
				var c: Vector2i = o + d * i
				if not c in out:
					out.append(c)
	return out

## The square straight ahead of the body, `n` away.
static func _ahead(offsets: Array, n: int, side: int) -> Vector2i:
	var f := UP * MoveFunctions.forward(side)
	var c := Vector2i.ZERO
	while offsets.has(c + f):
		c += f
	return c + f * n

## Arrows from the squares beside the body to one further away.
static func _outwards(offsets: Array) -> Array:
	var out: Array = []
	for c in around(offsets, 1):
		var from: Vector2i = offsets[0]
		for o in offsets:
			if GameState.dist(o, c) == 1:
				from = o
		out.append([c, c + (c - from).sign()])
	return out

static func of_skill(u: UnitState, id: String) -> Dictionary:
	var d: Dictionary = GameData.skills[id]
	var body := u.offsets
	var reach := int(d.range)
	match id:
		"fortify", "join":
			return _map(_of_kind(around(body, 1), "friend"))
		"roar":
			return _map(_of_kind(around(body, 1), "foe"), [], _outwards(body))
		"dragon_fist":
			var hit := _ahead(body, 1, u.side)
			return _map(_of_kind(around(body, 1), "foe"), [], [[hit, _ahead(body, 2, u.side)]])
		"spore_burst":
			var cells := _of_kind(around(body, reach), "foe")
			var at := _ahead(body, reach, u.side)
			cells[at] = "aim"
			return _map(cells, around([at], 1).filter(func(c): return not c in body))
		"magnet":
			return _map(_of_kind(lines(body, reach), "foe"), [], [[_ahead(body, reach, u.side), _ahead(body, 1, u.side)]])
		"rocket_dash":
			return _map(_of_kind(lines(body, reach), "foe"), [], [[_ahead(body, 0, u.side), _ahead(body, reach - 1, u.side)]])
	match d.target:
		"enemy", "self_near_enemy":
			return _map(_of_kind(around(body, reach), "foe"))
		"enemy_line", "enemy_line_clear":
			return _map(_of_kind(lines(body, reach), "foe"))
		"ally", "ally_hurt", "ally_part":
			return _map(_of_kind(around(body, reach), "friend"))
		"empty":
			return _map(_of_kind(around(body, reach), "new"))
		"self_near_scrap":
			return _map(_of_kind(around(body, reach), "scrap"))
	return {}

static func of_role(role: String, offsets := ONE) -> Dictionary:
	return _map(_of_kind(around(offsets, 1), "friend")) if role == "Tanker" else {}

static func of_card(card: String, offsets := ONE, side := 0) -> Dictionary:
	match card:
		"war_banner":
			return _map(_of_kind(around(offsets, 1), "friend"))
		"winged_boots":
			return _map(_of_kind(around(offsets, 1), "both"))
		"jump_jets":
			var cells: Array = []
			for o in offsets:
				for j in MoveFunctions.JUMPS:
					if not o + j in offsets and not o + j in cells:
						cells.append(o + j)
			return _map(_of_kind(cells, "both"))
		"longscope":
			var hit := _of_kind([_ahead(offsets, 1, side), _ahead(offsets, 3, side)], "foe")
			hit[_ahead(offsets, 2, side)] = "block"
			return _map(hit, [], [[_ahead(offsets, 1, side), _ahead(offsets, 3, side)]])
		"scrap_magnet", "scrap_drop":
			return _map(_of_kind(around(offsets, 1), "scrap"))
		"minefield":
			var at := _ahead(offsets, 1, side)
			return _map({at: "aim"}, around([at], 1).filter(func(c): return not c in offsets))
		"backdraft":
			return _map(_of_kind(around(offsets, 1), "foe"))
		"royal_switch":
			return _map(_of_kind(around(offsets, 2), "king"))
		"infest", "wyrmfire":
			return _map(_of_kind(around(offsets, int(GameData.cards[card].reach)), "foe"))
		"brood_surge":
			return _map(_of_kind(around(offsets, 1), "new"))
	return {}

## Where the piece could go and strike if nothing but its target were around. Asks the rules
## themselves, so items and strange bodies are always right.
static func of_moves(s: GameState, u: UnitState) -> Dictionary:
	var fresh := not u.has_moved and u.form == "normal" and u.base == "Pawn"
	var key := "%s %s %s %s %d %s %s %s" % [u.form, u.faction, u.base, u.role, u.side, u.offsets, u.items, fresh]
	if _moves.has(key):
		return _moves[key]
	var t := GameState.new()
	for side in 2:
		t.players[side].faction = s.players[side].faction
	var me := u.copy()
	# On the row of its pawns, where the first step may be two squares.
	me.pos = Vector2i(50, 1 if u.side == 0 else 6)
	for c in around(me.offsets, VIEW) + me.offsets:
		t.tiles[me.pos + c] = {"env": "", "level": 0, "owner": 0}
	t.units[me.id] = me
	t.place(me, me.pos)
	var walks := MoveFunctions.by_square(t, me, MoveFunctions.options(t, me).moves)
	var out := {}
	for c in t.tiles:
		if t.grid.has(c):
			continue
		var foe := UnitState.new()
		foe.id = -1
		foe.side = 1 - u.side
		foe.pos = c
		t.units[-1] = foe
		t.grid[c] = -1
		var hit: bool = MoveFunctions.by_square(t, me, MoveFunctions.options(t, me).attacks, true).has(c)
		t.grid.erase(c)
		t.units.erase(-1)
		if walks.has(c) or hit:
			out[c - me.pos] = "both" if hit and walks.has(c) else ("foe" if hit else "move")
	_moves[key] = _map(out)
	return _moves[key]
