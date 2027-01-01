class_name ComputerPlayer
extends RefCounted

const LEVELS := ["Easy", "Normal", "Hard"]
static var width := [1, 3, 6]
const NOISE := [2.5, 0.25, 0.0]
const EASY_NOISE := {
	"Technology Advancing": 4.5, "Stim Mania": 2.8, "Helling Spawner": 4.5, "The Virus": 4.6,
	"Wings and Claws": 2.7, "The Eye and the Dragon Fist": 3.1, "MegaMech Assembly": 1.3, "Scrap Evolution": 0.5,
}
const SAFETY_CHECKS := [0, 3, 8]
const WORTH := {"Pawn": 1.0, "Knight": 3.0, "Bishop": 3.0, "Rook": 5.0, "Queen": 9.0, "King": 0.0, "Helling": 1.1}
const KING_LOST := 500.0
const DOUBLE_STRIKE_TRIES := 300
static var parallel := true

static func noise(level: int, deck: String) -> float:
	return EASY_NOISE.get(deck, NOISE[0]) if level == 0 else NOISE[level]

static func choose(real: GameState, level: int, salt: int) -> Dictionary:
	var side := real.turn
	var start := real.clone_seen_by(side, salt)
	var kill := find_kill(start, [600])
	if kill.is_empty() and level > 0:
		kill = find_double_strike(start, [DOUBLE_STRIKE_TRIES])
	if not kill.is_empty():
		return kill[0]
	var noise_seed := salt * 31 + real.turn_number * 7 + real.players[side].ap
	var loud := noise(level, real.players[side].style)
	var open: Array = [{"s": start, "first": {}, "score": score(start, side)}]
	var done: Array = [open[0]]
	var single: Array = []
	while not open.is_empty():
		var jobs: Array = []
		for plan in open:
			for a in plan.s.actions():
				jobs.append([plan, a])
		var next: Array = []
		next.resize(jobs.size())
		var try_job := func(i: int) -> void:
			var plan: Dictionary = jobs[i][0]
			var a: Dictionary = jobs[i][1]
			var c: GameState = plan.s.clone_light()
			c.apply(a)
			var slip: float = (float(hash(noise_seed * 1009 + i) % 1000) / 1000.0 - 0.5) * loud
			next[i] = {"s": c, "first": a if plan.first.is_empty() else plan.first, "score": score(c, side) + slip}
		if parallel and jobs.size() > 8:
			WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(try_job, jobs.size()))
		else:
			for i in jobs.size():
				try_job.call(i)
		next.sort_custom(func(a, b): return a.score > b.score)
		if single.is_empty():
			single = next
		open = _distinct(next, width[level])
		done.append_array(open)
	done.sort_custom(func(a, b): return a.score > b.score)
	var best: Dictionary = done[0]
	var best_score := -INF
	var safe: bool = SAFETY_CHECKS[level] == 0
	for i in mini(done.size(), maxi(1, SAFETY_CHECKS[level])):
		var plan: Dictionary = done[i]
		if plan.score <= best_score:
			break
		var lost: bool = SAFETY_CHECKS[level] > 0 and enemy_can_kill(plan.s)
		var value: float = plan.score - (KING_LOST * 0.5 if lost else 0.0)
		if value > best_score:
			best_score = value
			best = plan
			safe = not lost
	var rescue := {} if safe else find_rescue(start, single)
	if not rescue.is_empty():
		return rescue
	return best.first if not best.first.is_empty() else {"t": "end"}

static func _distinct(plans: Array, limit: int) -> Array:
	var out: Array = []
	var last := INF
	for plan in plans:
		if out.size() >= limit:
			break
		if absf(plan.score - last) > 0.0001:
			out.append(plan)
			last = plan.score
	return out

static func enemy_can_kill(s: GameState) -> bool:
	if s.winner != -1:
		return false
	var c := s.clone_light()
	c.apply({"t": "end"})
	return not find_kill(c, [150]).is_empty() or not find_double_strike(c, [DOUBLE_STRIKE_TRIES]).is_empty()

static func find_rescue(s: GameState, plans: Array) -> Dictionary:
	for plan in plans:
		if not enemy_can_kill(plan.s):
			return plan.first
	var known := {}
	for a in s.actions():
		known[a] = true
	for plan in plans:
		for a in plan.s.actions():
			if known.has(a):
				continue
			var c: GameState = plan.s.clone_light()
			c.apply(a)
			if not enemy_can_kill(c):
				return plan.first
	return {}

static func find_kill(s: GameState, budget: Array) -> Array:
	var strikes: Array = []
	for u in s.units.values():
		if not s.can_move(u):
			continue
		for c in MoveFunctions.options(s, u).attacks:
			var a := {"t": "move", "id": u.id, "to": c, "hit": true}
			for t in MoveFunctions.victims(s, u, c):
				if t.base == "King":
					var end := s.clone_light()
					end.apply(a)
					if end.winner == s.turn:
						return [a]
			strikes.append(a)
	if s.players[s.turn].ap < 2 and not s.units.values().any(func(u): return u.free_moves > 0):
		return []
	for a in strikes:
		budget[0] -= 1
		if budget[0] < 0:
			return []
		var c := s.clone_light()
		c.apply(a)
		if c.winner != -1:
			continue
		var rest := find_kill(c, budget)
		if not rest.is_empty():
			return [a] + rest
	return []

static func find_double_strike(s: GameState, budget: Array) -> Array:
	for u in s.units.values():
		var way := _strike_twice(s, u, budget) if u.side == s.turn else []
		if not way.is_empty():
			return way
	if s.players[s.turn].ap < 3:
		return []
	for u in s.units.values():
		if not s.can_move(u):
			continue
		for to in MoveFunctions.options(s, u).attacks:
			budget[0] -= 1
			if budget[0] < 0:
				return []
			var a := {"t": "move", "id": u.id, "to": to, "hit": true}
			var c := s.clone_light()
			c.apply(a)
			if c.winner != -1:
				continue
			var rest := find_double_strike(c, budget)
			if not rest.is_empty():
				return [a] + rest
	return []

static func _strike_twice(s: GameState, u: UnitState, budget: Array) -> Array:
	var awake := s
	var path: Array = []
	if u.extra == 0:
		if not "stim" in SkillRules.ids(u) or SkillRules.why_not(s, u, "stim") != "":
			return []
		path = [{"t": "skill", "id": u.id, "skill": "stim", "to": u.pos}]
		awake = s.clone_light()
		awake.apply(path[0])
	var hero: UnitState = awake.units[u.id]
	var last := _strike_king(awake, hero)
	if not last.is_empty():
		return path + last
	if not awake.can_move(hero):
		return []
	var o := MoveFunctions.options(awake, hero)
	var steps: Array = o.attacks.map(func(to): return {"t": "move", "id": u.id, "to": to, "hit": true})
	steps.append_array(o.moves.map(func(to): return {"t": "move", "id": u.id, "to": to}))
	for a in steps:
		budget[0] -= 1
		if budget[0] < 0:
			return []
		var c := awake.clone_light()
		c.apply(a)
		if c.winner != -1 or not c.units.has(u.id) or c.units[u.id].side != s.turn:
			continue
		last = _strike_king(c, c.units[u.id])
		if not last.is_empty():
			return path + [a] + last
	return []

static func _strike_king(s: GameState, u: UnitState) -> Array:
	if not s.can_move(u):
		return []
	for to in MoveFunctions.options(s, u).attacks:
		if not MoveFunctions.victims(s, u, to).any(func(t): return t.base == "King"):
			continue
		var a := {"t": "move", "id": u.id, "to": to, "hit": true}
		var end := s.clone_light()
		end.apply(a)
		if end.winner == s.turn:
			return [a]
	return []

static func score(s: GameState, side: int) -> float:
	if s.winner != -1:
		return 1000.0 if s.winner == side else -1000.0
	var mine := s.players[side]
	var theirs := s.players[1 - side]
	var total := _wealth(mine) - _wealth(theirs)
	for u in s.units.values():
		var value := worth(s, u)
		if u.faction == "Aether-Mech" and u.form == "hero" and not u.evolved:
			for c in s.scrap:
				if s.unit_dist(u, c) <= 2:
					value += 0.35 * s.scrap[c]
		total += value if u.side == side else -value
	return total - _danger(s, side)

static func _wealth(p: PlayerState) -> float:
	var n := p.hand.size() * 0.5 + p.mana * 0.06 + p.momentum * 0.15 + p.tier * 3.0 + p.research * 0.35
	for key in p.sections:
		n += 1.2 + p.sections[key] * 0.8
	for r in p.respawns:
		n += WORTH[r.base] * 0.6 + 1.0
	return n

static func worth(s: GameState, u: UnitState) -> float:
	var v: float = WORTH[u.base]
	match u.form:
		"thrall":
			return v * 0.5
		"helling":
			return u.offsets.size() * 1.1 + (0.5 if u.offsets.size() > 1 else 0.0) + _advance(u) * 0.05
		"husk":
			return 1.0 + u.hp * 0.4
		"hero":
			v += 2.5 + u.hp * 0.7 + (0.8 if u.evolved else 0.0) + u.scrap * 0.4
			if u.base == "King":
				v += 5.0
			elif u.role == "Supporter":
				v += 0.6
		"egg":
			v = 4.0 + (6 - u.timer) * 1.5 + u.armor
		"dragon", "dragoneye":
			v = 16.0 + u.armor * 1.5
		"megamech":
			v = 9.0
			for part in u.parts:
				v += 4.0 + part.hp
	v += u.items.size() * 1.3 + u.slots.size() * 0.9 + u.next_bonus * 0.3 + u.shield * 0.3
	if u.infection > 0:
		v -= v * 1.1 * pow(float(u.infection) / s.infection_limit(u), 1.5) + 0.2
	var steps := _advance(u)
	if u.base == "Pawn":
		v += steps * 0.12 + (1.5 if steps >= 5 else 0.0)
	elif u.base != "King" and u.form != "egg" and not MoveFunctions.is_rooted(u):
		v += mini(steps, 4) * 0.14
		if steps == 0 and u.base != "Rook":
			v -= 0.3
		if u.pos.x >= 2 and u.pos.x <= 5 and steps >= 2:
			v += 0.2
	return v

static func _advance(u: UnitState) -> int:
	return u.pos.y if u.side == 0 else 7 - u.pos.y

static func _danger(s: GameState, side: int) -> float:
	var hurt := {}
	var cheapest := {}
	var chances := {}
	var king_attackers := 0
	var king: UnitState = null
	for u in s.units.values():
		if u.base == "King" and u.side == side:
			king = u
		if u.stunned > 1 or u.form == "egg":
			continue
		var attacks: Array = MoveFunctions.options(s, u).attacks
		if attacks.is_empty():
			continue
		var damage := s.damage_of(u)
		for c in attacks:
			for t in MoveFunctions.victims(s, u, c):
				if u.side == side:
					if t.is_bare_king():
						chances[t.id] = 2.0
					elif t.base != "King":
						chances[t.id] = maxf(chances.get(t.id, 0.0), worth(s, t) * minf(1.0, float(damage) / (t.hp + t.shield)))
				elif t.is_bare_king():
					king_attackers += 1
				else:
					var pool: int = t.hp + t.shield + t.armor
					for part in t.parts:
						pool += part.hp
					hurt[t.id] = minf(1.0, hurt.get(t.id, 0.0) + float(damage) / pool)
					cheapest[t.id] = minf(cheapest.get(t.id, 99.0), worth(s, u))
	var total := 0.0
	if king_attackers > 0 and king != null:
		var saves := 0
		for g in s.near(king, side, 2):
			if g.form == "hero" and ((g.role == "Tanker" and s.units_dist(g, king) == 1) or "royal_switch" in g.slots):
				saves += 1
		total += KING_LOST if king_attackers > saves else 6.0
	var losses: Array = []
	for id in hurt:
		var loss: float = worth(s, s.units[id]) * hurt[id]
		if _is_covered(s, s.units[id]):
			loss = maxf(loss * 0.2, loss - cheapest[id] * 0.7)
		losses.append(loss)
	losses.sort()
	losses.reverse()
	for i in mini(3, losses.size()):
		total += losses[i] * [0.7, 0.4, 0.2][i]
	var gains: Array = chances.values()
	gains.sort()
	gains.reverse()
	for i in mini(2, gains.size()):
		total -= gains[i] * 0.25
	return total

static func _is_covered(s: GameState, t: UnitState) -> bool:
	for o in t.offsets:
		if _is_square_covered(s, t, t.pos + o):
			return true
	return false

static func _is_square_covered(s: GameState, t: UnitState, at: Vector2i) -> bool:
	var back := -MoveFunctions.forward(t.side)
	for dx in [-1, 1]:
		var p := s.unit_at(at + Vector2i(dx, back))
		if p != null and p.side == t.side and p.id != t.id:
			return true
	for d in MoveFunctions.JUMPS:
		var n := s.unit_at(at + d)
		if n != null and n.side == t.side and n.id != t.id and n.base == "Knight" and not MoveFunctions.is_rooted(n):
			return true
	for d in MoveFunctions.ALL8:
		for i in range(1, 8):
			var c: Vector2i = at + d * i
			if not s.tiles.has(c):
				break
			var u := s.unit_at(c)
			if u == null:
				continue
			if u.side == t.side and u.id != t.id and not MoveFunctions.is_rooted(u):
				var straight: bool = d.x == 0 or d.y == 0
				if u.base == "Queen" or u.base == ("Rook" if straight else "Bishop") or (i == 1 and u.base == "King"):
					return true
			break
	return false
