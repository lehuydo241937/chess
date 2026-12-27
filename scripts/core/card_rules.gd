## Cards: what they cost, where they can be played and what they do.
class_name CardRules
extends RefCounted

## The pieces a card has to be used near to ("from" in cards.json), in words.
const NEAR := {"hero king": "your heroes or your King", "hero helling": "your heroes or Hellings"}

static func cost(card: String, target: UnitState = null) -> int:
	var c := int(GameData.cards[card].cost)
	if c >= 0:
		return c
	return int(GameData.rite_cost[target.base]) if target != null else 2

static func ap_cost(card: String, target: UnitState = null) -> int:
	return 2 if GameData.cards[card].type == "Transformation" and target != null and target.base == "King" else 1

## The actions that have to be left. After Haste one more is needed, or it would be for nothing.
static func ap_needed(card: String, target: UnitState = null) -> int:
	return ap_cost(card, target) + int(card == "haste")

static func _act(card: String, to := Vector2i.ZERO, section := "") -> Dictionary:
	return {"t": "card", "card": card, "to": to, "section": section}

## Why the card would do nothing for this piece, or nothing it is meant for; empty if it helps.
static func useless(u: UnitState, card: String) -> String:
	match card:
		"haste":
			if u.stunned > 0:
				return "It is stunned"
			if u.fresh:
				return "It can act from the next turn on"
			if MoveFunctions.is_rooted(u) and MoveFunctions.attack_pattern(u) == "none":
				return "It can neither move nor attack"
		"overdrive":
			if u.stunned > 0:
				return "It is stunned"
			if u.fresh:
				return "It can act from the next turn on"
		"aegis":
			if u.shield >= GameState.SHIELD_LIMIT:
				return "It has %d shield already" % GameState.SHIELD_LIMIT
		"rune_ward":
			if u.is_bare_king():
				return "A King without scales gets no shield"
		"recall", "royal_switch", "winged_boots":
			if MoveFunctions.is_rooted(u):
				return "A building never moves"
			if card == "winged_boots" and MoveFunctions.reaches(u):
				return "It can go there already"
		"jump_jets":
			if MoveFunctions.reaches(u, true):
				return "It jumps like this already"
		"iron_sword", "rune_might", "parasite_crown", "vampire_fang":
			if MoveFunctions.attack_pattern(u) == "none":
				return "It cannot attack"
			if card == "vampire_fang" and u.max_hp < 2:
				return "It has only 1 HP"
	return ""

## Why the card cannot be played at all right now; empty if it can.
static func why_not(s: GameState, card: String) -> String:
	if not options(s, card).is_empty():
		return ""
	var p := s.players[s.turn]
	if p.ap < 1:
		return "No actions left"
	if p.mana < cost(card):
		return "Needs %d mana, you have %d" % [cost(card), p.mana]
	if GameData.cards[card].has("reach"):
		return "No enemy " + _reach_text(card)
	if s.units.values().any(func(u): return _fits(s, u, GameData.cards[card].target, card, s.turn) and p.ap < ap_needed(card, u)):
		return _too_few_actions(card)
	if s.units.values().any(func(u): return u.side == s.turn and useless(u, card) != "" and _may(s, u, GameData.cards[card].target, card, s.turn)):
		return "It would not help any of your pieces"
	return {"ally_hurt": "No piece is hurt", "ally_acted": "No piece has moved yet", "ally_trap": "Traps go on heroes with a free place",
		"ally_item_hero": "Only for a hero with a free place", "ally_hero_body": "Needs a hero with 2 HP or more", "ally_item_slider": "Only for a Rook, Bishop or Queen",
		"ally_rite": "No plain piece you can pay for", "king_egg": "Your King has been an egg already", "dead_host": "No Virus host is on its way back",
		"rebuild": "No MegaMech part is lost, and no hero can evolve", "ally_cooling": "All abilities are ready", "ally_item": "No piece has a free place",
		"ally_item_body": "No piece has a free place", "ally_rune": "No piece has a free place", "section": "You have all the land there is",
		"home_empty": "Your half is full"}.get(GameData.cards[card].target, "No piece to play it on")

static func _too_few_actions(card: String) -> String:
	return "Needs 2 actions: 1 for the card, 1 to move" if card == "haste" else "The King needs 2 actions"

## Why it cannot be played on this piece; empty if it can.
static func why_not_on(s: GameState, card: String, u: UnitState) -> String:
	var side := s.turn
	var p := s.players[side]
	var target: String = GameData.cards[card].target
	if target in ["none", "section", "home_empty", "dead_host"]:
		return ""
	var fits := _fits(s, u, target, card, side)
	if fits and p.mana >= cost(card, u):
		return "" if p.ap >= ap_needed(card, u) else _too_few_actions(card)
	if target == "enemy_body":
		if u.side == side:
			return "Only for an enemy"
		return "Too far: only " + _reach_text(card) if _can_suffer(u, card) and not _in_reach(s, u, card, side) else "Not on this piece"
	if u.side != side:
		return "Only for your own pieces"
	if useless(u, card) != "" and _may(s, u, target, card, side):
		return useless(u, card)
	if target == "ally_rite":
		if u.form == "hero":
			return "This piece is a hero already"
		if u.form != "normal":
			return "This piece cannot become a hero"
		if not fits:
			return "No room: a %s %s covers %s" % [u.base, GameData.cards[card].role, GameData.squares_text(GameData.shape(u.faction, u.base, GameData.cards[card].role, side))]
		return "A %s needs %d mana, you have %d" % [u.base, cost(card, u), p.mana]
	if target == "ally_trap" and not u.is_heroic():
		return "Traps go on heroes"
	if target == "ally_acted":
		return "This piece has not moved yet"
	if target == "ally_hurt":
		return "This piece is not hurt"
	if target in ["ally_trap", "ally_item", "ally_item_body", "ally_rune", "ally_item_hero"] and u.base != "King":
		return "No free place on this piece" if u.form in ["normal", "hero"] else "This piece cannot carry anything"
	return "Not on the King" if u.base == "King" else "Not on this piece"

## "within 2 squares of your heroes or your King"
static func _reach_text(card: String) -> String:
	return "within %d squares of %s" % [int(GameData.cards[card].reach), NEAR[GameData.cards[card]["from"]]]

## The own pieces a card with a range is used from.
static func sources(s: GameState, card: String, side: int) -> Array:
	var kinds: String = GameData.cards[card]["from"]
	return s.units.values().filter(func(u): return u.side == side and (u.form in kinds or (u.base == "King" and "king" in kinds)))

static func _in_reach(s: GameState, u: UnitState, card: String, side: int) -> bool:
	return not GameData.cards[card].has("reach") or sources(s, card, side).any(func(t): return s.units_dist(t, u) <= int(GameData.cards[card].reach))

## Every way the active player can play this card right now, as ready-made actions.
static func options(s: GameState, card: String) -> Array:
	var side := s.turn
	var p := s.players[side]
	var d: Dictionary = GameData.cards[card]
	var out: Array = []
	if p.ap < 1 or p.mana < cost(card):
		return out
	match d.target:
		"none":
			out.append(_act(card))
		"dead_host":
			if not p.respawns.is_empty():
				out.append(_act(card))
		"section":
			for key in sections(s, side):
				out.append(_act(card, Vector2i.ZERO, key))
		"home_empty":
			for c in GameState.section_cells(side, "home"):
				if s.is_free(c):
					out.append(_act(card, c))
		_:
			for u in s.units.values():
				if _fits(s, u, d.target, card, side) and p.mana >= cost(card, u) and p.ap >= ap_needed(card, u):
					out.append(_act(card, u.pos))
	return out

static func sections(s: GameState, side: int) -> Array:
	var p := s.players[side]
	if not p.sections.has("home"):
		return ["home"]
	var out: Array = []
	if p.faction == "Eldritch Pact":
		for key in p.sections:
			if p.sections[key] < 2:
				out.append(key)
	if p.sections.size() < 3:
		for key in ["left", "right", "back"]:
			if not s.tiles.has(GameState.section_cells(side, key)[0]):
				out.append(key)
	return out

## Does a harmful card do anything to this piece?
static func _can_suffer(u: UnitState, card: String) -> bool:
	return u.can_be_infected() if card == "infest" else u.base != "King"

static func _fits(s: GameState, u: UnitState, target: String, card: String, side: int) -> bool:
	return _may(s, u, target, card, side) and (target == "enemy_body" or useless(u, card) == "")

## Whether the piece is one of those the card is for.
static func _may(s: GameState, u: UnitState, target: String, card: String, side: int) -> bool:
	if target == "enemy_body":
		return u.side != side and _can_suffer(u, card) and _in_reach(s, u, card, side)
	if u.side != side:
		return false
	var king := u.base == "King"
	match target:
		"ally_hurt":
			return u.hp < u.max_hp or u.parts.any(func(part): return part.hp < part.max)
		"ally_acted":
			return u.acted and u.form != "egg"
		"ally_body":
			return not king
		"ally_hero_body":
			return u.form == "hero" and not king and u.hp > 1
		"ally_recall":
			return not king and _recall_cell(s, u) != null
		"ally_rune":
			return _slot_free(u)
		"ally_item":
			return _item_free(u)
		"ally_item_body":
			return _item_free(u) and not king
		"ally_item_slider":
			return _item_free(u) and u.base in ["Rook", "Bishop", "Queen"] and not "longscope" in u.items and not MoveFunctions.is_rooted(u)
		"ally_item_hero":
			return _item_free(u) and u.form == "hero"
		"ally_trap":
			if u.form == "megamech":
				return card != "royal_switch" and u.parts.any(func(part): return part.trap == "")
			return u.is_heroic() and u.slots.size() < 2 and not (card == "royal_switch" and (king or u.offsets.size() > 1))
		"ally_rite":
			return u.form == "normal" and not s.room_for(u, GameData.shape(u.faction, u.base, GameData.cards[card].role, side)).is_empty()
		"king_egg":
			return king and u.form in ["normal", "hero"]
		"ally_scrap":
			return not s.free_cells_around(u).is_empty()
		"rebuild":
			return (u.form == "megamech" and not u.lost.is_empty()) or (u.form == "hero" and not king and not u.evolved)
		"ally_cooling":
			return not u.cooldowns.is_empty()
	return false

static func _item_free(u: UnitState) -> bool:
	if u.is_heroic():
		return u.items.size() < 2
	return u.form == "normal" and u.items.is_empty() and u.slots.is_empty()

static func _slot_free(u: UnitState) -> bool:
	if u.is_heroic():
		return u.slots.size() < 2
	return u.form == "normal" and u.items.is_empty() and u.slots.is_empty()

static func _recall_cell(s: GameState, u: UnitState):
	var k := s.king_of(u.side)
	var best = null
	var least := 999
	for c in s.tiles:
		if c == u.pos or not s.fits(u, c):
			continue
		var d := 999
		for o in u.offsets:
			d = mini(d, s.unit_dist(k, c + o))
		if d < least:
			least = d
			best = c
	return best

static func random_card(s: GameState, side: int) -> String:
	var pool: Array = []
	for id in GameData.cards:
		var d: Dictionary = GameData.cards[id]
		if d.type in ["Spell", "Item", "Rune"] and d.faction in ["", s.players[side].faction]:
			pool.append(id)
	return pool[s.roll(pool.size())]

static func play(s: GameState, a: Dictionary) -> bool:
	var side := s.turn
	var p := s.players[side]
	var card: String = a.card
	if not card in p.hand:
		return false
	var legal := false
	for o in options(s, card):
		if o.to == a.to and o.section == a.get("section", ""):
			legal = true
			break
	if not legal:
		return false
	var d: Dictionary = GameData.cards[card]
	var u: UnitState = s.unit_at(a.to) if not d.target in ["none", "section", "home_empty", "dead_host"] else null
	p.mana -= cost(card, u)
	p.ap -= ap_cost(card, u)
	p.hand = GameState._without(p.hand, card)
	p.discard = p.discard + [card]
	s.ev({"e": "card", "side": side, "card": card, "id": u.id if u != null else 0, "to": a.to})
	match d.type:
		"Transformation":
			s.make_hero(u, d.role)
			s.ev({"e": "transform", "id": u.id})
		"Item":
			u.items = u.items + [card]
			s.refresh_hp(u) if card == "plate_armor" else null
			s.ev({"e": "equip", "id": u.id})
		"Rune":
			u.slots = u.slots + [card]
			s.ev({"e": "equip", "id": u.id})
		"Trap":
			_set_trap(u, card)
			s.ev({"e": "trap_set", "id": u.id})
		"Dimension":
			s.shape_land(side, a.section)
		_:
			_spell(s, card, u, a.to)
	return true

static func _set_trap(u: UnitState, card: String) -> void:
	if u.form != "megamech":
		u.slots = u.slots + [card]
		return
	u.parts = u.parts.duplicate(true)
	for part in u.parts:
		if part.trap == "":
			part.trap = card
			return

static func _spell(s: GameState, card: String, u: UnitState, to: Vector2i) -> void:
	var side := s.turn
	var p := s.players[side]
	match card:
		"mend":
			s.mend(u, 3)
		"haste":
			u.acted = false
			s.ev({"e": "buff", "id": u.id})
		"aegis":
			s.add_shield(u, 2)
		"insight":
			s.draw(side)
			s.draw(side)
		"war_cry":
			p.war_cry = true
			for t in s.units.values():
				if t.side == side:
					s.ev({"e": "buff", "id": t.id})
		"recall":
			s.step_to(u, _recall_cell(s, u), "warp")
		"blueprints":
			s.add_research(side, 3)
		"overdrive":
			u.hp -= 1
			s.ev({"e": "damage", "id": u.id, "n": 1, "at": u.pos})
			u.next_bonus += 2
			s.grant_move(u)
			s.ev({"e": "buff", "id": u.id})
		"conscription":
			var pawn := s.add_piece(side, "Pawn", to)
			pawn.has_moved = true
			pawn.acted = true
			pawn.fresh = true
			s.ev({"e": "spawn", "id": pawn.id})
		"infest":
			s.infect(u, 1, side)
		"brood_surge":
			for i in 2:
				var c = _brood_cell(s, side)
				if c != null:
					s.spawn_helling(side, c)
		"dark_rebirth":
			p.respawns = p.respawns.map(func(r): return {"base": r.base, "role": r.role, "lives": r.lives, "turns": 1})
			s._return_hosts()
		"egg_wings", "egg_eye":
			u.form = "egg"
			u.egg_kind = "wings" if card == "egg_wings" else "eye"
			u.timer = 6 if card == "egg_wings" else 4
			u.armor = 2
			u.role = ""
			s.ev({"e": "egg", "id": u.id})
		"incubate":
			s.advance_egg(s.king_of(side))
			s.draw(side)
		"wyrmfire":
			s.hit(u, 2, "spell", null, to)
		"scrap_drop":
			for i in 2:
				var free := s.free_cells_around(u)
				s.add_scrap(free[s.roll(free.size())], 1)
		"rebuild":
			if u.form == "hero":
				s.evolve(u)
				return
			for role in GameState.PART_ORDER:
				if role in u.lost:
					u.parts = u.parts + [{"role": role, "hp": GameState.PART_HP, "max": GameState.PART_HP, "trap": ""}]
					u.lost = GameState._without(u.lost, role)
					break
			s.ev({"e": "assemble", "id": u.id, "absorbed": []})
		"overclock":
			u.cooldowns = {}
			s.ev({"e": "buff", "id": u.id})
		_:
			push_error("Card without an effect: " + card)

static func _brood_cell(s: GameState, side: int):
	var free: Array = []
	for t in s.units.values():
		if t.side == side and t.form == "hero" and t.base != "King" and MoveFunctions.is_rooted(t):
			free.append_array(s.free_cells_around(t))
	if free.is_empty():
		free = GameState.section_cells(side, "home").filter(func(c): return s.is_free(c))
	return free[s.roll(free.size())] if not free.is_empty() else null
