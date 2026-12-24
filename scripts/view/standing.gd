## What a faction is working towards, as a row of pictures: signs that light up when something
## is reached, and pips for the steps in between. Each of them carries its own words in `tip`.
class_name Standing
extends RefCounted

const DIR := "res://scr/ui/portraits/"
const SCALES := {"dragon": 4, "dragoneye": 2}
const EGG_TURNS := {"wings": 6, "eye": 3}
const ROLE_SIGN := {"Supporter": "cross", "Archer": "arrow", "Fighter": "sword", "Tanker": "shield"}

## `mine`: it is told to the player whose side this is.
static func of(s: GameState, side: int, mine := true) -> Dictionary:
	match s.players[side].faction:
		"Iron Sovereignty": return {"items": _iron(s.players[side], mine)}
		"Eldritch Pact": return {"items": _eldritch(s, side, mine)}
		"Dragon Soul": return {"items": _dragon(s, side, mine)}
		"Aether-Mech": return {"items": _aether(s, side, mine)}
	return {"items": []}

static func _sign(art: String, lit: bool, tip: String, more := {}) -> Dictionary:
	return {"kind": "sign", "art": art, "lit": lit, "tip": tip}.merged(more)

static func _pip(lit: bool, tip: String) -> Dictionary:
	return {"kind": "pip", "lit": lit, "tip": tip}

static func _iron(p: PlayerState, mine: bool) -> Array:
	var items: Array = []
	var points := 0
	var count := "Research: %d of %d.\nIt comes from Bishop heroes, Iron land and Blueprints." % [p.research, GameState.TIER_AT[2]]
	for tier in 3:
		while points < GameState.TIER_AT[tier]:
			items.append(_pip(p.research > points, count))
			points += 1
		var gift: String = ["+1 HP", "+1 ability power", "+1 damage"][tier]
		var state: String = "Reached." if p.tier > tier else "%d more research. It comes from Bishop heroes, Iron land and Blueprints." % (GameState.TIER_AT[tier] - p.research)
		items.append(_sign(Dress.path("Iron Sovereignty", ["heart", "spark", "sword"][tier]), p.tier > tier,
			"All %s heroes get %s at %d research.\n%s" % ["your" if mine else "enemy", gift, GameState.TIER_AT[tier], state]))
	return items

static func _eldritch(s: GameState, side: int, mine: bool) -> Array:
	var brood := 0
	var ill := 0
	for u: UnitState in s.units.values():
		if u.side == side and u.form in ["helling", "husk"]:
			brood += u.offsets.size()
		elif u.side != side and u.infection > 0:
			ill += 1
	var hosts: Array = s.players[side].respawns
	var back := "Virus hosts on their way back: %d." % hosts.size() if not hosts.is_empty() else "No Virus host is on its way back."
	if not hosts.is_empty():
		var turns: int = hosts.map(func(r): return r.turns).min()
		back += "\nThe next one returns in %d turn%s." % [turns, "" if turns == 1 else "s"]
	else:
		back += "\nAn Archer or Fighter that dies returns once, 2 turns later."
	return [
		_sign(DIR + "helling.png", brood > 0, "Hellings and Husks on the board: %d." % brood, {"count": brood}),
		_sign(Look.card_art("infest", "Eldritch Pact"), ill > 0,
			"%s: %d.\nA plain piece changes sides at 3, a hero at 5." % ["Infected enemies" if mine else "Your infected pieces", ill], {"count": ill}),
		_sign(Look.hero_art("Eldritch Pact", "Pawn", "Fighter"), not hosts.is_empty(), back, {"count": hosts.size()})]

static func _dragon(s: GameState, side: int, mine: bool) -> Array:
	var k := s.king_of(side)
	var form := k.form if k != null else ""
	var kind: String = "eye" if k != null and k.egg_kind == "eye" else "wings"
	var hatched: bool = form in SCALES
	var king := "your King" if mine else "the enemy King"
	var egg := "An egg card puts %s into a shell.\nWhen it hatches he is a dragon." % king
	var items: Array = []
	if hatched:
		egg = "The egg has hatched: %s is a dragon." % king
		items.append(_sign(DIR + "egg.png", true, egg))
		for i in SCALES[form]:
			items.append(_pip(k.armor > i, "Scales: %d of %d.\nThey take damage before %s does." % [k.armor, SCALES[form], king]))
	else:
		var wait := "Not started: no egg card has been played."
		if form == "egg":
			wait = "The egg hatches in %d turn%s.\nUntil then %s cannot move." % [k.timer, "" if k.timer == 1 else "s", king]
			egg = wait
		items.append(_sign(DIR + "egg.png", form == "egg", egg))
		var turns: int = EGG_TURNS[kind]
		for i in turns:
			items.append(_pip(form == "egg" and turns - k.timer > i, wait))
	var name := "The Dragon-Eyed" if kind == "eye" else "The Elder Dragon"
	var what := "2 scales, and all heroes of the side get +1 HP, damage and ability power." if kind == "eye" else "4 squares, 4 scales, 2 damage, and it breathes fire."
	items.append(_sign(DIR + ("dragoneye.png" if kind == "eye" else "dragon.png"), hatched, "%s: %s" % [name, what]))
	return items

static func _aether(s: GameState, side: int, mine: bool) -> Array:
	var k := s.king_of(side)
	var whole: bool = k != null and k.form == "megamech"
	var there := {}
	if whole:
		for part in k.parts:
			there[part.role] = part.hp
	else:
		for u: UnitState in s.units.values():
			if u.side == side and u.form == "hero" and u.base != "King":
				there[u.role] = 0
	var items: Array = GameData.ROLES.map(func(r):
		var tip := "%s on the board." % r if there.has(r) else "No %s on the board yet." % r
		if whole:
			tip = "%s part of the MegaMech: %d HP." % [r, there[r]] if there.has(r) else "The %s part is lost." % r
		return _sign(Dress.path("Aether-Mech", ROLE_SIGN[r]), there.has(r), tip, {"count": there.get(r, 0)}))
	var king := "Your King" if mine else "The enemy King"
	items.append(_sign(DIR + "megamech.png", whole or there.size() >= 3, "The MegaMech has %d of 4 parts." % there.size() if whole else \
		"MegaMech: %s can build it from heroes of 3 different classes.\nThere are %d now." % [king, there.size()]))
	return items
