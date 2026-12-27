## Where a piece can walk and what it can hit. The pattern names used here are the
## "move" and "attack" values in piece_config.json.
class_name MoveFunctions
extends RefCounted

const ORTHO := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
const DIAG := [Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]
const ALL8 := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]
const JUMPS := [Vector2i(1, 2), Vector2i(2, 1), Vector2i(-1, 2), Vector2i(-2, 1), Vector2i(1, -2), Vector2i(2, -1), Vector2i(-1, -2), Vector2i(-2, -1)]
const FAR := 32
const NOWHERE := Vector2i(9999, 9999)
## What a piece would find on the squares it wants to stand on.
enum {OFF, FREE, FOE, FRIEND}

static func forward(side: int) -> int:
	return 1 if side == 0 else -1

static func move_pattern(u: UnitState) -> String:
	match u.form:
		"hero": return u.config().move
		"egg": return "none"
		"dragon": return "dragon"
		"dragoneye": return "queen_2"
		"husk": return "step_1"
	return u.base.to_lower()

static func attack_pattern(u: UnitState) -> String:
	if u.form == "hero":
		var a: String = u.config().attack
		if a != "as_move":
			return a
	return move_pattern(u)

## Archers strike without leaving their square.
static func is_ranged(u: UnitState) -> bool:
	return u.form == "hero" and u.config().attack.ends_with("_shot")

static func is_rooted(u: UnitState) -> bool:
	return move_pattern(u) == "none"

const ALL_AROUND := ["king", "step_1", "queen", "queen_2", "dragon"]

## Can it go to and strike all 8 squares around it, if nothing is in the way? As a Knight: all its jumps?
static func reaches(u: UnitState, jumps := false) -> bool:
	var patterns := ["knight"] if jumps else ALL_AROUND
	return move_pattern(u) in patterns and attack_pattern(u).trim_suffix("_shot") in patterns

## A big piece hits everything it lands on. Archers and structures strike one square instead.
static func strikes_with_body(u: UnitState) -> bool:
	return u.offsets.size() > 1 and not is_ranged(u) and not is_rooted(u)

## {"moves": cells it may walk to, "attacks": cells it may strike}
## For pieces covering several squares the cells are where its anchor would go.
static func options(s: GameState, u: UnitState) -> Dictionary:
	var moves: Array = []
	var attacks: Array = []
	if u.form == "egg":
		return {"moves": moves, "attacks": attacks}
	if u.form == "helling" or u.form == "megamech":
		_mass(s, u, moves, attacks)
		return {"moves": moves, "attacks": attacks}
	var mp := move_pattern(u)
	var ap := attack_pattern(u)
	var shot := ap.trim_suffix("_shot") if ap != "pawn_shot" else ap
	var single := u.offsets.size() > 1 and not strikes_with_body(u)
	if single:
		_pattern(s, u, mp, moves, [])
		for o in u.offsets:
			_pattern(s, u, shot, [], attacks, u.pos + o)
	elif mp == ap:
		_pattern(s, u, mp, moves, attacks)
	else:
		_pattern(s, u, mp, moves, [])
		_pattern(s, u, shot, [], attacks)
	if not u.items.is_empty():
		for jump in [["winged_boots", ALL8], ["jump_jets", JUMPS]]:
			if not jump[0] in u.items:
				continue
			_jump(s, u, jump[1], moves, [] if single else attacks)
			if single:
				for o in u.offsets:
					_jump(s, u, jump[1], [], attacks, u.pos + o)
	return {"moves": moves, "attacks": attacks}

## What stands where `u` would go if its anchor were on `c`. With `one` only that square
## counts, which is how archers and structures aim.
static func _look(s: GameState, u: UnitState, c: Vector2i, one: bool) -> int:
	if one or u.offsets.size() == 1:
		if not s.tiles.has(c):
			return OFF
		var id: int = s.grid.get(c, 0)
		if id == 0:
			return FREE
		if id == u.id:
			return OFF
		return FRIEND if s.units[id].side == u.side else FOE
	var found := FREE
	for o in u.offsets:
		if not s.tiles.has(c + o):
			return OFF
		var id: int = s.grid.get(c + o, 0)
		if id != 0 and id != u.id:
			if s.units[id].side == u.side:
				found = FRIEND
			elif found == FREE:
				found = FOE
	return found

## `from` is a single square of a big piece to aim from; normally the whole body counts.
static func _pattern(s: GameState, u: UnitState, pattern: String, moves: Array, attacks: Array, from := NOWHERE) -> void:
	var reach := 2 if u.form == "thrall" else FAR
	match pattern:
		"none":
			pass
		"pawn":
			_pawn(s, u, moves, attacks)
		"pawn_shot":
			var f := forward(u.side)
			_slide(s, u, [Vector2i(0, f), Vector2i(1, f), Vector2i(-1, f)], 2, moves, attacks, from)
		"rook":
			_slide(s, u, ORTHO, reach, moves, attacks, from)
		"bishop":
			_slide(s, u, DIAG, reach, moves, attacks, from)
		"queen":
			_slide(s, u, ALL8, reach, moves, attacks, from)
		"queen_2":
			_slide(s, u, ALL8, 2, moves, attacks, from)
		"knight":
			_jump(s, u, JUMPS, moves, attacks, from)
		"step_1":
			_jump(s, u, ALL8, moves, attacks, from)
		"king":
			_jump(s, u, ALL8, moves, attacks)
			_castle(s, u, moves)
		"dragon":
			for i in [1, 2, 3]:
				for d in ALL8:
					_land(s, u, u.pos + d * i, moves, attacks)
		_:
			push_error("Unknown movement pattern: " + pattern)

static func _land(s: GameState, u: UnitState, c: Vector2i, moves: Array, attacks: Array, one := false) -> void:
	var there := _look(s, u, c, one)
	if there == FREE:
		if not c in moves and not c in attacks:  # a free square to attack is a pawn taken in passing
			moves.append(c)
	elif there == FOE and not c in attacks:
		attacks.append(c)

static func _jump(s: GameState, u: UnitState, steps: Array, moves: Array, attacks: Array, from := NOWHERE) -> void:
	var one := from != NOWHERE
	for d in steps:
		_land(s, u, (from if one else u.pos) + d, moves, attacks, one)

static func _slide(s: GameState, u: UnitState, dirs: Array, reach: int, moves: Array, attacks: Array, from := NOWHERE) -> void:
	var one := from != NOWHERE
	var scoped: bool = "longscope" in u.items
	for d in dirs:
		var c: Vector2i = from if one else u.pos
		var passed := false
		for i in reach:
			c += d
			var there := _look(s, u, c, one)
			if there == OFF:
				break
			if there == FREE:
				if not passed:
					moves.append(c)
				continue
			if there == FOE and not c in attacks:
				attacks.append(c)
			if passed or not scoped:
				break
			passed = true

static func _pawn(s: GameState, u: UnitState, moves: Array, attacks: Array) -> void:
	var f := Vector2i(0, forward(u.side))
	var one := u.pos + f
	if s.tiles.has(one) and not s.grid.has(one):
		moves.append(one)
		var two := one + f
		if not u.has_moved and u.pos.y == (1 if u.side == 0 else 6) and s.tiles.has(two) and not s.grid.has(two):
			moves.append(two)
	for dx in [-1, 1]:
		var c: Vector2i = one + Vector2i(dx, 0)
		var id: int = s.grid.get(c, 0)
		if id != 0:
			if s.units[id].side != u.side:
				attacks.append(c)
		elif taken_in_passing(s, u, c) != null:
			attacks.append(c)

## The enemy pawn that `u` takes on the free square `c`, or null. Everybody else, and a pawn that
## comes from straight behind, only steps onto that square.
static func taken_in_passing(s: GameState, u: UnitState, c: Vector2i) -> UnitState:
	if not s.en_passant.has(c) or move_pattern(u) != "pawn" or c.x == u.pos.x:
		return null
	var t: UnitState = s.units.get(s.en_passant[c])
	return t if t != null and t.side != u.side and t.pos == c - Vector2i(0, forward(u.side)) else null

static func _castle(s: GameState, u: UnitState, moves: Array) -> void:
	if u.has_moved:
		return
	for corner in [0, 7]:
		var rook: UnitState = s.unit_at(Vector2i(corner, u.pos.y))
		if rook == null or rook.base != "Rook" or rook.side != u.side or rook.has_moved or rook.form == "thrall" or rook.offsets.size() > 1 or abs(corner - u.pos.x) < 3:
			continue
		var step := signi(corner - u.pos.x)
		var clear := true
		var x := u.pos.x + step
		while x != corner:
			if s.grid.has(Vector2i(x, u.pos.y)):
				clear = false
				break
			x += step
		if clear:
			moves.append(u.pos + Vector2i(step * 2, 0))

## Flocks and the MegaMech shift their whole body one square.
static func _mass(s: GameState, u: UnitState, moves: Array, attacks: Array) -> void:
	for d in ALL8:
		var ok := true
		var enemy := false
		for o in u.offsets:
			var c: Vector2i = u.pos + o + d
			if not s.tiles.has(c):
				ok = false
				break
			var id: int = s.grid.get(c, 0)
			if id == 0 or id == u.id:
				continue
			if s.units[id].side == u.side:
				ok = false
				break
			enemy = true
		if ok:
			(attacks if enemy else moves).append(u.pos + d)

## Which action a click on each square stands for: {square: where the anchor goes}.
## A big piece can be sent to any square it would cover; the shortest way there wins.
## For attacks (`foes`) only the squares of enemies it would hit count.
static func by_square(s: GameState, u: UnitState, cells: Array, foes := false) -> Dictionary:
	var out := {}
	if not strikes_with_body(u) and (foes or u.offsets.size() == 1):
		for c in cells:
			out[c] = c
		return out
	for to in cells:
		var way: int = (to - u.pos).length_squared()
		for o in u.offsets:
			var c: Vector2i = to + o
			var id: int = s.grid.get(c, 0)
			if id == u.id or (foes and (id == 0 or s.units[id].side == u.side)):
				continue
			if not out.has(c) or way < (out[c] - u.pos).length_squared():
				out[c] = to
	return out

## Enemy units that striking `to` would hit.
static func victims(s: GameState, u: UnitState, to: Vector2i) -> Array:
	if not strikes_with_body(u) and u.form != "helling":
		var t: UnitState = s.unit_at(to)
		if t == null:
			t = taken_in_passing(s, u, to)
		return [t] if t != null and t.side != u.side else []
	var out: Array = []
	for o in u.offsets:
		var t: UnitState = s.unit_at(to + o)
		if t != null and t.side != u.side and not t in out:
			out.append(t)
	return out
