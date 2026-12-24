## Everything a player may know about a piece, in words and with maps of the squares it is
## about. The piece panel and the compendium only draw what is in here.
##
## {id, title, kind, faction, side, art, offsets, hp, max_hp, armor, shield, damage (-1: none),
##  size ("2x2" or ""), heroes: [{role, name, size, art}],
##  sections: [{name, entries: [{title, text, map, color, skill}]}]}
class_name Dossier
extends RefCounted

const WALK := {
	"pawn": "One square forward, two from where it starts. Takes diagonally forward.",
	"step_1": "One square in any direction.",
	"king": "One square in any direction. Castles with a rook if neither has moved.",
	"rook": "Any distance along ranks and files.",
	"bishop": "Any distance along diagonals.",
	"queen": "Any distance, straight or diagonal.",
	"queen_2": "Up to 2 squares, straight or diagonal.",
	"knight": "Jumps in an L, over anything in between.",
	"dragon": "Flies up to 3 squares, straight or diagonal, over anything in between.",
}
const SHOT := {
	"pawn_shot": "Shoots up to 2 squares forward without moving.",
	"queen_2_shot": "Shoots up to 2 squares without moving.",
	"knight_shot": "Shoots where it could jump, without moving.",
}
const AURA := {
	"Supporter": "Your heroes heal 1 each turn.",
	"Archer": "You draw 1 more card each turn.",
	"Fighter": "Your heroes deal +1 damage.",
	"Tanker": "Your heroes start each turn with 1 shield.",
}

static func _entry(title: String, text: String, map := {}, color := Look.IVORY) -> Dictionary:
	return {"title": title, "text": text, "map": map, "color": color, "skill": {}}

static func of(s: GameState, u: UnitState, viewer: int) -> Dictionary:
	var out := {
		"id": u.id, "title": u.title(), "kind": _kind(u), "faction": u.faction if u.faction != "" else s.players[u.side].faction, "side": u.side,
		"art": Look.unit_art(u), "offsets": u.offsets, "hp": u.hp, "max_hp": u.max_hp, "armor": u.armor, "shield": u.shield,
		"damage": -1 if u.form == "egg" or MoveFunctions.attack_pattern(u) == "none" else s.damage_of(u),
		"size": GameData.size_text(u.offsets) if u.form != "helling" else "", "heroes": _heroes(u), "sections": [],
	}
	for part in [["Moves", _moves(s, u)], ["Ability", _abilities(s, u)], ["Always on", _perks(s, u)], ["Carries", _gear(u, viewer)], ["Right now", _state(s, u, viewer)]]:
		if not part[1].is_empty():
			out.sections.append({"name": part[0], "entries": part[1]})
	return out

static func _kind(u: UnitState) -> String:
	match u.form:
		"hero": return "%s %s" % [u.base, u.role]
		"normal": return "Plain piece" if u.items.is_empty() and u.slots.is_empty() else "Upgraded piece"
		"thrall": return "Infected %s" % u.base.to_lower()
		"helling", "husk": return "Spawn"
	return "King"

## What a rite can make of a plain piece.
static func _heroes(u: UnitState) -> Array:
	var out: Array = []
	if u.form == "normal" and GameData.pieces.get(u.faction, {}).has(u.base):
		for role in GameData.ROLES:
			out.append({"role": role, "name": GameData.hero(u.faction, u.base, role).name, "size": GameData.size_text(GameData.shape(u.faction, u.base, role, u.side)), "art": Look.hero_art(u.faction, u.base, role)})
	return out

static func _moves(s: GameState, u: UnitState) -> Array:
	if u.form == "egg":
		return [_entry("Moves", "It cannot move until it hatches.")]
	return [_entry("Moves", moves_text(u), Reach.of_moves(s, u))]

static func moves_text(u: UnitState) -> String:
	if u.form in ["helling", "megamech"]:
		return "One square in any direction." + ("" if u.offsets.size() == 1 else " The whole body moves and hits every enemy it lands on.")
	var walk := MoveFunctions.move_pattern(u)
	var hit := MoveFunctions.attack_pattern(u)
	if walk == "none":
		return "It cannot move or attack." if hit == "none" else "It cannot move, but strikes enemies beside it."
	var text: String = WALK[walk]
	if u.form == "thrall":
		text = text.replace("Any distance", "Up to 2 squares")
	if MoveFunctions.is_ranged(u):
		text += " " + SHOT.get(hit, "Shoots along the same lines without moving.")
	elif u.offsets.size() > 1:
		text += " Its whole body moves and hits every enemy it lands on."
	return text

static func _abilities(s: GameState, u: UnitState) -> Array:
	var out: Array = []
	for skill in s.skill_list(u):
		var e := _entry(skill.name, skill.text, Reach.of_skill(u, skill.id))
		e.skill = skill
		out.append(e)
	return out

static func _perks(s: GameState, u: UnitState) -> Array:
	var out: Array = []
	if u.form == "hero":
		if u.base == "King":
			out.append(_entry("King's aura", AURA[u.role]))
		elif u.role == "Supporter":
			out.append(_entry("Inspire", "1 extra mana at the start of your turn."))
		elif u.role == "Tanker":
			out.append(_entry("Bodyguard", "Once per enemy turn it takes a hit for an ally beside it.", Reach.of_role("Tanker", u.offsets)))
		if u.base == "Knight" and not MoveFunctions.is_rooted(u):
			out.append(_entry("Charge", "Taking a piece gives 1 AP back, once per turn."))
		elif u.base == "Bishop":
			out.append(_entry("Focus", "Its ability recharges 1 turn faster."))
		if s.is_host(u):
			out.append(_entry("Virus host", "Infects whoever kills it%s." % (" and returns once" if u.lives > 0 else ""), {}, Look.SPORE))
		if u.faction == "Aether-Mech" and u.base != "King":
			if u.evolved:
				out.append(_entry("Evolved", "+1 HP, damage and ability power.", {}, Color("53f0ff")))
			else:
				out.append(_entry("Evolution", "Collects the Scrap it steps on: %d of 3. Then it gains +1 HP, damage and ability power." % u.scrap, {}, Color("53f0ff")))
	elif u.form == "normal" and u.base != "King":
		out.append(_entry("Fragile", "Dies to any hit. A hero rite makes it stronger."))
	if u.base == "King":
		out.append(_entry("The King", "Only an attack can take it. If it falls, the match is lost."))
	return out

static func _gear(u: UnitState, viewer: int) -> Array:
	var out: Array = []
	for card in u.items + u.slots:
		var d: Dictionary = GameData.cards[card]
		if d.type != "Trap" or u.side == viewer:
			out.append(_entry(d.name, d.text, Reach.of_card(card, u.offsets, u.side), Look.TYPE_COLOR[d.type].lightened(0.3)))
	for part in u.parts:
		var line := "%d of %d HP." % [part.hp, part.max]
		if part.trap != "" and u.side == viewer:
			line += " Trap: %s." % GameData.cards[part.trap].name
		out.append(_entry("%s part" % part.role, line, {}, Look.GOLD))
	return out

static func _state(s: GameState, u: UnitState, _viewer: int) -> Array:
	var out: Array = []
	if u.form == "egg":
		out.append(_entry("Hatches in %d turn%s" % [u.timer, "" if u.timer == 1 else "s"], "Its shell takes %d more damage." % u.armor, {}, Look.GOLD))
	elif u.armor > 0:
		out.append(_entry("%d scale%s" % [u.armor, "" if u.armor == 1 else "s"], "They take damage before the King does." + (" Infection eats them too." if s.players[1 - u.side].faction == "Eldritch Pact" else ""), {}, Look.GOLD))
	if u.shield > 0:
		out.append(_entry("Shield %d" % u.shield, "Takes damage first. Lasts until its next turn.", {}, Color("d8f6ff")))
	if u.infection > 0:
		var limit := s.infection_limit(u)
		out.append(_entry("Infected %d of %d" % [u.infection, limit], "At %d it changes sides." % limit, {}, Look.SPORE))
	if u.stunned > 0:
		out.append(_entry("Stunned", "It misses its next turn.", {}, Color("9fe8ff")))
	if u.next_bonus > 0:
		out.append(_entry("Next attack +%d" % u.next_bonus, "", {}, Look.GOLD))
	if u.side == s.turn and u.acted and u.form != "egg":
		out.append(_entry("Has moved this turn", "", {}, Look.MUTED))
	return out
