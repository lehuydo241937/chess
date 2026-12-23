## Where a piece can walk and what it can hit. The pattern names used here are the
## "move" and "attack" values in piece_config.json.
class_name MoveFunctions
extends RefCounted

const ORTHO := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
const DIAG := [Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]
const ALL8 := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]
const JUMPS := [Vector2i(1, 2), Vector2i(2, 1), Vector2i(-1, 2), Vector2i(-2, 1), Vector2i(1, -2), Vector2i(2, -1), Vector2i(-1, -2), Vector2i(-2, -1)]
const FAR := 32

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

## {"moves": cells it may walk to, "attacks": cells it may strike}
## For pieces covering several squares the cells are where its anchor would go.
static func options(s: GameState, u: UnitState) -> Dictionary:
	var moves: Array = []
	var attacks: Array = []
	if u.form == "egg":
		return {"moves": moves, "attacks": attacks}
	if u.offsets.size() > 1 or u.form == "helling":
		_mass(s, u, moves, attacks)
		return {"moves": moves, "attacks": attacks}
	var mp := move_pattern(u)
	var ap := attack_pattern(u)
	if mp == ap:
		_pattern(s, u, mp, moves, attacks)
	else:
		_pattern(s, u, mp, moves, [])
		_pattern(s, u, ap.trim_suffix("_shot") if ap != "pawn_shot" else ap, [], attacks)
	if not u.items.is_empty():
		if "winged_boots" in u.items:
			_jump(s, u, ALL8, moves, attacks)
		if "jump_jets" in u.items:
			_jump(s, u, JUMPS, moves, attacks)
	return {"moves": moves, "attacks": attacks}

static func _pattern(s: GameState, u: UnitState, pattern: String, moves: Array, attacks: Array) -> void:
	var reach := 2 if u.form == "thrall" else FAR
	match pattern:
		"none":
			pass
		"pawn":
			_pawn(s, u, moves, attacks)
		"pawn_shot":
			var f := forward(u.side)
			_slide(s, u, [Vector2i(0, f), Vector2i(1, f), Vector2i(-1, f)], 2, moves, attacks)
		"rook":
			_slide(s, u, ORTHO, reach, moves, attacks)
		"bishop":
			_slide(s, u, DIAG, reach, moves, attacks)
		"queen":
			_slide(s, u, ALL8, reach, moves, attacks)
		"queen_2":
			_slide(s, u, ALL8, 2, moves, attacks)
		"knight":
			_jump(s, u, JUMPS, moves, attacks)
		"step_1":
			_jump(s, u, ALL8, moves, attacks)
		"king":
			_jump(s, u, ALL8, moves, attacks)
			_castle(s, u, moves)
		"dragon":
			for i in [1, 2, 3]:
				for d in ALL8:
					_land(s, u, u.pos + d * i, moves, attacks)
		_:
			push_error("Unknown movement pattern: " + pattern)

static func _land(s: GameState, u: UnitState, c: Vector2i, moves: Array, attacks: Array) -> void:
	if not s.tiles.has(c):
		return
	var id: int = s.grid.get(c, 0)
	if id == 0:
		if not c in moves:
			moves.append(c)
	elif s.units[id].side != u.side and not c in attacks:
		attacks.append(c)

static func _jump(s: GameState, u: UnitState, steps: Array, moves: Array, attacks: Array) -> void:
	for d in steps:
		_land(s, u, u.pos + d, moves, attacks)

static func _slide(s: GameState, u: UnitState, dirs: Array, reach: int, moves: Array, attacks: Array) -> void:
	var scoped: bool = "longscope" in u.items
	for d in dirs:
		var c: Vector2i = u.pos
		var passed := false
		for i in reach:
			c += d
			if not s.tiles.has(c):
				break
			var id: int = s.grid.get(c, 0)
			if id == 0:
				if not passed:
					moves.append(c)
				continue
			if s.units[id].side != u.side:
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
		elif s.en_passant.has(c):
			var passed: UnitState = s.units.get(s.en_passant[c])
			if passed != null and passed.side != u.side and passed.pos == c - f:
				attacks.append(c)

static func _castle(s: GameState, u: UnitState, moves: Array) -> void:
	if u.has_moved:
		return
	for corner in [0, 7]:
		var rook: UnitState = s.unit_at(Vector2i(corner, u.pos.y))
		if rook == null or rook.base != "Rook" or rook.side != u.side or rook.has_moved or rook.form == "thrall" or abs(corner - u.pos.x) < 3:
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

## Enemy units that striking `to` would hit.
static func victims(s: GameState, u: UnitState, to: Vector2i) -> Array:
	if u.offsets.size() == 1 and u.form != "helling":
		var t: UnitState = s.unit_at(to)
		if t == null and s.en_passant.has(to):
			t = s.units.get(s.en_passant[to])
		return [t] if t != null else []
	var out: Array = []
	for o in u.offsets:
		var t: UnitState = s.unit_at(to + o)
		if t != null and t.side != u.side and not t in out:
			out.append(t)
	return out
