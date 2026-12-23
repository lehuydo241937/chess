## The computer opponent. It plans a whole turn on copies of the game that hide what
## it should not know, then returns only the first action. The caller applies that and
## asks again, so surprises such as a trap going off are taken into account.
class_name ComputerPlayer
extends RefCounted

const LEVELS := ["Recruit", "Captain", "Warlord"]
## Plans kept per step.
static var width := [1, 3, 6]
## How random the choice is.
const NOISE := [2.5, 0.25, 0.0]
## How many finished plans are checked for "can the enemy take my King next turn".
const SAFETY_CHECKS := [0, 3, 8]
const WORTH := {"Pawn": 1.0, "Knight": 3.0, "Bishop": 3.0, "Rook": 5.0, "Queen": 9.0, "King": 0.0, "Helling": 1.1}
const KING_LOST := 500.0
## Spread the work over all CPU cores. The balance simulator turns this off.
static var parallel := true

static func choose(real: GameState, level: int, salt: int) -> Dictionary:
	var side := real.turn
	var start := real.clone_seen_by(side, salt)
	var kill := find_kill(start, [600])
	if not kill.is_empty():
		return kill[0]
	var noise_seed := salt * 31 + real.turn_number * 7 + real.players[side].ap
	var open: Array = [{"s": start, "first": {}, "score": score(start, side)}]
	var done: Array = [open[0]]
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
			var c: GameState = plan.s.clone()
			c.apply(a)
			var noise: float = (float(hash(noise_seed * 1009 + i) % 1000) / 1000.0 - 0.5) * NOISE[level]
			next[i] = {"s": c, "first": a if plan.first.is_empty() else plan.first, "score": score(c, side) + noise}
		if parallel and jobs.size() > 8:
			WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(try_job, jobs.size()))
		else:
			for i in jobs.size():
				try_job.call(i)
		next.sort_custom(func(a, b): return a.score > b.score)
		open = _distinct(next, width[level])
		done.append_array(open)
	done.sort_custom(func(a, b): return a.score > b.score)
	var best: Dictionary = done[0]
	var best_score := -INF
	for i in mini(done.size(), maxi(1, SAFETY_CHECKS[level])):
		var plan: Dictionary = done[i]
		var value: float = plan.score
		if SAFETY_CHECKS[level] > 0 and enemy_can_kill(plan.s):
			value -= KING_LOST * 0.5
		if value > best_score:
			best_score = value
			best = plan
	return best.first if not best.first.is_empty() else {"t": "end"}

## Different orders of the same actions reach the same place; keep one of each.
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
	var c := s.clone()
	c.apply({"t": "end"})
	return not find_kill(c, [150]).is_empty()

## Looks for a chain of strikes that takes the enemy King this turn.
static func find_kill(s: GameState, budget: Array) -> Array:
	var strikes: Array = []
	for u in s.units.values():
		if not s.can_act(u) or s.players[s.turn].ap < 1:
			continue
		for c in MoveFunctions.options(s, u).attacks:
			var a := {"t": "move", "id": u.id, "to": c, "hit": true}
			for t in MoveFunctions.victims(s, u, c):
				if t.base == "King":
					var end := s.clone()
					end.apply(a)
					if end.winner == s.turn:
						return [a]
			strikes.append(a)
	if s.players[s.turn].ap < 2:
		return []
	for a in strikes:
		budget[0] -= 1
		if budget[0] < 0:
			return []
		var c := s.clone()
		c.apply(a)
		if c.winner != -1:
			continue
		var rest := find_kill(c, budget)
		if not rest.is_empty():
			return [a] + rest
	return []

static func score(s: GameState, side: int) -> float:
	if s.winner != -1:
		return 1000.0 if s.winner == side else -1000.0
	var mine := s.players[side]
	var theirs := s.players[1 - side]
	var total := _wealth(mine) - _wealth(theirs)
	for u in s.units.values():
		total += worth(s, u) if u.side == side else -worth(s, u)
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
			v = 6.0
			for part in u.parts:
				v += 3.5 + part.hp
	v += u.items.size() * 1.3 + u.slots.size() * 0.9 + u.next_bonus * 0.3 + u.shield * 0.3
	v -= u.infection * (0.35 + v * 0.12)
	if u.base == "Pawn":
		var steps := _advance(u)
		v += steps * 0.06 + (1.5 if steps >= 5 else 0.0)
	elif u.base != "King" and u.form != "egg":
		if u.pos.y == (0 if u.side == 0 else 7) and u.base != "Rook":
			v -= 0.25
		if u.pos.x >= 2 and u.pos.x <= 5 and u.pos.y >= 2 and u.pos.y <= 5:
			v += 0.15
	return v

static func _advance(u: UnitState) -> int:
	return u.pos.y if u.side == 0 else 7 - u.pos.y

## What the enemy could take next turn with three actions, minus a little for what we threaten.
static func _danger(s: GameState, side: int) -> float:
	var hurt := {}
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
	var total := 0.0
	if king_attackers > 0 and king != null:
		var saves := 0
		for g in s.near(king, side, 2):
			if g.form == "hero" and ((g.role == "Tanker" and s.units_dist(g, king) == 1) or "royal_switch" in g.slots):
				saves += 1
		total += KING_LOST if king_attackers > saves else 6.0
	var losses: Array = []
	for id in hurt:
		losses.append(worth(s, s.units[id]) * hurt[id])
	losses.sort()
	losses.reverse()
	for i in mini(3, losses.size()):
		total += losses[i] * [0.75, 0.5, 0.3][i]
	var gains: Array = chances.values()
	gains.sort()
	gains.reverse()
	for i in mini(2, gains.size()):
		total -= gains[i] * 0.12
	return total
