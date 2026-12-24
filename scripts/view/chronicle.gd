## Puts the actions of a match into words and pictures, for the timeline.
##
## An entry: {side, faction, kind, art, text, cells, secret}. `kind` is move, attack, skill or
## card; `cells` are the squares it was about; a secret one is only told to its own side.
class_name Chronicle
extends RefCounted

const KEEP := 10

## Describes an action before it is applied to `s`. `finish` adds how it ended.
static func entry(s: GameState, a: Dictionary) -> Dictionary:
	var side := s.turn
	var e := {"side": side, "turn": s.turn_number, "faction": s.players[side].faction, "kind": a.t, "art": "", "text": "", "cells": [], "secret": false}
	match a.t:
		"move":
			var u: UnitState = s.units[a.id]
			e.art = Look.unit_art(u)
			e.cells = s.cells_of(u)
			var victims := MoveFunctions.victims(s, u, a.to)
			if victims.is_empty():
				e.cells += u.offsets.map(func(o): return a.to + o)
				e.text = "%s from %s to %s" % [u.title(), Look.square_name(u.pos), Look.square_name(a.to)]
				if u.base == "King" and u.offsets.size() == 1 and absi(a.to.x - u.pos.x) == 2 and not u.has_moved:
					e.text = "The King castles"
				return e
			e.kind = "attack"
			for t in victims:
				e.cells += s.cells_of(t)
			e.by = u.title()
			e.victims = victims.map(func(t): return t.id)
			e.names = victims.map(func(t): return t.title())
			e.at = Look.square_name(a.to)
		"skill":
			var u: UnitState = s.units[a.id]
			e.art = Look.unit_art(u)
			e.cells = s.cells_of(u)
			if not a.to in e.cells:
				e.cells.append(a.to)
			e.text = "%s uses %s" % [u.title(), GameData.skills[a.skill].name]
		"card":
			var d: Dictionary = GameData.cards[a.card]
			e.art = Look.card_art(a.card, e.faction)
			e.secret = d.type == "Trap"
			e.text = d.name
			var u: UnitState = s.unit_at(a.to) if not d.target in ["none", "section", "home_empty", "dead_host"] else null
			if u != null:
				e.cells = s.cells_of(u)
				e.text += " on %s" % u.title()
			elif d.target == "home_empty":
				e.cells = [a.to]
				e.text += " on %s" % Look.square_name(a.to)
	return e

## Tells an attack that took something from one that only hurt it.
static func finish(e: Dictionary, events: Array) -> void:
	if e.kind != "attack":
		return
	var fell: bool = events.any(func(x): return x.e == "death" and x.id in e.victims)
	var whom: String = " and ".join(e.names) if e.names.size() < 3 else "%d enemies" % e.names.size()
	e.text = "%s %s %s on %s" % [e.by, "takes" if fell else "attacks", whom, e.at]

## The entry as `viewer` may read it.
static func seen_by(e: Dictionary, viewer: int) -> Dictionary:
	if not e.secret or e.side == viewer:
		return e
	var out := e.duplicate()
	out.text = "%s sets a trap" % Look.SIDE_NAME[e.side]
	out.art = Dress.path(e.faction, "emblem")
	out.cells = []
	return out
