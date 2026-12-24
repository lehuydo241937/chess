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
	return u.plain_name() if u.side == side else OTHER + " " + u.plain_name()

## What every piece is called right now by `side`: id -> name.
static func names(s: GameState, side: int) -> Dictionary:
	var out := {}
	for id in s.units:
		out[id] = _called(s.units[id], side)
	return out

## What the events of an action did, one line for each piece and thing. `before` are the names
## from before the action, `s` is the match after it.
static func results(events: Array, before: Dictionary, s: GameState) -> Array:
	var lines := {}  # what a line is about -> the line, in the order it happened
	var hurt := {}
	var spawned := {}
	for x in events:
		var id: int = x.get("id", 0)
		var who: String = before.get(id, s.units[id].plain_name() if s.units.has(id) else "")
		var now: String = s.units[id].plain_name() if s.units.has(id) else who
		match x.e:
			"damage":
				hurt[id] = hurt.get(id, 0) + x.n
				if not lines.has(id):
					lines[id] = ""
				if lines[id] == "" or lines[id].begins_with(who + " -"):
					lines[id] = "%s -%d HP" % [who, hurt[id]]
			"heal":
				if not lines.has(id):
					lines[id] = "%s +%d HP" % [who, x.n]
			"blocked":
				lines["block%d" % id] = "%s: shield takes %d" % [who, x.n]
			"infect":
				if not lines.has(id):
					lines[id] = "%s infected %d of %d" % [who, x.n, s.infection_limit(s.units[id]) if s.units.has(id) else x.n]
			"death":
				lines[id] = "%s dies" % who
			"convert":
				lines[id] = "%s changes sides" % who
			"stun":
				lines["stun%d" % id] = "%s is stunned" % who
			"guard":
				lines["guard%d" % id] = "%s takes the hit" % who
			"trap":
				lines["trap%d%s" % [id, x.card]] = "Trap: %s" % GameData.cards[x.card].name
			"transform", "promote", "egg", "hatch", "assemble":
				lines["new%d" % id] = "%s becomes %s" % [who, now]
			"evolve":
				lines["new%d" % id] = "%s evolves" % who
			"part_lost":
				lines["part%s" % x.role] = "%s loses its %s part" % [who, x.role]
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
