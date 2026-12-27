## The whole match as pure data plus the rules that change it. It knows nothing
## about nodes, so the computer player and the tests can run it on their own.
##
## Everything goes through apply(action):
##   {"t": "move",  "id", "to"}
##   {"t": "skill", "id", "skill", "to"}
##   {"t": "card",  "card", "to", "section"}
##   {"t": "end"}
## Each change is also written to `events`, which the 3D view plays back.
class_name GameState
extends RefCounted

const AP_PER_TURN := 3
const FIRST_TURN_AP := 2
const MANA_GROWTH_CAP := 10
const MANA_CAP := 12
const HAND_LIMIT := 8
const DRAW_TURN := 150
const RESPAWN_TURNS := 2
const LAND_WAKES_EVERY := 2  ## turns: when Eldritch land infects and spawns
const FLOCK_LIMIT := 6
const SHIELD_LIMIT := 4
const PART_HP := 3
const TIER_AT := [3, 7, 12]
const BACK_RANK := ["Rook", "Knight", "Bishop", "Queen", "King", "Bishop", "Knight", "Rook"]
## Traps that make an attack do nothing.
const STOPS := ["counter_sigil", "emp"]
## Which MegaMech square holds which part.
const PART_ORDER := ["Tanker", "Fighter", "Archer", "Supporter"]

var units: Dictionary = {}       ## id -> UnitState
var grid: Dictionary = {}        ## cell -> id
var tiles: Dictionary = {}       ## cell -> {env, level, owner}
var scrap: Dictionary = {}       ## cell -> amount
var en_passant: Dictionary = {}  ## skipped cell -> pawn id
var players: Array[PlayerState] = [PlayerState.new(), PlayerState.new()]
var turn := 0
var turn_number := 1
var winner := -1
var is_draw := false
var next_id := 1
var rng_state := 1

var events: Array[Dictionary] = []
var recording := true
var _shares_units := false

# --- Setup ---------------------------------------------------------------

static func blank(factions: Array) -> GameState:
	var s := GameState.new()
	for side in 2:
		s.players[side].faction = factions[side]
	for x in 8:
		for y in 8:
			s.tiles[Vector2i(x, y)] = {"env": "", "level": 0, "owner": 0 if y < 4 else 1}
	return s

static func new_match(factions: Array, styles: Array, match_seed: int) -> GameState:
	var s := blank(factions)
	s.rng_state = (match_seed & 0x7fffffff) | 1
	for x in 8:
		s.add_piece(0, BACK_RANK[x], Vector2i(x, 0))
		s.add_piece(0, "Pawn", Vector2i(x, 1))
		s.add_piece(1, "Pawn", Vector2i(x, 6))
		s.add_piece(1, BACK_RANK[x], Vector2i(x, 7))
	for side in 2:
		var p := s.players[side]
		p.style = styles[side]
		p.deck = s.shuffled(GameData.deck_list(factions[side], styles[side]))
		for i in 4 + side:
			s.draw(side)
	s.players[0].max_mana = 1
	s.players[0].mana = 1
	s.players[0].ap = FIRST_TURN_AP
	s.events.clear()
	return s

func clone() -> GameState:
	var s := GameState.new()
	for id in units:
		s.units[id] = units[id].copy()
	s.grid = grid.duplicate()
	s.tiles = tiles
	s.scrap = scrap
	s.en_passant = en_passant
	s.players = [players[0].copy(), players[1].copy()]
	s.turn = turn
	s.turn_number = turn_number
	s.winner = winner
	s.is_draw = is_draw
	s.next_id = next_id
	s.rng_state = rng_state
	s.recording = false
	return s

## A copy for searching: it shares its pieces with this state until an action changes
## them. Only safe while this state itself stays as it is.
func clone_light() -> GameState:
	var s := GameState.new()
	s.units = units.duplicate()
	s._shares_units = true
	s.grid = grid.duplicate()
	s.tiles = tiles
	s.scrap = scrap
	s.en_passant = en_passant
	s.players = [players[0].copy(), players[1].copy()]
	s.turn = turn
	s.turn_number = turn_number
	s.winner = winner
	s.is_draw = is_draw
	s.next_id = next_id
	s.rng_state = rng_state
	s.recording = false
	return s

func _own_all() -> void:
	if _shares_units:
		_shares_units = false
		for id in units:
			units[id] = units[id].copy()

## A copy holding only what `side` may know: enemy traps are gone, enemy cards are
## unknown and dice are rerolled. The computer player thinks on one of these.
func clone_seen_by(side: int, salt: int) -> GameState:
	var s := clone()
	s.rng_state = (rng_state ^ (salt * 7919)) & 0x7fffffff | 1
	for u in s.units.values():
		if u.side == side:
			continue
		u.slots = u.slots.filter(func(c): return GameData.cards[c].type != "Trap")
		if not u.parts.is_empty():
			u.parts = u.parts.map(func(p): return {"role": p.role, "hp": p.hp, "max": p.max, "trap": ""})
		u.stowed = u.stowed.filter(func(c): return GameData.cards[c].type != "Trap")
	var foe := s.players[1 - side]
	foe.hand = []
	foe.deck = []
	foe.discard = []
	s.players[side].deck = s.shuffled(s.players[side].deck)
	return s

func add_piece(side: int, base: String, pos: Vector2i) -> UnitState:
	var u := UnitState.new()
	u.id = next_id
	next_id += 1
	u.side = side
	u.base = base
	u.faction = players[side].faction
	u.pos = pos
	units[u.id] = u
	grid[pos] = u.id
	return u

func add_hero(side: int, base: String, role: String, pos: Vector2i) -> UnitState:
	var u := add_piece(side, base, pos)
	make_hero(u, role)
	return u

func make_hero(u: UnitState, role: String) -> void:
	u.form = "hero"
	u.role = role
	grow(u, GameData.shape(u.faction, u.base, role, u.side))
	u.lives = 1 if is_host(u) else 0
	refresh_hp(u)

# --- Queries -------------------------------------------------------------

func unit_at(c: Vector2i) -> UnitState:
	return units.get(grid.get(c, 0))

func cells_of(u: UnitState) -> Array:
	return u.offsets.map(func(o): return u.pos + o)

func king_of(side: int) -> UnitState:
	for u in units.values():
		if u.base == "King" and u.side == side:
			return u
	return null

func is_free(c: Vector2i) -> bool:
	return tiles.has(c) and not grid.has(c)

## Is there room for the whole body with its anchor on `c`?
func fits(u: UnitState, c: Vector2i) -> bool:
	for o in u.offsets:
		if not tiles.has(c + o) or grid.get(c + o, u.id) != u.id:
			return false
	return true

# --- Big pieces ----------------------------------------------------------

## Where a stepping-aside friend looks for a place, best first. Forward is +y.
const ASIDE := [
	Vector2i(0, 1), Vector2i(-1, 1), Vector2i(1, 1), Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(-1, -1), Vector2i(1, -1),
	Vector2i(0, 2), Vector2i(-1, 2), Vector2i(1, 2), Vector2i(-2, 2), Vector2i(2, 2), Vector2i(-2, 1), Vector2i(2, 1), Vector2i(-2, 0), Vector2i(2, 0),
	Vector2i(0, -2), Vector2i(-1, -2), Vector2i(1, -2), Vector2i(-2, -1), Vector2i(2, -1), Vector2i(-2, -2), Vector2i(2, -2),
]

## How `u` could grow into `shape` while keeping the square it stands on: {"at": anchor,
## "aside": [[id, square], ...]} with as few friends as possible stepping aside. Empty if
## it cannot. Enemies, the King, structures and other big pieces do not make room.
func room_for(u: UnitState, shape: Array) -> Dictionary:
	if shape.size() == 1:
		return {"at": u.pos, "aside": []}
	var best := {}
	for o in shape:
		var body: Array = []
		for p in shape:
			body.append(u.pos - o + p)
		var aside = _make_way(u, body)
		if aside != null and (best.is_empty() or aside.size() < best.aside.size()):
			best = {"at": u.pos - o, "aside": aside}
	return best

func _make_way(u: UnitState, body: Array):
	var out: Array = []
	var taken: Array = body.duplicate()
	for c in body:
		if not tiles.has(c):
			return null
		var t := unit_at(c)
		if t == null or t.id == u.id:
			continue
		if t.side != u.side or t.base == "King" or t.offsets.size() > 1 or MoveFunctions.is_rooted(t):
			return null
		var f := MoveFunctions.forward(t.side)
		var to = null
		for d in ASIDE:
			var there: Vector2i = t.pos + Vector2i(d.x, d.y * f)
			if is_free(there) and not there in taken and not (t.base == "Pawn" and there.y == (7 if t.side == 0 else 0)):
				to = there
				break
		if to == null:
			return null
		taken.append(to)
		out.append([t.id, to])
	return out

## Spreads a unit over more squares. It stays as it is when there is no room.
func grow(u: UnitState, shape: Array) -> bool:
	if shape.size() == u.offsets.size():
		return true
	var room := room_for(u, shape)
	if room.is_empty():
		return false
	for step in room.aside:
		step_to(units[step[0]], step[1], "aside")
	_clear_cells(u)
	u.offsets = shape
	place(u, room.at)
	return true

## Back to a single square.
func shrink(u: UnitState) -> void:
	if u.offsets.size() == 1:
		return
	_clear_cells(u)
	u.offsets = [Vector2i.ZERO]
	place(u, u.pos)

func _clear_cells(u: UnitState) -> void:
	for o in u.offsets:
		if grid.get(u.pos + o, 0) == u.id:
			grid.erase(u.pos + o)

static func dist(a: Vector2i, b: Vector2i) -> int:
	return maxi(absi(a.x - b.x), absi(a.y - b.y))

func unit_dist(u: UnitState, c: Vector2i) -> int:
	var best := 99
	for o in u.offsets:
		best = mini(best, dist(u.pos + o, c))
	return best

func units_dist(a: UnitState, b: UnitState) -> int:
	var best := 99
	for o in b.offsets:
		best = mini(best, unit_dist(a, b.pos + o))
	return best

## Units of `side` within `reach` squares of `u`, nearest first, without `u`.
func near(u: UnitState, side: int, reach: int) -> Array:
	var found: Array = []
	for t in units.values():
		if t.side == side and t.id != u.id and units_dist(u, t) <= reach:
			found.append(t)
	found.sort_custom(func(a, b):
		var da := units_dist(u, a)
		var db := units_dist(u, b)
		return da < db if da != db else a.id < b.id)
	return found

func free_cells_around(u: UnitState) -> Array:
	var out: Array = []
	for o in u.offsets:
		for d in MoveFunctions.ALL8:
			var c: Vector2i = u.pos + o + d
			if is_free(c) and not c in out:
				out.append(c)
	return out

## Eldritch Archers and Fighters: weak bodies that come back and spread the Virus.
func is_host(u: UnitState) -> bool:
	return u.form == "hero" and u.faction == "Eldritch Pact" and u.base != "King" and (u.role == "Archer" or u.role == "Fighter")

func has_aether() -> bool:
	return players[0].faction == "Aether-Mech" or players[1].faction == "Aether-Mech"

func max_hp_of(u: UnitState) -> int:
	if u.base == "King" or u.form == "thrall":
		return 1
	if u.form == "helling":
		return u.offsets.size()
	if u.form == "husk":
		return u.max_hp
	var n := 1
	if u.form == "hero":
		n = int(u.config().hp)
		if u.base == "Rook":
			n += 1
		if players[u.side].tier >= 1:
			n += 1
		if players[u.side].dragon_eye:
			n += 1
		if u.evolved:
			n += 1
	return n + u.items.count("plate_armor")

func damage_of(u: UnitState) -> int:
	var p := players[u.side]
	var d := 1
	match u.form:
		"hero":
			d = int(u.config().damage)
			if p.tier >= 3:
				d += 1
			if p.dragon_eye:
				d += 1
			if u.evolved:
				d += 1
			if u.base != "King":
				var k := king_of(u.side)
				if k != null and k.form == "hero" and k.role == "Fighter":
					d += 1
		"helling":
			d = 1 + u.offsets.size() / 2
		"dragon", "dragoneye", "megamech":
			d = 2
	d += u.next_bonus + u.items.count("iron_sword") + u.slots.count("rune_might")
	if p.war_cry:
		d += 1
	for t in units.values():
		if t.side == u.side and t.id != u.id and "war_banner" in t.items and units_dist(t, u) == 1:
			d += 1
			break
	return d

func threatens_king(u: UnitState) -> bool:
	if u.stunned > 0:
		return false
	for c in MoveFunctions.options(self, u).attacks:
		for t in MoveFunctions.victims(self, u, c):
			if t.base == "King":
				return true
	return false

func king_threatened(side: int) -> bool:
	for u in units.values():
		if u.side != side and threatens_king(u):
			return true
	return false

## Does a hero near the King hold a Royal Switch for him?
func _switch_near(k: UnitState) -> UnitState:
	if k.base == "King" and k.offsets.size() == 1:
		for h in near(k, k.side, 2):
			if "royal_switch" in h.slots and h.offsets.size() == 1 and h.base != "King":
				return h
	return null

## Tries every order of attacks on the King of `side`. Only needed if he may change places on the
## way, because other enemies reach him there.
func _can_fall(side: int) -> bool:
	for u in units.values():
		if u.side == side or not can_act(u):
			continue
		for c in MoveFunctions.options(self, u).attacks:
			if not MoveFunctions.victims(self, u, c).any(func(t): return t.base == "King"):
				continue
			var t := clone_light()
			t.apply({"t": "move", "id": u.id, "to": c})
			if t.winner == 1 - side or (t.winner == -1 and t.players[t.turn].ap > 0 and t._can_fall(side)):
				return true
	return false

## The enemies whose attacks could kill the King of `side` in one turn, or none if his shield,
## scales, parts, guards and traps are enough. Abilities are not counted.
## `attacks` is how many of them they make.
func king_danger(side: int, attacks := AP_PER_TURN) -> Array:
	var k := king_of(side)
	if k == null:
		return []
	var foes: Array = units.values().filter(func(u): return u.side != side and threatens_king(u))
	if not foes.is_empty() and _switch_near(k) != null:
		var t := clone()
		t.turn = 1 - side
		t.players[t.turn].ap = attacks
		for u in t.units.values():
			if u.side == t.turn:
				u.acted = false
				u.extra = 0
				u.free_moves = 0
				u.charge_used = false
		return foes if t._can_fall(side) else []
	var blows: Array = foes.map(func(u): return damage_of(u))
	blows.sort()
	blows.reverse()
	# They have three attacks. The weakest are spent on whatever stops an attack.
	var stopped: int = near(k, side, 1).filter(func(g): return g.form == "hero" and g.role == "Tanker" and g.guard_ready and g.stunned == 0).size()
	stopped += k.slots.filter(func(c): return c in STOPS).size() + k.parts.filter(func(p): return p.trap in STOPS).size()
	blows = blows.slice(0, maxi(0, mini(attacks, blows.size()) - stopped))
	var shield := k.shield
	var armor := k.armor
	var parts: Array = k.parts.map(func(p): return p.hp)
	parts.sort()
	for blow: int in blows:
		var left := maxi(0, blow - shield)
		shield = maxi(0, shield - blow)
		if left == 0:
			continue
		if not parts.is_empty():
			parts[0] -= left
			if parts[0] <= 0:
				parts.remove_at(0)
		elif armor > 0:
			armor -= left
		else:
			return foes
	return []

## The Tanker that will take the next hit for `t`, or null.
func guard_of(t: UnitState) -> UnitState:
	if t.form == "hero" and t.role == "Tanker":
		return null
	for g in near(t, t.side, 1):
		if g.form == "hero" and g.role == "Tanker" and g.base != "King" and g.guard_ready and g.stunned == 0:
			return g
	return null

func skill_list(u: UnitState) -> Array:
	return SkillRules.list(self, u)

## Every legal action for the player whose turn it is, except ending the turn.
func actions() -> Array:
	var out: Array = []
	if winner != -1 or is_draw or not can_go_on():
		return out
	for u in units.values():
		if u.side != turn:
			continue
		if can_move(u):
			var o := MoveFunctions.options(self, u)
			for c in o.attacks:
				out.append({"t": "move", "id": u.id, "to": c, "hit": true})
			for c in o.moves:
				out.append({"t": "move", "id": u.id, "to": c})
		for id in SkillRules.ids(u):
			if SkillRules.why_not(self, u, id) == "":
				for c in SkillRules.targets(self, u, id):
					out.append({"t": "skill", "id": u.id, "skill": id, "to": c})
	var seen := {}
	for card in players[turn].hand:
		if not seen.has(card):
			seen[card] = true
			out.append_array(CardRules.options(self, card))
	return out

func can_act(u: UnitState) -> bool:
	return u.side == turn and not u.acted and u.stunned == 0 and winner == -1

## Whether it can move or attack now, for an action or for free.
func can_move(u: UnitState) -> bool:
	return can_act(u) and (players[turn].ap > 0 or u.free_moves > 0)

## Whether an action or a free move is left this turn.
func can_go_on() -> bool:
	return players[turn].ap > 0 or units.values().any(func(u): return u.free_moves > 0 and can_act(u))

# --- Actions -------------------------------------------------------------

func apply(a: Dictionary) -> bool:
	if winner != -1 or is_draw:
		return false
	if a.t == "move":
		return _move(a.id, a.to)
	_own_all()
	match a.t:
		"skill":
			return SkillRules.use(self, a.id, a.skill, a.to)
		"card":
			return CardRules.play(self, a)
		"end":
			_end_turn()
			return true
	return false

func ev(data: Dictionary) -> void:
	if recording:
		events.append(data)

func _move(id: int, to: Vector2i) -> bool:
	var u: UnitState = units.get(id)
	if u == null or not can_move(u):
		return false
	var o := MoveFunctions.options(self, u)
	if to in o.moves:
		if _shares_units and u.base != "King" and not (u.base == "Pawn" and u.form == "hero"):  # these may move others as well
			u = u.copy()
			units[id] = u
		else:
			_own_all()
			u = units[id]
		_pay_move(u)
		_walk(u, to)
		return true
	if to in o.attacks:
		_own_all()
		u = units[id]
		_pay_move(u)
		_attack(u, to)
		return true
	return false

func _pay_move(u: UnitState) -> void:
	if u.free_moves > 0:
		u.free_moves -= 1
	else:
		players[turn].ap -= 1
	spend_move(u)

## The piece has moved, attacked or done something else instead.
func spend_move(u: UnitState) -> void:
	if u.extra > 0:
		u.extra -= 1
	else:
		u.acted = true
	u.free_moves = mini(u.free_moves, u.extra + int(not u.acted))

## One more move or attack this turn, whether it has made its own already or not.
func grant_move(u: UnitState) -> void:
	if u.acted:
		u.acted = false
	else:
		u.extra += 1

## The same from a card: this one costs no action.
func grant_free_move(u: UnitState) -> void:
	grant_move(u)
	u.free_moves += 1

func _walk(u: UnitState, to: Vector2i) -> void:
	var from := u.pos
	if u.base == "King" and u.offsets.size() == 1 and not u.has_moved and u.form in ["normal", "hero"] and absi(to.x - from.x) == 2 and to.y == from.y:
		var step := signi(to.x - from.x)
		var rook := unit_at(Vector2i(7 if step > 0 else 0, from.y))
		if rook != null:
			var rook_from := rook.pos
			place(rook, from + Vector2i(step, 0))
			rook.has_moved = true
			ev({"e": "move", "id": rook.id, "from": rook_from, "to": rook.pos})
	if u.base == "Pawn" and absi(to.y - from.y) == 2 and MoveFunctions.move_pattern(u) == "pawn":
		en_passant = en_passant.duplicate()
		en_passant[Vector2i(from.x, (from.y + to.y) / 2)] = u.id
	step_to(u, to)

## Moves a unit, tells the view and applies what is on the square. An enemy that is pushed or
## pulled there gets nothing from it: `forced`.
func step_to(u: UnitState, to: Vector2i, how := "move", forced := false) -> void:
	var from := u.pos
	place(u, to)
	u.has_moved = true
	ev({"e": how, "id": u.id, "from": from, "to": to})
	if not forced:
		_arrive(u)

func place(u: UnitState, to: Vector2i) -> void:
	_clear_cells(u)
	u.pos = to
	for o in u.offsets:
		grid[to + o] = u.id

func rebuild_grid() -> void:
	grid.clear()
	for u in units.values():
		for o in u.offsets:
			grid[u.pos + o] = u.id

func _arrive(u: UnitState) -> void:
	if not scrap.is_empty() and u.faction == "Aether-Mech" and (u.form == "hero" or u.form == "megamech"):
		_collect_scrap(u)
	if u.base == "Pawn" and u.form != "thrall" and u.pos.y == (7 if u.side == 0 else 0):
		u.base = "Queen"
		if u.form == "hero":
			grow(u, GameData.shape(u.faction, u.base, u.role, u.side))
		refresh_hp(u)
		ev({"e": "promote", "id": u.id})

func _collect_scrap(u: UnitState) -> void:
	var reach := 1 if "scrap_magnet" in u.items else 0
	var got := 0
	for c in scrap.keys():
		if unit_dist(u, c) <= reach:
			got += scrap[c]
			take_scrap(c)
	if got == 0:
		return
	ev({"e": "scrap_taken", "id": u.id, "n": got})
	if u.form == "megamech":
		mend(u, got)
		return
	u.scrap += got
	mend(u, 1)
	if u.scrap >= 3 and not u.evolved:
		evolve(u)

func evolve(u: UnitState) -> void:
	u.evolved = true
	refresh_hp(u)
	ev({"e": "evolve", "id": u.id})

func add_scrap(c: Vector2i, n: int) -> void:
	scrap = scrap.duplicate()
	scrap[c] = scrap.get(c, 0) + n
	ev({"e": "scrap", "to": c, "n": scrap[c]})

func take_scrap(c: Vector2i) -> int:
	var n: int = scrap.get(c, 0)
	scrap = scrap.duplicate()
	scrap.erase(c)
	ev({"e": "scrap", "to": c, "n": 0})
	return n

# --- Combat --------------------------------------------------------------

## What came of one blow.
enum {SURVIVED, KILLED, GUARD_KILLED, STOPPED}

func _attack(u: UnitState, to: Vector2i) -> void:
	var ranged := MoveFunctions.is_ranged(u)
	var victims := MoveFunctions.victims(self, u, to)
	if victims.size() > 1:  # whoever stops the attack stops it for all of them
		var first := victims.filter(func(t): return _next_trap(t) in STOPS)
		victims = first + victims.filter(func(t): return not t in first)
	var damage := damage_of(u)
	var way := to - u.pos  # a flock that loses members on the way has its anchor elsewhere
	var body := u.offsets.size()
	u.next_bonus = 0
	u.has_moved = true
	ev({"e": "attack", "id": u.id, "to": to, "ranged": ranged, "targets": victims.map(func(t): return t.id)})
	var side := u.side
	var struck: Array = []
	var results: Array = []
	for t in victims:
		var cell: Vector2i = t.pos
		for c in cells_of(t):
			if c == to or (MoveFunctions.strikes_with_body(u) and c - u.pos - way in u.offsets):
				cell = c
				break
		results.append(_strike(u, t, damage - _flock_loss(u, body), cell, struck))
		if winner != -1 or results[-1] == STOPPED:
			break
		if not units.has(u.id) or u.side != side:
			return
	if "vampire_fang" in u.items and not STOPPED in results:
		mend(u, 1)
	if not KILLED in results and not GUARD_KILLED in results:
		return
	if u.base == "Knight" and u.form == "hero" and not u.charge_used:
		u.charge_used = true
		players[side].ap += 1
	if ranged or MoveFunctions.is_rooted(u) or not KILLED in results:
		return
	to = u.pos + way
	for o in u.offsets:
		var id: int = grid.get(to + o, 0)
		if id != 0 and id != u.id:
			return
	step_to(u, to)

## The damage a flock no longer does because it had `body` members when the attack began.
static func _flock_loss(u: UnitState, body: int) -> int:
	return body / 2 - u.offsets.size() / 2 if u.form == "helling" else 0

## One attack against one target, with everything that can interfere. `struck`: who has been hit
## by this attack already; nobody is hit twice.
func _strike(u: UnitState, t: UnitState, damage: int, cell: Vector2i, struck: Array) -> int:
	var h := _switch_near(t)
	if h != null:
		h.slots = _without(h.slots, "royal_switch")
		_swap(h, t)
		ev({"e": "trap", "id": h.id, "card": "royal_switch"})
		t = h
	if t.id in struck:
		return SURVIVED
	struck.append(t.id)
	var body := u.offsets.size()
	var trap := _take_trap(t)
	if trap != "":
		ev({"e": "trap", "id": t.id, "card": trap})
		var side := u.side
		match trap:
			"spike_trap":
				hit(u, 2, "trap", t, u.pos)
			"minefield":
				var beside := near(u, u.side, 1)
				hit(u, 2, "trap", t, u.pos)
				for x in beside:
					hit(x, 2, "trap", t, x.pos)
			"backdraft":
				for x in near(t, 1 - t.side, 1):
					hit(x, 1, "trap", t, x.pos)
			"spore_sac":
				infect(u, 2, t.side)
			"counter_sigil":
				return STOPPED
			"emp":
				u.stunned = 2
				ev({"e": "stun", "id": u.id})
				return STOPPED
		if not units.has(u.id) or u.side != side:
			return SURVIVED
		damage -= _flock_loss(u, body)
	var guard := guard_of(t)
	if guard != null:
		guard.guard_ready = false
		ev({"e": "guard", "id": guard.id, "for": t.id})
		if hit(guard, damage, "attack", u, guard.pos):
			return GUARD_KILLED
		if "parasite_crown" in u.items:
			infect(guard, 1, u.side)
		return SURVIVED
	var thorns: bool = "thorn_mail" in t.items
	var dead := hit(t, damage, "attack", u, cell)
	if not dead and "parasite_crown" in u.items:
		infect(t, 1, u.side)
	if thorns:
		hit(u, 1, "thorn", t, u.pos)
	return KILLED if dead else SURVIVED

func _swap(a: UnitState, b: UnitState) -> void:
	var pa := a.pos
	a.pos = b.pos
	b.pos = pa
	grid[a.pos] = a.id
	grid[b.pos] = b.id
	ev({"e": "swap", "id": a.id, "with": b.id})

## The trap that the next attack on it sets off.
func _next_trap(t: UnitState) -> String:
	for part in t.parts:
		if part.trap != "":
			return part.trap
	for c in t.slots:
		if c != "royal_switch" and GameData.cards[c].type == "Trap":
			return c
	return ""

func _take_trap(t: UnitState) -> String:
	for i in t.parts.size():
		var trap: String = t.parts[i].trap
		if trap != "":
			t.parts = t.parts.duplicate(true)
			t.parts[i].trap = ""
			return trap
	for c in t.slots:
		if c != "royal_switch" and GameData.cards[c].type == "Trap":
			t.slots = _without(t.slots, c)
			return c
	return ""

static func _without(list: Array, value) -> Array:
	var out := list.duplicate()
	out.erase(value)
	return out

## Deals damage. kind is "attack", or "skill"/"trap"/... which cannot touch a bare King.
## Returns true if the unit left the board.
func hit(t: UnitState, amount: int, kind: String, by: UnitState, cell: Vector2i) -> bool:
	if winner != -1 or not units.has(t.id) or amount <= 0:
		return false
	if t.is_bare_king() and kind != "attack":
		return false
	if t.shield > 0:
		var soaked := mini(t.shield, amount)
		t.shield -= soaked
		amount -= soaked
		ev({"e": "blocked", "id": t.id, "n": soaked})
		if amount == 0:
			return false
	if by != null and by.side != t.side and not by.id in t.hitters:
		t.hitters = t.hitters + [by.id]
	if t.form == "megamech":
		_hit_part(t, amount, cell)
		return false
	if t.armor > 0:
		amount = mini(amount, t.armor)
		t.armor -= amount
		ev({"e": "damage", "id": t.id, "n": amount, "at": cell, "scales": true})
		return false
	amount = mini(amount, t.hp)
	t.hp -= amount
	ev({"e": "damage", "id": t.id, "n": amount, "at": cell})
	if t.hp == 0:
		_die(t, by)
		return true
	if t.form == "helling":
		_shrink(t, cell)
	return false

func _shrink(t: UnitState, cell: Vector2i) -> void:
	while t.offsets.size() > t.hp:
		var order: Array = [cell - t.pos]
		for i in range(t.offsets.size() - 1, -1, -1):
			order.append(t.offsets[i])
		for o in order:
			if o in t.offsets and _connected(_without(t.offsets, o)):
				grid.erase(t.pos + o)
				_set_cells(t, _without(t.offsets, o))
				break
	t.max_hp = t.offsets.size()
	ev({"e": "reshape", "id": t.id})

static func _connected(cells: Array) -> bool:
	var open: Array = [cells[0]]
	var seen := {cells[0]: true}
	while not open.is_empty():
		var c: Vector2i = open.pop_back()
		for d in MoveFunctions.ALL8:
			if c + d in cells and not seen.has(c + d):
				seen[c + d] = true
				open.append(c + d)
	return seen.size() == cells.size()

## Sets a new body shape and keeps the anchor on one of its cells.
func _set_cells(t: UnitState, offsets: Array) -> void:
	var anchor: Vector2i = Vector2i.ZERO if Vector2i.ZERO in offsets else offsets[0]
	t.pos += anchor
	t.offsets = offsets.map(func(o): return o - anchor)
	t.offsets.sort_custom(func(a, b): return a == Vector2i.ZERO and b != Vector2i.ZERO)
	for o in t.offsets:
		grid[t.pos + o] = t.id

func _hit_part(t: UnitState, amount: int, cell: Vector2i) -> void:
	var at := t.offsets.find(cell - t.pos)
	var index := 0
	for i in t.parts.size():
		if at >= 0 and t.parts[i].role == PART_ORDER[at]:
			index = i
	t.parts = t.parts.duplicate(true)
	var part: Dictionary = t.parts[index]
	amount = mini(amount, part.hp)
	part.hp -= amount
	ev({"e": "damage", "id": t.id, "n": amount, "at": cell, "part": part.role})
	if part.hp > 0:
		return
	t.parts.remove_at(index)
	t.lost = t.lost + [part.role]
	ev({"e": "part_lost", "id": t.id, "role": part.role})
	if t.parts.is_empty():
		for o in t.offsets:
			grid.erase(t.pos + o)
		t.pos = cell if at >= 0 else t.pos
		t.offsets = [Vector2i.ZERO]
		grid[t.pos] = t.id
		t.form = "hero" if t.role != "" else "normal"
		t.lost = []
		t.items = t.stowed.filter(func(c): return GameData.cards[c].type == "Item")
		t.slots = t.stowed.filter(func(c): return GameData.cards[c].type != "Item")
		t.stowed = []
		ev({"e": "disassemble", "id": t.id})

func remove(u: UnitState) -> void:
	_clear_cells(u)
	units.erase(u.id)

func _die(t: UnitState, by: UnitState) -> void:
	remove(t)
	ev({"e": "death", "id": t.id, "at": t.pos})
	if t.base == "King":
		winner = 1 - t.side
		ev({"e": "win", "side": winner})
		return
	var killer_side := by.side if by != null else 1 - t.side
	var returns := false
	if is_host(t):
		if by != null:
			infect(by, 2, t.side)
		for id in t.hitters:
			if units.has(id) and (by == null or id != by.id):
				infect(units[id], 1, t.side)
		if t.lives > 0:
			returns = true
			var p := players[t.side]
			p.respawns = p.respawns + [{"base": t.base, "role": t.role, "lives": t.lives - 1, "turns": RESPAWN_TURNS}]
	if not t.is_token() and t.form != "thrall":
		if killer_side != t.side:
			gain_mana(killer_side, 1)
		if not returns:
			gain_mana(t.side, 2)
		if has_aether():
			add_scrap(t.pos, 2 if t.form == "hero" else 1)

## The mana this side will start its next turn with, as things stand.
func next_mana(side: int) -> int:
	var p := players[side]
	var n := mini(MANA_CAP, mini(MANA_GROWTH_CAP, p.max_mana + 1) + p.momentum)
	if units.values().any(func(u): return u.side == side and u.form == "hero" and u.role == "Supporter"):
		n = mini(MANA_CAP, n + 1)
	return n

func gain_mana(side: int, n: int) -> void:
	var p := players[side]
	if side == turn:
		p.mana = mini(MANA_CAP, p.mana + n)
	else:
		p.momentum += n

## Kings never change sides, but the infection eats the scales or shell that protect them.
func infect(t: UnitState, n: int, by_side: int) -> void:
	if t.armor > 0 and t.side != by_side:
		n = mini(n, t.armor)
		t.armor -= n
		ev({"e": "damage", "id": t.id, "n": n, "at": t.pos, "scales": true})
		return
	if t.side == by_side or t.base == "King" or t.is_token() or t.form == "thrall" or not units.has(t.id):
		return
	t.infection += n
	ev({"e": "infect", "id": t.id, "n": t.infection})
	if t.infection < infection_limit(t):
		return
	gain_mana(t.side, 2)
	shrink(t)
	t.side = by_side
	t.form = "thrall"
	t.role = ""
	t.items = []
	t.slots = []
	t.hitters = []
	t.cooldowns = {}
	t.infection = 0
	t.lives = 0
	t.shield = 0
	t.next_bonus = 0
	t.evolved = false
	t.hp = 1
	t.max_hp = 1
	t.acted = true
	t.extra = 0
	t.free_moves = 0
	t.fresh = true
	ev({"e": "convert", "id": t.id, "side": by_side})

func infection_limit(t: UnitState) -> int:
	return 5 if t.form == "hero" else 3

# --- Healing and growth --------------------------------------------------

func refresh_hp(u: UnitState) -> void:
	var n := max_hp_of(u)
	u.hp = clampi(u.hp + maxi(0, n - u.max_hp), 1, n)
	u.max_hp = n

func refresh_heroes(side: int) -> void:
	for u in units.values():
		if u.side == side and u.form == "hero":
			refresh_hp(u)

func mend(u: UnitState, n: int) -> void:
	if not units.has(u.id):
		return
	if u.form == "megamech":
		u.parts = u.parts.duplicate(true)
		for part in u.parts:
			var fix := mini(n, part.max - part.hp)
			part.hp += fix
			n -= fix
			if fix > 0:
				ev({"e": "heal", "id": u.id, "n": fix})
		return
	var healed := mini(n, u.max_hp - u.hp)
	if healed > 0:
		u.hp += healed
		ev({"e": "heal", "id": u.id, "n": healed})

func add_shield(u: UnitState, n: int) -> void:
	if u.is_bare_king():
		return
	u.shield = mini(SHIELD_LIMIT, u.shield + n)
	ev({"e": "shield", "id": u.id, "n": u.shield})

func add_research(side: int, n: int) -> void:
	var p := players[side]
	p.research += n
	while p.tier < 3 and p.research >= TIER_AT[p.tier]:
		p.tier += 1
		refresh_heroes(side)
		ev({"e": "tier", "side": side, "tier": p.tier})

func hatch(k: UnitState) -> void:
	k.timer = 0
	k.role = ""
	if k.egg_kind == "wings":
		k.form = "dragon"
		k.armor = 4
		grow(k, GameData.dragon_shape(k.side))
	else:
		k.form = "dragoneye"
		k.armor = 2
		players[k.side].dragon_eye = true
		refresh_heroes(k.side)
	ev({"e": "hatch", "id": k.id, "form": k.form})

func advance_egg(k: UnitState) -> void:
	if k != null and k.form == "egg":
		k.timer -= 1
		if k.timer <= 0:
			hatch(k)

func spawn_helling(side: int, c: Vector2i) -> UnitState:
	var u := add_piece(side, "Helling", c)
	u.form = "helling"
	u.acted = true
	u.fresh = true
	ev({"e": "spawn", "id": u.id})
	return u

# --- Turn flow -----------------------------------------------------------

func _end_turn() -> void:
	for u in units.values():
		if u.side == turn:
			u.stunned = maxi(0, u.stunned - 1)
			u.extra = 0
			u.free_moves = 0
	players[turn].war_cry = false
	turn = 1 - turn
	if turn == 0:
		turn_number += 1
		if turn_number > DRAW_TURN:
			is_draw = true
			ev({"e": "draw_game"})
			return
	_start_turn()

func _start_turn() -> void:
	var p := players[turn]
	p.max_mana = mini(MANA_GROWTH_CAP, p.max_mana + 1)
	p.mana = mini(MANA_CAP, p.max_mana + p.momentum)
	p.momentum = 0
	p.ap = AP_PER_TURN
	ev({"e": "turn", "side": turn})
	for c in en_passant.keys():
		var pawn: UnitState = units.get(en_passant[c])
		if pawn == null or pawn.side == turn:
			en_passant = en_passant.duplicate()
			en_passant.erase(c)
	var king := king_of(turn)
	var inspired := false
	for u in units.values():
		if u.side != turn:
			continue
		u.acted = false
		u.fresh = false
		u.guard_ready = true
		u.charge_used = false
		u.shield = 0
		if not u.cooldowns.is_empty():
			var cd := {}
			for k in u.cooldowns:
				if u.cooldowns[k] > 1:
					cd[k] = u.cooldowns[k] - 1
			u.cooldowns = cd
		var ward: int = u.slots.count("rune_ward") + u.items.count("dragonscale")
		if ward > 0:
			add_shield(u, ward)
		if u.form == "hero":
			if u.role == "Supporter":
				inspired = true
			if king != null and king.form == "hero" and u.id != king.id:
				if king.role == "Supporter":
					mend(u, 1)
				elif king.role == "Tanker":
					add_shield(u, 1)
	if inspired:
		gain_mana(turn, 1)
	advance_egg(king)
	if king != null and king.form == "dragon" and king.offsets.size() == 1:
		# It hatched in a tight spot: spread out as soon as there is room.
		if grow(king, GameData.dragon_shape(turn)) and king.offsets.size() > 1:
			ev({"e": "reshape", "id": king.id})
	_land_effects()
	_return_hosts()
	draw(turn)
	if king != null and king.form == "hero" and king.role == "Archer":
		draw(turn)

func _land_effects() -> void:
	var p := players[turn]
	if p.sections.is_empty():
		return
	match p.faction:
		"Iron Sovereignty":
			add_research(turn, p.sections.size())
		"Dragon Soul":
			for u in units.values():
				if u.side == turn and _stands_on_land(u, turn):
					mend(u, 1)
		"Eldritch Pact":
			var awake := turn_number % LAND_WAKES_EVERY == 0
			if awake:
				for u in units.values():
					if u.side != turn and _stands_on_land(u, turn):
						infect(u, 1, turn)
			for key in p.sections:
				if awake or p.sections[key] >= 2:
					var c = random_free_cell(key)
					if c != null:
						spawn_helling(turn, c)
		"Aether-Mech":
			for key in p.sections:
				var c = random_free_cell(key)
				if c != null:
					add_scrap(c, 1)

## The next turn on which Eldritch land of this side infects.
func land_wakes_on(side: int) -> int:
	var n := turn_number if turn < side else turn_number + 1
	return ceili(n / float(LAND_WAKES_EVERY)) * LAND_WAKES_EVERY

func _stands_on_land(u: UnitState, side: int) -> bool:
	for o in u.offsets:
		var t: Dictionary = tiles[u.pos + o]
		if t.env != "" and t.owner == side:
			return true
	return false

func random_free_cell(section: String):
	var free := section_cells(turn, section).filter(func(c): return is_free(c) and not scrap.has(c))
	return free[roll(free.size())] if not free.is_empty() else null

func _return_hosts() -> void:
	var p := players[turn]
	if p.respawns.is_empty():
		return
	var waiting: Array = []
	for r in p.respawns:
		var c = home_cell_near(4, GameData.shape(p.faction, r.base, r.role, turn)) if r.turns <= 1 else null
		if c == null:
			waiting.append({"base": r.base, "role": r.role, "lives": r.lives, "turns": maxi(1, r.turns - 1)})
			continue
		var u := add_hero(turn, r.base, r.role, c)
		u.lives = r.lives
		u.has_moved = true
		ev({"e": "spawn", "id": u.id})
	p.respawns = waiting

## First free place in the active player's home rows, back row first: where to put the
## anchor of something with this shape.
func home_cell_near(x: int, shape: Array):
	for row in 4:
		for d in [0, -1, 1, -2, 2, -3, 3, -4, 4]:
			var c := Vector2i(x + d, row if turn == 0 else 7 - row)
			if c.x < 0 or c.x >= 8:
				continue
			for o in shape:
				if shape.all(func(p): return is_free(c - o + p)):
					return c - o
	return null

# --- Land ----------------------------------------------------------------

static func section_cells(side: int, section: String) -> Array:
	var r := Rect2i(0, 0 if side == 0 else 4, 8, 4)
	match section:
		"left": r = Rect2i(-8, 0, 8, 8)
		"right": r = Rect2i(8, 0, 8, 8)
		"back": r = Rect2i(0, -8 if side == 0 else 8, 8, 8)
	var out: Array = []
	for y in r.size.y:
		for x in r.size.x:
			out.append(r.position + Vector2i(x, y))
	return out

func shape_land(side: int, section: String) -> void:
	var p := players[side]
	p.sections = p.sections.duplicate()
	p.sections[section] = p.sections.get(section, 0) + 1
	tiles = tiles.duplicate()
	var cells := section_cells(side, section)
	for c in cells:
		tiles[c] = {"env": p.faction, "level": p.sections[section], "owner": side}
	ev({"e": "land", "side": side, "section": section, "cells": cells, "level": p.sections[section]})

# --- Cards and chance ----------------------------------------------------

func draw(side: int) -> void:
	var p := players[side]
	if p.deck.is_empty():
		if p.discard.is_empty():
			return
		p.deck = shuffled(p.discard)
		p.discard = []
	var card: String = p.deck[-1]
	p.deck = p.deck.slice(0, -1)
	give_card(side, card)

func give_card(side: int, card: String) -> void:
	var p := players[side]
	if p.hand.size() >= HAND_LIMIT:
		p.discard = p.discard + [card]
		ev({"e": "burn", "side": side, "card": card})
		return
	p.hand = p.hand + [card]
	ev({"e": "draw", "side": side, "card": card})

func roll(n: int) -> int:
	rng_state = (rng_state * 1103515245 + 12345) & 0x7fffffff
	return (rng_state >> 8) % n

func shuffled(list: Array) -> Array:
	var out := list.duplicate()
	for i in range(out.size() - 1, 0, -1):
		var j := roll(i + 1)
		var x = out[i]
		out[i] = out[j]
		out[j] = x
	return out
