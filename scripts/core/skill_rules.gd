## Hero abilities: who has which, what they can target and what they do.
class_name SkillRules
extends RefCounted

const ROLE_SKILL := {"Supporter": "salvage", "Archer": "missiles", "Fighter": "rocket_dash", "Tanker": "magnet"}
## These use up the piece's move for the turn.
const USES_MOVE := ["research", "synthesize", "join"]

static func ids(u: UnitState) -> Array:
	match u.form:
		"hero":
			var out: Array = [u.config().skill]
			if u.faction == "Iron Sovereignty" and u.base == "Bishop":
				out.append_array(["research", "synthesize"])
			if u.faction == "Aether-Mech" and u.base == "King":
				out.append("assemble")
			return out
		"normal":
			if u.base == "King" and u.faction == "Aether-Mech":
				return ["assemble"]
		"helling":
			return ["join"]
		"dragon":
			return ["fire_breath"]
		"dragoneye":
			return ["dragon_fist"]
		"megamech":
			var out: Array = []
			for part in u.parts:
				out.append(ROLE_SKILL[part.role])
			if u.parts.size() < 4:
				out.append("reconnect")
			return out
	return []

static func power(s: GameState, u: UnitState, id: String) -> int:
	var n := int(GameData.skills[id].power)
	if id == "research":
		return 3 if u.role in ["Supporter", "Tanker"] else 2
	if id == "synthesize":
		return 2 if u.role in ["Archer", "Fighter"] else 1
	if u.form != "hero":
		return n
	var p := s.players[u.side]
	return n + int(p.tier >= 2) + int(u.base == "Queen") + int(p.dragon_eye) + int(u.evolved)

## It can be used again after this many turns. Bishops are faster.
static func every(u: UnitState, id: String) -> int:
	return maxi(1, int(GameData.skills[id].cooldown) - int(u.form == "hero" and u.base == "Bishop"))

## Empty if the ability can be used right now, otherwise the reason it cannot.
static func why_not(s: GameState, u: UnitState, id: String) -> String:
	if u.side != s.turn:
		return "Not your turn"
	if u.stunned > 0:
		return "Stunned"
	if u.cooldowns.has(id):
		return "Ready in %d turn%s" % [u.cooldowns[id], "" if u.cooldowns[id] == 1 else "s"]
	if s.players[u.side].ap < int(GameData.skills[id].ap):
		return "No actions left" if s.players[u.side].ap < 1 else "Needs %d actions" % int(GameData.skills[id].ap)
	if id in USES_MOVE and u.acted or id == "stim" and u.fresh:
		return "Can act next turn" if u.fresh else "Its move is used"
	if id == "stim" and u.hp < 2 and u.base != "King":
		return "Needs 2 HP"
	if id == "salvage" and s.players[u.side].mana >= GameState.MANA_CAP:
		return "You cannot hold more than %d mana" % GameState.MANA_CAP
	return ""

static func list(s: GameState, u: UnitState) -> Array:
	var out: Array = []
	for id in ids(u):
		var d: Dictionary = GameData.skills[id]
		var why := why_not(s, u, id)
		if why == "" and targets(s, u, id).is_empty():
			why = "No target in reach"
			if id == "assemble":
				var short := 3 - _crew(s, u).size()
				why = "%d more class%s of heroes needed" % [short, "" if short == 1 else "es"] if short > 0 else "Other pieces are in the way: it needs 2x2 squares"
		var n := power(s, u, id)
		var text: String = d.get("text_many", d.text) if n > 1 else d.text
		if u.form == "megamech":
			text = d.get("text_mech", text)
		elif u.base == "King":
			text = d.get("text_king", text)
		out.append({"id": id, "name": d.name, "ap": int(d.ap), "every": every(u, id), "wait": int(u.cooldowns.get(id, 0)), "text": text.format({"p": n}), "why_not": why})
	return out

## The squares of those an ability without a target will really touch: [enemies, own pieces].
static func touched(s: GameState, u: UnitState, id: String) -> Array:
	var foes: Array = []
	var own: Array = []
	match id:
		"missiles":
			for t in s.near(u, 1 - u.side, int(GameData.skills[id].range)).filter(func(t): return not t.is_bare_king()).slice(0, power(s, u, id)):
				foes += s.cells_of(t)
		"assemble":
			for t in _crew(s, u):
				own += s.cells_of(t)
	return [foes, own]

static func targets(s: GameState, u: UnitState, id: String) -> Array:
	var d: Dictionary = GameData.skills[id]
	var reach := int(d.range)
	var foe := 1 - u.side
	var out: Array = []
	match d.target:
		"self":
			if id == "join" and _flock_neighbours(s, u).is_empty():
				return []
			if id == "assemble" and (_crew(s, u).size() < 3 or _mech_spot(s, u, _crew(s, u)) == null):
				return []
			return [u.pos]
		"self_near_enemy":
			for t in s.near(u, foe, reach):
				if not t.is_bare_king():
					return [u.pos]
		"self_near_scrap":
			for c in s.scrap:
				if s.unit_dist(u, c) <= reach:
					return [u.pos]
		"empty":
			return s.free_cells_around(u)
		"enemy":
			for t in s.near(u, foe, reach):
				if t.is_bare_king() or (id == "spore_burst" and not t.can_be_infected()):
					continue
				out.append(_closest_cell(s, u, t))
		"ally":
			for t in s.near(u, u.side, reach):
				if not t.is_bare_king() or t.form == "egg":  # an egg without a shell hatches sooner too
					out.append(t.pos)
		"ally_hurt":
			for t in s.near(u, u.side, reach):
				if t.hp < t.max_hp:
					out.append(t.pos)
			if u.hp < u.max_hp:
				out.append(u.pos)
		"ally_part":
			var have: Array = u.parts.map(func(p): return p.role)
			for t in s.near(u, u.side, reach):
				if t.form == "hero" and t.base != "King" and not t.role in have:
					out.append(t.pos)
		"enemy_line":
			for line in _lines(s, u, reach):
				for c in line:
					var t := s.unit_at(c)
					if t != null and t.side == foe and not t.is_bare_king():
						if not c in out:
							out.append(c)
						break
		"enemy_line_clear":
			for line in _lines(s, u, reach):
				for c in line:
					var t := s.unit_at(c)
					if t == null:
						continue
					var movable: bool = t.base != "King" and t.offsets.size() == 1 and not MoveFunctions.is_rooted(t)
					if t.side == foe and not t.is_bare_king() and (id != "magnet" or movable) and not c in out:
						out.append(c)
					break
	return out

static func _closest_cell(s: GameState, u: UnitState, t: UnitState) -> Vector2i:
	var best: Vector2i = t.pos
	for c in s.cells_of(t):
		if s.unit_dist(u, c) < s.unit_dist(u, best):
			best = c
	return best

## Straight rays of cells in all eight directions, from every square the unit covers.
static func _lines(s: GameState, u: UnitState, reach: int) -> Array:
	var out: Array = []
	for o in u.offsets:
		for d in MoveFunctions.ALL8:
			if u.offsets.has(o + d):
				continue
			var line: Array = []
			for i in range(1, reach + 1):
				var c: Vector2i = u.pos + o + d * i
				if not s.tiles.has(c):
					break
				line.append(c)
			if not line.is_empty():
				out.append(line)
	return out

static func _line_through(s: GameState, u: UnitState, reach: int, to: Vector2i) -> Array:
	for line in _lines(s, u, reach):
		if to in line:
			return line
	return []

## The enemies along a line, nearest first, as [unit, the square where the line meets it].
## A piece covering several squares of the line is in it once.
static func _in_line(s: GameState, u: UnitState, reach: int, to: Vector2i) -> Array:
	var out: Array = []
	for c in _line_through(s, u, reach, to):
		var t := s.unit_at(c)
		if t != null and t.side != u.side and not out.any(func(h): return h[0] == t):
			out.append([t, c])
	return out

## Hits one after the other: [[unit, square], ...]. It stops if the one who does it changes sides.
static func _hit_all(s: GameState, u: UnitState, hits: Array, n: int) -> void:
	var side := u.side
	for h in hits:
		if u.side == side:
			s.hit(h[0], n, "skill", u, h[1])

static func use(s: GameState, unit_id: int, id: String, to: Vector2i) -> bool:
	var u: UnitState = s.units.get(unit_id)
	if u == null or not id in ids(u) or why_not(s, u, id) != "" or not to in targets(s, u, id):
		return false
	var d: Dictionary = GameData.skills[id]
	var n := power(s, u, id)
	var reach := int(d.range)
	var foe := 1 - u.side
	s.players[u.side].ap -= int(d.ap)
	u.cooldowns = u.cooldowns.duplicate()
	u.cooldowns[id] = every(u, id)
	if id in USES_MOVE:
		s.spend_move(u)
	s.ev({"e": "skill", "id": u.id, "skill": id, "to": to})
	var t := s.unit_at(to)
	match id:
		"triage":
			s.mend(t, n)
		"railgun":
			_hit_all(s, u, _in_line(s, u, reach, to).filter(func(h): return not h[0].is_bare_king()).slice(0, 2), n)
		"stim":
			if u.base != "King":  # he has only one
				u.hp -= 1
				s.ev({"e": "damage", "id": u.id, "n": 1, "at": u.pos})
			u.next_bonus += n
			s.grant_move(u)
		"fortify":
			s.add_shield(u, n)
			for x in s.near(u, u.side, 1):
				s.add_shield(x, 1)
		"research":
			s.add_research(u.side, n)
		"synthesize":
			for i in n:
				s.give_card(u.side, CardRules.random_card(s, u.side))
		"spawn_helling":
			s.spawn_helling(u.side, to)
			for i in n - 1:
				var free := s.free_cells_around(u)
				if not free.is_empty():
					s.spawn_helling(u.side, free[s.roll(free.size())])
		"spawn_husk":
			var h := s.add_piece(u.side, "Helling", to)
			h.form = "husk"
			h.hp = n
			h.max_hp = n
			h.acted = true
			h.fresh = true
			s.ev({"e": "spawn", "id": h.id})
		"spore_burst":
			var cloud := s.near(t, foe, 1)
			s.infect(t, n, u.side)
			for x in cloud:
				s.infect(x, n, u.side)
		"devour":
			if not s.hit(t, n, "skill", u, to):
				s.infect(t, 1, u.side)
			s.mend(u, 1)
		"join":
			_join(s, u)
		"blessing":
			if t.form == "egg":
				s.advance_egg(t)
			else:
				s.add_shield(t, 1)
				t.next_bonus += n
		"flame_line", "fire_breath":
			_hit_all(s, u, _in_line(s, u, reach, to), n)
		"claw_sweep":
			_hit_all(s, u, s.near(u, foe, 1).map(func(x): return [x, _closest_cell(s, u, x)]), n)
		"roar":
			s.add_shield(u, n)
			for x in s.near(u, foe, 1):
				_push(s, u, x)
		"dragon_fist":
			if not s.hit(t, n, "skill", u, to):
				_push(s, u, t)
		"salvage":
			var want := mini(n, GameState.MANA_CAP - s.players[u.side].mana)
			var got := 0
			var near: Array = s.scrap.keys().filter(func(c): return s.unit_dist(u, c) <= reach)
			near.sort_custom(func(a, b): return s.unit_dist(u, a) < s.unit_dist(u, b))
			for c in near:
				if got < want:
					var pile := s.take_scrap(c)
					if got + pile > want:  # the rest of the pile stays
						s.add_scrap(c, got + pile - want)
						pile = want - got
					got += pile
			s.gain_mana(u.side, got)
		"missiles":
			_hit_all(s, u, s.near(u, foe, reach).filter(func(x): return not x.is_bare_king()).slice(0, n).map(func(x): return [x, _closest_cell(s, u, x)]), 1)
		"rocket_dash":
			if u.form != "megamech":
				var line := _line_through(s, u, reach, to)
				if line[0] != to:
					var way: Vector2i = line[1] - line[0]
					var stop := u.pos
					for i in reach:
						if not s.fits(u, stop + way) or _touches(s, u, stop, t):
							break
						stop += way
					if stop != u.pos:
						s.step_to(u, stop, "dash")
			s.hit(t, n, "skill", u, to)
		"magnet":
			var line := _line_through(s, u, reach, to)
			if line[0] != to:
				s.step_to(t, line[0], "dash", true)
			s.add_shield(u, n)
		"assemble":
			_assemble(s, u)
		"reconnect":
			u.parts = u.parts + [_part_from(t)]
			u.lost = GameState._without(u.lost, t.role)
			s.remove(t)
			s.ev({"e": "assemble", "id": u.id, "absorbed": [t.id]})
	return true

## Would `u` stand right next to `t` with its anchor on `at`?
static func _touches(s: GameState, u: UnitState, at: Vector2i, t: UnitState) -> bool:
	for o in u.offsets:
		if s.unit_dist(t, at + o) <= 1:
			return true
	return false

static func _push(s: GameState, u: UnitState, x: UnitState) -> void:
	if x.base == "King" or x.offsets.size() > 1 or MoveFunctions.is_rooted(x):
		return
	var from := u.pos  # the nearest square of a large hero
	for c in s.cells_of(u):
		if (x.pos - c).length_squared() < (x.pos - from).length_squared():
			from = c
	var away := x.pos + (x.pos - from).sign()
	if s.is_free(away):
		s.step_to(x, away, "dash", true)

static func _flock_neighbours(s: GameState, u: UnitState) -> Array:
	var body := u.offsets.size()
	var out: Array = []
	if body >= GameState.FLOCK_LIMIT:
		return out
	for t in s.near(u, u.side, 1):
		if t.form == "helling" and body + t.offsets.size() <= GameState.FLOCK_LIMIT:
			body += t.offsets.size()
			out.append(t)
	return out

static func _join(s: GameState, u: UnitState) -> void:
	var others := _flock_neighbours(s, u)
	var cells := s.cells_of(u)
	for t in others:
		cells.append_array(s.cells_of(t))
		u.infection = 0
		s.remove(t)
	u.offsets = cells.map(func(c): return c - u.pos)
	u.hp = u.offsets.size()
	u.max_hp = u.hp
	for c in cells:
		s.grid[c] = u.id
	# A flock whose members had not moved yet can still march this turn.
	u.acted = others.any(func(t): return t.acted)
	u.fresh = others.any(func(t): return t.fresh)
	u.free_moves = 0 if u.acted else others.reduce(func(most, t): return maxi(most, t.free_moves), u.free_moves)
	u.stunned = others.reduce(func(most, t): return maxi(most, t.stunned), u.stunned)
	s.ev({"e": "join", "id": u.id, "absorbed": others.map(func(t): return t.id)})

## The cheapest hero of each role that could be mounted: every part has the same HP,
## so a pawn does the job as well as a queen.
static func _crew(s: GameState, k: UnitState) -> Array:
	var best := {}
	for t in s.units.values():
		if t.side == k.side and t.form == "hero" and t.base != "King" and t.faction == "Aether-Mech":
			var price: int = GameData.rite_cost[t.base]
			if not best.has(t.role) or price < GameData.rite_cost[best[t.role].base]:
				best[t.role] = t
	return best.values()

static func _mech_spot(s: GameState, k: UnitState, crew: Array):
	for shift in [Vector2i(0, 0), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(-1, -1)]:
		var ok := true
		for o in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
			var c: Vector2i = k.pos + shift + o
			var t := s.unit_at(c)
			if not s.tiles.has(c) or (t != null and t != k and not t in crew):
				ok = false
				break
		if ok:
			return k.pos + shift
	return null

static func _part_from(t: UnitState) -> Dictionary:
	var trap := ""
	for c in t.slots:
		if GameData.cards[c].type == "Trap" and c != "royal_switch":
			trap = c
			break
	var hp := GameState.PART_HP + int(t.evolved)
	return {"role": t.role, "hp": hp, "max": hp, "trap": trap}

static func _assemble(s: GameState, k: UnitState) -> void:
	var crew := _crew(s, k)
	var spot: Vector2i = _mech_spot(s, k, crew)
	k.parts = crew.map(func(t): return _part_from(t))
	for t in crew:
		s.remove(t)
	s.grid.erase(k.pos)
	k.pos = spot
	k.offsets = [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]
	k.form = "megamech"
	k.lost = []
	k.stowed = k.items + k.slots
	k.items = []
	k.slots = []
	for c in s.cells_of(k):
		s.grid[c] = k.id
	s.ev({"e": "assemble", "id": k.id, "absorbed": crew.map(func(t): return t.id)})
