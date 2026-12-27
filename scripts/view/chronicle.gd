## Puts the actions of a match into words and pictures, for the timeline.
##
## An entry: {side, turn, faction, kind, art, text, more, cells, secret}. `kind` is move, attack,
## skill or card; `more` tells what came of it, a line for each piece; `cells` are the squares
## it was about; a secret one is only told to its own side.
class_name Chronicle
extends RefCounted

const KEEP := 10
## More lines than this are summed up.
const LINES := 5
## Stands before every piece that does not belong to whoever made the move. The timeline puts in
## "enemy", "your" or a colour, depending on who reads it.
const OTHER := "{other}"

## Describes an action before it is applied to `s`. `finish` adds how it ended.
static func entry(s: GameState, a: Dictionary) -> Dictionary:
	var side := s.turn
	var e := {"side": side, "turn": s.turn_number, "faction": s.players[side].faction, "kind": a.t, "art": "", "text": "", "more": [], "cells": [], "secret": false}
	match a.t:
		"move":
			var u: UnitState = s.units[a.id]
			e.art = Look.unit_art(u)
			e.cells = s.cells_of(u)
			var victims := MoveFunctions.victims(s, u, a.to)
			if victims.is_empty():
				e.cells += u.offsets.map(func(o): return a.to + o)
				e.text = "%s from %s to %s" % [u.plain_name(), Look.square_name(u.pos), Look.square_name(a.to)]
				if u.base == "King" and u.offsets.size() == 1 and absi(a.to.x - u.pos.x) == 2 and not u.has_moved:
					e.text = "The King castles"
				return e
			e.kind = "attack"
			for t in victims:
				e.cells += s.cells_of(t)
			var names := victims.map(func(t): return _called(t, side))
			e.text = "%s attacks %s" % [u.plain_name(), " and ".join(names) if names.size() < 3 else "%d enemies" % names.size()]
		"skill":
			var u: UnitState = s.units[a.id]
			e.art = Look.unit_art(u)
			e.cells = s.cells_of(u)
			if not a.to in e.cells:
				e.cells.append(a.to)
			e.text = "%s uses %s" % [u.plain_name(), GameData.skills[a.skill].name]
		"card":
			if a.card == "":  # a trap of an enemy on the server, who tells no more than that
				e.secret = true
				return e
			var d: Dictionary = GameData.cards[a.card]
			e.art = Look.card_art(a.card, e.faction)
			e.secret = d.type == "Trap"
			e.text = d.name
			var u: UnitState = s.unit_at(a.to) if not d.target in ["none", "section", "home_empty", "dead_host"] else null
			if u != null:
				e.cells = s.cells_of(u)
				e.text += " on %s" % _called(u, side)
			elif d.target == "home_empty":
				e.cells = [a.to]
				e.text += " on %s" % Look.square_name(a.to)
	return e

static func _called(u: UnitState, side: int) -> String:
	return u.plain_name() if u.side == side else OTHER + " " + u.plain_name().trim_prefix("The ")

## What every piece is called right now by `side`: id -> name.
static func names(s: GameState, side: int) -> Dictionary:
	var out := {}
	for id in s.units:
		out[id] = _called(s.units[id], side)
	return out

## What the events of an action did, one line for each piece and thing. `before` are the names
## from before the action, `s` is the match after it. With `left` a hurt piece also tells what it has left.
static func results(events: Array, before: Dictionary, s: GameState, left := false) -> Array:
	var lines := {}  # what a line is about -> the line, in the order it happened
	var hurt := {}
	var spawned := {}
	for x in events:
		var id: int = x.get("id", 0)
		var who: String = before.get(id, s.units[id].plain_name() if s.units.has(id) else "")
		var now: String = s.units[id].plain_name() if s.units.has(id) else who
		match x.e:
			"damage":
				var what: String = "scales" if x.get("scales", false) else "HP"
				var part: String = x.get("part", "")
				var key := "%d%s%s" % [id, what, part]
				hurt[key] = hurt.get(key, 0) + x.n
				var about: Variant = "part%d%s" % [id, part] if part != "" else id  # every part of a MegaMech has its own line
				var name := who if part == "" else "%s, %s part" % [who, part]
				if not lines.has(about):
					lines[about] = ""
				if lines[about] == "" or lines[about].begins_with(name + " -"):
					lines[about] = "%s -%d %s" % [name, hurt[key], "scale" if what == "scales" and hurt[key] == 1 else what]
					if left and s.units.has(id):
						var u: UnitState = s.units[id]
						var rest: Array = u.parts.filter(func(p): return p.role == part).map(func(p): return p.hp)
						lines[about] += ", %d left" % (u.armor if what == "scales" else rest[0] if not rest.is_empty() else u.hp if part == "" else 0)
			"heal":
				if not lines.has(id):
					lines[id] = "%s +%d HP" % [who, x.n]
			"blocked":
				lines["block%d" % id] = "%s: shield takes %d" % [who, x.n]
			"infect":
				lines["ill%d" % id] = "%s infected %d of %d" % [who, x.n, s.infection_limit(s.units[id]) if s.units.has(id) else x.n]
			"death":
				lines.erase("ill%d" % id)
				lines[id] = "%s dies" % who
			"convert":
				lines.erase("ill%d" % id)
				lines[id] = "%s changes sides, now 1 HP" % who
			"aside":
				lines["aside%d" % id] = "%s steps aside" % who
			"stun":
				lines["stun%d" % id] = "%s is stunned" % who
			"guard":
				lines["guard%d" % id] = "%s takes the hit" % who
			"trap":
				lines["trap%d%s" % [id, x.card]] = "Trap: %s" % GameData.cards[x.card].name
			"transform", "promote", "egg", "hatch", "assemble":
				lines["new%d" % id] = "%s becomes %s" % [who, now] if who != now else "%s gets a part back" % who
			"evolve":
				lines["new%d" % id] = "%s evolves" % who
			"part_lost":
				lines["part%d%s" % [id, x.role]] = "%s loses its %s part" % [who, x.role]
			"disassemble":
				lines["new%d" % id] = "The King climbs out"
			"scrap_taken":
				lines["scrap%d" % id] = "%s collects %d Scrap" % [who, x.n]
			"join":
				lines["new%d" % id] = "A flock of %d" % s.units[id].offsets.size() if s.units.has(id) else ""
			"spawn":
				spawned[now] = spawned.get(now, 0) + 1
			"tier":
				lines["tier"] = "Research reaches %d" % GameState.TIER_AT[x.tier - 1]
	for what in spawned:
		lines["spawn" + what] = "New: %s" % what if spawned[what] == 1 else "New: %d x %s" % [spawned[what], what]
	var out := lines.values().filter(func(l): return l != "")
	if out.size() > LINES:
		out = out.slice(0, LINES - 1) + ["and %d more" % (out.size() - LINES + 1)]
	return out

## The lines with every piece of the other side called by what the reader calls that side.
static func read(lines: Array, other_side: String) -> Array:
	var other: String = {"You": "your", "Enemy": "enemy"}.get(other_side, other_side)
	return lines.map(func(l): return (other[0].to_upper() + other.substr(1) + l.substr(OTHER.length()) if l.begins_with(OTHER) else l).replace(OTHER, other))

## The match after an action, tried out on a copy that holds only what its player may know.
## Null if it cannot be done.
static func foresee(s: GameState, a: Dictionary) -> GameState:
	if a.is_empty():
		return null
	var t := s.clone_seen_by(s.turn, 1)
	t.recording = true
	return t if t.apply(a) else null

## What an action will do. `t` is the match after it, from `foresee`. The first line is the action itself.
static func preview(s: GameState, a: Dictionary, t: GameState) -> Array:
	var side := s.turn
	var out: Array = []
	var events := t.events
	match a.t:
		"move":
			var by: UnitState = s.units[a.id]
			var hit: Array = MoveFunctions.victims(s, by, a.to)
			if hit.is_empty():
				events = []
			else:
				out.append("%d damage" % s.damage_of(by))
				if t.winner == side:
					return ["Kills the King"]
				if hit.size() == 1:
					out[0] = "%s, %s" % [out[0], _fate(hit[0], t)]
					var told: Array = [hit[0].id] + events.filter(func(e): return e.e == "guard").map(func(e): return e.id)
					events = events.filter(func(e): return not e.get("id", 0) in told and e.e != "move")
		"skill":
			var ap := int(GameData.skills[a.skill].ap)
			out.append("%s, %d action%s" % [GameData.skills[a.skill].name, ap, "" if ap == 1 else "s"])
		"card":
			out.append("%d mana" % CardRules.cost(a.card, s.unit_at(a.to)))
			if CardRules.ap_cost(a.card, s.unit_at(a.to)) > 1:
				out[0] += ", %d actions" % CardRules.ap_cost(a.card, s.unit_at(a.to))
			if GameData.cards[a.card].target == "ally_rite":
				events = events.filter(func(e): return e.e == "aside")
	out.append_array(results(events, names(s, side), t, true))
	if a.get("card", a.get("skill", "")) in ["stim", "overdrive"] and t.players[side].ap < 1:
		out.append("No action left for the extra move.")
	if t.winner == -1:
		var foes := t.king_danger(side)
		var before := s.king_danger(side)
		if before.is_empty() and foes.size() == 1:
			out.append("The %s can kill your King then!" % foes[0].plain_name())
		elif before.is_empty() and not foes.is_empty():
			out.append("%d pieces%s can kill your King then!" % [foes.size(), " together" if t.king_danger(side, 1).is_empty() else ""])
		elif not before.is_empty() and foes.is_empty():
			out.append("Your King is safe then.")
	return out

## What becomes of a piece that is attacked. `t` is the match after it.
static func _fate(u: UnitState, t: GameState) -> String:
	for e in t.events:
		if e.e == "guard" and e.get("for", 0) == u.id:
			return "%s takes the hit" % t.units[e.id].plain_name() if t.units.has(e.id) else "its guard takes the hit and dies"
	if not t.units.has(u.id):
		return "dies"
	var now: UnitState = t.units[u.id]
	if now.side != u.side:
		return "changes sides, now 1 HP"
	for i in u.parts.size():
		var after: Array = now.parts.filter(func(p): return p.role == u.parts[i].role)
		if after.is_empty():
			return "destroys the %s part" % u.parts[i].role
		if after[0].hp < u.parts[i].hp:
			return "%s part: %d HP left" % [u.parts[i].role, after[0].hp]
	if now.armor < u.armor:
		return "breaks the scales, it lives" if now.armor == 0 else "%d scale%s left" % [now.armor, "" if now.armor == 1 else "s"]
	return "%d HP left" % now.hp if now.hp < u.hp else "the shield stops it"

## The entry as `viewer` may read it.
static func seen_by(e: Dictionary, viewer: int) -> Dictionary:
	if not e.secret or e.side == viewer:
		return e
	var out := e.duplicate()
	out.text = "A hidden trap on a hero"
	out.art = Dress.path(e.faction, "emblem")
	out.cells = []
	out.more = []
	return out
