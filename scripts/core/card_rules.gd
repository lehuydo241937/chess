## Cards: what they cost, where they can be played and what they do.
class_name CardRules
extends RefCounted

static func cost(card: String, target: UnitState = null) -> int:
	var c := int(GameData.cards[card].cost)
	if c >= 0:
		return c
	return int(GameData.rite_cost[target.base]) if target != null else 2

static func ap_cost(card: String, target: UnitState = null) -> int:
	return 2 if GameData.cards[card].type == "Transformation" and target != null and target.base == "King" else 1

static func _act(card: String, to := Vector2i.ZERO, section := "") -> Dictionary:
	return {"t": "card", "card": card, "to": to, "section": section}

## Every way the active player can play this card right now, as ready-made actions.
## Why a rite cannot be used on this piece although it is the right kind; empty if it can.
static func no_room(s: GameState, card: String, u: UnitState) -> String:
	if GameData.cards[card].target != "ally_rite" or u.side != s.turn or u.form != "normal":
		return ""
	var shape := GameData.shape(u.faction, u.base, GameData.cards[card].role, u.side)
	if not s.room_for(u, shape).is_empty():
		return ""
	return "No room: a %s hero covers %s squares" % [u.base.to_lower(), GameData.size_text(shape)]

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
				if _fits(s, u, d.target, card, side) and p.mana >= cost(card, u) and p.ap >= ap_cost(card, u):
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

static func _fits(s: GameState, u: UnitState, target: String, card: String, side: int) -> bool:
	if target == "enemy_body":
		if u.side != side and card == "infest" and u.armor > 0:
			return true
		if u.side == side or u.base == "King":
			return false
		return card != "infest" or not (u.is_token() or u.form == "thrall")
	if u.side != side:
		return false
	var king := u.base == "King"
	match target:
		"ally_hurt":
			return u.hp < u.max_hp or u.parts.any(func(part): return part.hp < part.max)
		"ally_acted":
			return u.acted and u.form != "egg" and u.stunned == 0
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
			return (u.form == "megamech" and u.parts.size() < 4) or (u.form == "hero" and not king and not u.evolved)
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
			u.acted = false
			s.ev({"e": "buff", "id": u.id})
		"conscription":
			var pawn := s.add_piece(side, "Pawn", to)
			pawn.has_moved = true
			pawn.acted = true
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
			u.timer = 6 if card == "egg_wings" else 3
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
			var have: Array = u.parts.map(func(part): return part.role)
			for role in GameState.PART_ORDER:
				if not role in have:
					u.parts = u.parts + [{"role": role, "hp": GameState.PART_HP, "max": GameState.PART_HP, "trap": ""}]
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
