## Everything a player may know about a piece, in words and with maps of the squares it is
## about. The piece panel and the compendium only draw what is in here.
##
## {id, title, kind, faction, side, art, offsets, hp, max_hp, armor, shield, damage (-1: none),
##  size ("4 squares" or ""), role, types: [HeroType], heroes: [{role, name, types, hp, damage, size, offsets, art, gift}],
##  sections: [{name, entries: [{title, text, map, color, skill}]}]}
class_name Dossier
extends RefCounted

const WALK := {
	"pawn": "One square forward, two on its first move. Attacks diagonally forward.",
	"step_1": "One square in any direction.",
	"king": "One square in any direction.",
	"rook": "Any distance in a straight line.",
	"bishop": "Any distance diagonally.",
	"queen": "Any distance, straight or diagonal.",
	"queen_2": "Up to 2 squares, straight or diagonal.",
	"knight": "Jumps in an L, over anything in between.",
	"dragon": "Flies up to 3 squares, straight or diagonal, over anything in between.",
}
const SHOT := {
	"pawn_shot": "Shoots up to 2 squares forward, straight or diagonal, and stays where it is.",
	"queen_2_shot": "Shoots up to 2 squares in any direction and stays where it is.",
	"knight_shot": "Shoots at the squares it could jump to and stays where it is.",
}
## What a hero King does for the whole army.
const GIFT := {
	"Supporter": "All other heroes of his side heal 1 HP each turn.",
	"Archer": "His side draws 1 more card each turn.",
	"Fighter": "All other heroes of his side attack with +1 damage.",
	"Tanker": "All other heroes of his side get 1 shield each turn.",
}

const BODY := "Its whole body moves and hits every enemy it lands on."

static func _entry(title: String, text: String, map := {}, color := Look.IVORY) -> Dictionary:
	return {"title": title, "text": text, "map": map, "color": color, "skill": {}}

static func of(s: GameState, u: UnitState, viewer: int) -> Dictionary:
	var out := {
		"id": u.id, "title": u.title(), "kind": _kind(u), "faction": u.faction if u.faction != "" else s.players[u.side].faction, "side": u.side,
		"art": Look.unit_art(u), "offsets": u.offsets, "hp": u.hp, "max_hp": u.max_hp, "armor": u.armor, "shield": u.shield,
		"damage": -1 if u.form == "egg" or MoveFunctions.attack_pattern(u) == "none" else s.damage_of(u),
		"size": GameData.squares_text(u.offsets) if u.form != "helling" else "", "heroes": _heroes(s, u), "sections": [],
		"role": u.role if u.form == "hero" else "", "types": HeroType.of(u.faction, u.base, u.role) if u.form == "hero" else [],
	}
	if u.form == "megamech":  # its HP are those of its parts
		out.hp = u.parts.reduce(func(sum, p): return sum + p.hp, 0)
		out.max_hp = u.parts.reduce(func(sum, p): return sum + p.max, 0)
	for part in [["Right now", _state(s, u, viewer)], ["Moves", _moves(s, u)], ["Ability", _abilities(s, u)], ["Always on", _perks(s, u)], ["Carries", _gear(u, viewer)]]:
		if not part[1].is_empty():
			out.sections.append({"name": part[0], "entries": part[1]})
	if u.side != viewer:
		for section in out.sections:
			for e in section.entries:
				e.text = _from_outside(e.text)
	return out

## A text about "your" things, on the panel of a piece that is not yours.
static func _from_outside(text: String) -> String:
	return text.replace("Your pieces", "Its own pieces").replace("your own pieces", "its own pieces").replace("your pieces", "its own pieces").replace("your ", "its ")

static func _kind(u: UnitState) -> String:
	match u.form:
		"hero": return "%s %s" % [u.base, u.role]
		"normal": return "Plain piece"
		"thrall": return "Changed sides"
		"helling": return "Small monster"
		"husk": return "Walking body"
	return "King"

## What a rite can make of a plain piece, with the numbers it would have now.
static func _heroes(s: GameState, u: UnitState) -> Array:
	var out: Array = []
	if u.form == "normal" and GameData.pieces.get(u.faction, {}).has(u.base):
		for role in GameData.ROLES:
			var h := u.copy()
			h.form = "hero"
			h.role = role
			var body: Array = GameData.shape(u.faction, u.base, role, u.side)
			out.append({
				"role": role, "name": h.config().name, "types": HeroType.of(u.faction, u.base, role), "art": Look.unit_art(h),
				"hp": s.max_hp_of(h), "damage": -1 if MoveFunctions.attack_pattern(h) == "none" else s.damage_of(h),
				"size": GameData.squares_text(body), "offsets": body, "gift": GIFT[role] if u.base == "King" else "",
			})
	return out

static func _moves(s: GameState, u: UnitState) -> Array:
	if u.form == "egg":
		return [_entry("Moves", "It cannot move until it hatches.")]
	var text := moves_text(u)
	if u.base == "King" and not u.has_moved and u.form in ["normal", "hero"] and u.offsets.size() == 1:
		text += " May castle with a Rook that has not moved."
	return [_entry("Moves", text, Reach.of_moves(s, u))]

static func moves_text(u: UnitState) -> String:
	if u.form in ["helling", "megamech"]:
		return "One square in any direction." + ("" if u.offsets.size() == 1 else " " + BODY)
	var walk := MoveFunctions.move_pattern(u)
	var hit := MoveFunctions.attack_pattern(u)
	if walk == "none":
		return "It never moves and cannot attack." if hit == "none" else "It never moves, but attacks enemies next to it."
	var text: String = WALK[walk]
	if u.form == "thrall":
		text = text.replace("Any distance", "Up to 2 squares")
	if MoveFunctions.is_ranged(u):
		text += " " + SHOT.get(hit, "Shoots just as far and stays where it is.")
	elif u.offsets.size() > 1:
		text += " " + BODY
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
			out.append(_entry("Hero King", GIFT[u.role]))
		if u.role == "Supporter":
			out.append(_entry("+1 mana", "Each turn, for its side. A second Supporter does not add to it."))
		elif u.role == "Tanker" and u.base != "King":
			var guard := "Takes the hit for a piece next to it, once per enemy turn."
			if u.stunned > 0:
				guard = "Takes no hit for others while it is stunned."
			elif not u.guard_ready:
				guard = "Has taken a hit for another piece. It can do so again after its next turn has begun."
			out.append(_entry("Bodyguard", guard, Reach.of_role("Tanker", u.offsets)))
		if u.base == "Knight" and not MoveFunctions.is_rooted(u):
			out.append(_entry("Charge", "A kill with its attack gives 1 action back, once per turn."))
		elif u.base == "Bishop" and int(GameData.skills[SkillRules.ids(u)[0]].cooldown) > 1:
			out.append(_entry("Bishop", "Its ability is ready every turn, not every 2 turns."))
		elif u.base == "Queen":
			out.append(_entry("Queen", "Her ability has +1 power."))
		if s.is_host(u):
			out.append(_entry("Virus host", "Infects whoever kills it by 2, and whoever hurt it before by 1%s." % (". It returns once, 2 turns later" if u.lives > 0 else ""), {}, Look.SPORE))
		if u.faction == "Aether-Mech":
			var heals := u.base != "King"  # he has only 1 HP
			if u.evolved:
				out.append(_entry("Evolved", "+1 HP, +1 damage and +1 ability power. Scrap it steps on still heals it by 1." if heals else "+1 damage and +1 ability power.", {}, Color("53f0ff")))
			else:
				out.append(_entry("Scrap: %d of 3" % u.scrap, "Scrap it steps on heals 1 HP. Evolves with 3." if heals else "Collects Scrap he steps on. Evolves with 3.", {}, Color("53f0ff")))
	if u.form == "megamech":
		out.append(_entry("Scrap", "Each Scrap it steps on repairs its parts by 1 HP.", {}, Color("53f0ff")))
	if u.base == "King":
		out.append(_entry("The King", "Only an attack can kill him, and that ends the match."))
	return out

static func _gear(u: UnitState, viewer: int) -> Array:
	var out: Array = []
	for card in u.items + u.slots:
		var d: Dictionary = GameData.cards[card]
		if d.type != "Trap" or u.side == viewer:
			out.append(_entry(d.name, d.text, Reach.of_card(card, u.offsets, u.side), Look.TYPE_COLOR[d.type].lightened(0.3)))
	for card in u.stowed:
		if GameData.cards[card].type != "Trap" or u.side == viewer:
			out.append(_entry(GameData.cards[card].name, "The King has it again when he climbs out.", {}, Look.MUTED))
	for part in u.parts:
		var line := "%d of %d HP." % [part.hp, part.max]
		if part.trap != "" and u.side == viewer:
			line += " Trap: %s." % GameData.cards[part.trap].name
		out.append(_entry("%s part" % part.role, line, {}, Look.GOLD))
	return out

static func _state(s: GameState, u: UnitState, viewer: int) -> Array:
	var out: Array = []
	if u.form == "egg":
		out.append(_entry("Hatches in %d turn%s" % [u.timer, "" if u.timer == 1 else "s"], "", {}, Look.GOLD))
	if u.armor > 0:
		out.append(_entry("%d scale%s" % [u.armor, "" if u.armor == 1 else "s"], "Take damage before the King does." + (" Infection eats them too." if s.players[1 - u.side].faction == "Eldritch Pact" else ""), {}, Look.GOLD))
	if u.shield > 0:
		out.append(_entry("%d shield" % u.shield, "Takes damage first.", {}, Color("d8f6ff")))
	if u.infection > 0:
		var limit := s.infection_limit(u)
		out.append(_entry("Infected %d of %d" % [u.infection, limit], "At %d it changes sides and has only 1 HP. This never heals." % limit, {}, Look.SPORE))
	if u.stunned > 0:
		out.append(_entry("Stunned", "Cannot act on its next turn.", {}, Color("9fe8ff")))
	if u.next_bonus > 0:
		out.append(_entry("Next attack +%d" % u.next_bonus, "Already counted in the damage above.", {}, Look.GOLD))
	if s.can_move(u):
		var moves := u.extra + 1 if s.players[u.side].ap > 0 else u.free_moves
		if moves > 1:
			var price := "for 1 action each" if u.free_moves == 0 else "for free" if u.free_moves >= moves else "the first for free" if u.free_moves == 1 else "the first %d for free" % u.free_moves
			out.append(_entry("One more move" if moves == 2 else "%d more moves" % (moves - 1),
				"It can move or attack %s this turn, %s." % ["twice" if moves == 2 else "%d times" % moves, price], {}, Look.GOLD))
		elif u.free_moves > 0:
			out.append(_entry("Free move", "Its next move or attack needs no action.", {}, Look.GOLD))
	for o in u.offsets:
		var tile: Dictionary = s.tiles.get(u.pos + o, {})
		if tile.get("env", "") == "Eldritch Pact" and tile.owner != u.side and u.base != "King" and not u.is_token() and u.form != "thrall":
			out.append(_entry("On Eldritch land", "Infects it by 1 every 2nd turn, next on turn %d." % s.land_wakes_on(tile.owner), {}, Look.SPORE))
			break
	if u.side == s.turn and u.acted and u.form != "egg" and not MoveFunctions.is_rooted(u):
		if u.fresh:
			out.append(_entry("Just arrived", "Can act from the next turn on.", {}, Look.MUTED))
		else:
			var free: bool = s.skill_list(u).any(func(k): return k.why_not == "")
			out.append(_entry("Its move is used", "It can still use its ability." if free else "", {}, Look.MUTED))
	return out
