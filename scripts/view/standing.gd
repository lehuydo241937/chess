## What a faction is working towards, as a row of pictures: signs that light up when something
## is reached, and pips for the steps in between. The same is told in words in `tip`.
class_name Standing
extends RefCounted

const DIR := "res://scr/ui/portraits/"
const SCALES := {"dragon": 4, "dragoneye": 2}
const EGG_TURNS := {"wings": 6, "eye": 3}
const ROLE_SIGN := {"Supporter": "cross", "Archer": "arrow", "Fighter": "sword", "Tanker": "shield"}

static func of(s: GameState, side: int) -> Dictionary:
	match s.players[side].faction:
		"Iron Sovereignty": return _iron(s.players[side])
		"Eldritch Pact": return _eldritch(s, side)
		"Dragon Soul": return _dragon(s, side)
		"Aether-Mech": return _aether(s, side)
	return {"items": [], "tip": ""}

static func _sign(art: String, lit: bool, more := {}) -> Dictionary:
	return {"kind": "sign", "art": art, "lit": lit}.merged(more)

static func _pip(lit: bool) -> Dictionary:
	return {"kind": "pip", "lit": lit}

static func _iron(p: PlayerState) -> Dictionary:
	var items: Array = []
	var points := 0
	for tier in 3:
		while points < GameState.TIER_AT[tier]:
			items.append(_pip(p.research > points))
			points += 1
		items.append(_sign(Dress.path("Iron Sovereignty", ["heart", "spark", "sword"][tier]), p.tier > tier))
	var next: String = "All three are reached." if p.tier == 3 else "%d more for the next one." % (GameState.TIER_AT[p.tier] - p.research)
	return {"items": items, "tip": "Research, done by Scholars. Every Iron hero gets +1 HP, then +1 ability power, then +1 damage.\n" + next}

static func _eldritch(s: GameState, side: int) -> Dictionary:
	var brood := 0
	var ill := 0
	for u: UnitState in s.units.values():
		if u.side == side and u.form in ["helling", "husk"]:
			brood += u.offsets.size()
		elif u.side != side and u.infection > 0:
			ill += 1
	var hosts: Array = s.players[side].respawns
	var tip := "Hellings and Husks on the board: %d.\nInfected enemies: %d. A plain piece turns into your Thrall at 3, a hero at 5.\nVirus hosts on their way back: %d" % [brood, ill, hosts.size()]
	if not hosts.is_empty():
		tip += ", the next in %d" % hosts.map(func(r): return r.turns).min()
	return {"items": [_sign(DIR + "helling.png", brood > 0, {"count": brood}), _sign(Look.card_art("infest", "Eldritch Pact"), ill > 0, {"count": ill}),
		_sign(Look.hero_art("Eldritch Pact", "Pawn", "Fighter"), not hosts.is_empty(), {"count": hosts.size()})], "tip": tip + "."}

static func _dragon(s: GameState, side: int) -> Dictionary:
	var k := s.king_of(side)
	var form := k.form if k != null else ""
	var kind: String = "eye" if k != null and k.egg_kind == "eye" else "wings"
	var hatched: bool = form in SCALES
	var items := [_sign(DIR + "egg.png", form == "egg" or hatched)]
	var tip := "An egg card puts your King into a shell. What hatches is the strongest piece you can have."
	if hatched:
		for i in SCALES[form]:
			items.append(_pip(k.armor > i))
		tip = "%s has hatched. It has %d of %d scales left; they take damage before the King does." % ["The Elder Dragon" if form == "dragon" else "The Dragon-Eyed", k.armor, SCALES[form]]
	else:
		var turns: int = EGG_TURNS[kind]
		for i in turns:
			items.append(_pip(form == "egg" and turns - k.timer > i))
		if form == "egg":
			tip = "The egg hatches in %d turn%s. Until then the King cannot move." % [k.timer, "" if k.timer == 1 else "s"]
	items.append(_sign(DIR + ("dragoneye.png" if kind == "eye" else "dragon.png"), hatched))
	return {"items": items, "tip": tip}

static func _aether(s: GameState, side: int) -> Dictionary:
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
	var items: Array = GameData.ROLES.map(func(r): return _sign(Dress.path("Aether-Mech", ROLE_SIGN[r]), there.has(r), {"count": there.get(r, 0)}))
	items.append(_sign(DIR + "megamech.png", whole or there.size() >= 3))
	var tip := "The MegaMech has %d of 4 parts left. The numbers are their HP." % there.size() if whole else \
		"With heroes of three different roles on the board the King can assemble the MegaMech. You have %d: %s." % [there.size(), ", ".join(there.keys()) if not there.is_empty() else "none yet"]
	return {"items": items, "tip": tip}
