## Part B of docs/TEST_PLAN_SKILLS.md: does everything a sentence promises happen?
extends EffectCase

func tank(s: GameState, side: int, at: Vector2i) -> UnitState:
	var t := s.add_piece(side, "Rook", at)
	t.hp = 9
	t.max_hp = 9
	return t

# --- B1 Iron -------------------------------------------------------------

func test_b1_triage() -> void:
	var s := duel()
	var h := s.add_hero(0, "Pawn", "Supporter", sq("d3"))
	var t := s.add_hero(0, "Pawn", "Tanker", sq("d6"))
	t.hp = 1
	h.hp = 1
	yes(use(s, h, "triage", sq("d6")), "3 squares away")
	eq(t.hp, 3, "2 HP")
	pass_turns(s, 2)
	yes(use(s, h, "triage", h.pos), "itself")
	eq(h.hp, 3, "also itself")

func test_b1_railgun() -> void:
	var s := duel()
	var h := s.add_hero(0, "Pawn", "Archer", sq("b2"))
	var own := tank(s, 0, sq("c3"))
	var hit := [tank(s, 1, sq("d4")), tank(s, 1, sq("f6")), tank(s, 1, sq("g7"))]
	yes(use(s, h, "railgun", sq("d4")), "past an own piece")
	eq(hit.map(func(t): return t.hp), [7, 7, 9], "the first two")
	eq(own.hp, 9, "not the own one")

func test_b1_stim() -> void:
	var s := duel()
	var h := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	var t := tank(s, 1, sq("d5"))
	yes(go(s, "d4", "d5"), "strike")
	use(s, h, "stim")
	eq(h.hp, 3, "1 HP lost")
	yes(go(s, "d4", "d5"), "again")
	eq(t.hp, 9 - 2 - 4, "2, then 2 + 2")
	eq([h.next_bonus, s.players[0].ap], [0, 0], "one attack only, 3 actions")

func test_b1_fortify() -> void:
	var s := duel()
	var h := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	var a := s.add_piece(0, "Rook", sq("e5"))
	var far := s.add_piece(0, "Rook", sq("d6"))
	var foe := s.add_piece(1, "Rook", sq("c4"))
	use(s, h, "fortify")
	eq([h.shield, a.shield, far.shield, foe.shield], [2, 1, 0, 0], "itself, next to it, too far, enemy")

func test_b1_research_and_synthesize() -> void:
	for role in GameData.ROLES:
		var s := duel()
		var h := s.add_hero(0, "Bishop", role, sq("d4"))
		yes(use(s, h, "research"), role)
		no(go(s, "d4", "e5"), "instead of moving")
		no(use(s, h, "synthesize"), "and instead of the other one")
		s = duel()
		h = s.add_hero(0, "Bishop", role, sq("d4"))
		for i in 6:
			use(s, h, "synthesize")
			pass_turns(s, 2)
		for c in s.players[0].hand:
			yes(GameData.cards[c].type in ["Spell", "Item", "Rune"] and GameData.cards[c].faction in ["", IRON], c)

func test_b1_research_steps() -> void:
	var s := duel()
	var h := s.add_hero(0, "Queen", "Fighter", sq("d4"))
	var seen: Array = [[h.max_hp, SkillRules.power(s, h, "stim"), s.damage_of(h)]]
	for n in [2, 1, 3, 1, 4, 1]:
		s.add_research(0, n)
		seen.append([h.max_hp, SkillRules.power(s, h, "stim"), s.damage_of(h)])
	eq(seen, [[4, 3, 2], [4, 3, 2], [5, 3, 2], [5, 3, 2], [5, 4, 2], [5, 4, 2], [5, 4, 3]], "at 0 2 3 6 7 11 12")

# --- B2 Eldritch ---------------------------------------------------------

func test_b2_spawns() -> void:
	var s := duel(ELD)
	var h := s.add_hero(0, "Queen", "Supporter", sq("c3"))
	yes(use(s, h, "spawn_helling", sq("c4")), "spawn")
	var kids := s.units.values().filter(func(u): return u.form == "helling")
	eq(kids.size(), 2, "a Queen spawns 2")
	yes(kids.all(func(k): return s.units_dist(k, h) == 1), "both next to her")
	no(go(s, "c4", "c5"), "not on the turn it appears")
	s = duel(ELD)
	var t := s.add_hero(0, "Pawn", "Tanker", sq("c3"))
	use(s, t, "spawn_husk", sq("c4"))
	eq([s.unit_at(sq("c4")).form, s.unit_at(sq("c4")).hp, s.damage_of(s.unit_at(sq("c4")))], ["husk", 2, 1], "a Husk")

func test_b2_spore_burst() -> void:
	var s := duel(ELD)
	var h := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	var t := tank(s, 1, sq("d6"))
	var beside := tank(s, 1, sq("e7"))
	var far := tank(s, 1, sq("f6"))
	var own := tank(s, 0, sq("c6"))
	yes(use(s, h, "spore_burst", sq("d6")), "burst")
	eq([t.infection, beside.infection, far.infection, own.infection, t.hp], [1, 1, 0, 0, 9], "target, next to it, too far, own")

func test_b2_devour() -> void:
	var s := duel(ELD)
	var h := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	h.hp = 1
	var t := tank(s, 1, sq("d5"))
	use(s, h, "devour", sq("d5"))
	eq([t.hp, t.infection, h.hp], [8, 1, 2], "damage, infection, healing")
	s = duel(ELD)
	h = s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	h.hp = 1
	s.add_piece(1, "Rook", sq("d5"))
	use(s, h, "devour", sq("d5"))
	eq([s.unit_at(sq("d5")), h.hp, h.pos], [null, 2, sq("d4")], "it also heals from a kill, and stays")

func test_b2_join() -> void:
	var s := duel(ELD)
	var all: Array = []
	for c in [v(3, 3), v(2, 2), v(3, 2), v(4, 2), v(2, 3), v(4, 3), v(3, 4), v(2, 4)]:
		all.append(helling(s, 0, c))
	yes(use(s, all[0], "join"), "join")
	eq([all[0].offsets.size(), all[0].hp, s.damage_of(all[0])], [6, 6, 4], "up to 6")
	yes(s.units.values().filter(func(u): return u.form == "helling").size() == 3, "two are left over")
	s = duel(ELD)
	var a := helling(s, 0, sq("d4"))
	helling(s, 0, sq("e4"))
	helling(s, 0, sq("f4"))
	use(s, a, "join")
	eq(a.offsets.size(), 2, "only who stands next to it")

# --- B3 Dragon -----------------------------------------------------------

func test_b3_blessing() -> void:
	var s := duel(DRG)
	var h := s.add_hero(0, "Pawn", "Supporter", sq("d3"))
	var r := s.add_piece(0, "Rook", sq("d6"))
	var t := tank(s, 1, sq("d8"))
	yes(use(s, h, "blessing", sq("d6")), "3 squares away")
	eq(r.shield, 1, "shield")
	go(s, "d6", "d8")
	eq(t.hp, 7, "1 + 1")
	pass_turns(s, 2)
	go(s, "d6", "d8")
	eq(t.hp, 6, "only the next attack")

func test_b3_lines_and_sweeps() -> void:
	var s := duel(DRG)
	var h := s.add_hero(0, "Pawn", "Archer", sq("d2"))
	tank(s, 0, sq("d3"))
	var foes: Array = ["d4", "d5", "d6", "d7", "e4"].map(func(n): return tank(s, 1, sq(n)))
	use(s, h, "flame_line", sq("d4"))
	eq(foes.map(func(t): return t.hp), [7, 7, 7, 9, 9], "every enemy up to 4 squares")
	s = duel(DRG)
	h = s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	foes = ["c3", "d5", "e4", "f4"].map(func(n): return tank(s, 1, sq(n)))
	use(s, h, "claw_sweep")
	eq(foes.map(func(t): return t.hp), [8, 8, 8, 9], "every enemy next to it")

func test_b3_roar_and_dragon_fist() -> void:
	var s := duel(DRG)
	var h := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	var foes: Array = ["d5", "e5", "c3", "f4"].map(func(n): return tank(s, 1, sq(n)))
	use(s, h, "roar")
	eq([names(foes.map(func(t): return t.pos)), h.shield], ["b2 d6 f4 f6", 1], "pushed straight away")
	s = duel(DRG)
	var k := put(s, 0, "dragoneye", sq("d4"))
	var t := tank(s, 1, sq("e5"))
	use(s, k, "dragon_fist", sq("e5"))
	eq([t.hp, t.pos], [6, sq("f6")], "3 damage and pushed")

func test_b3_a_large_hero_pushes_straight_away_too() -> void:
	for at in ["d5", "e5"]:
		var s := duel(DRG)
		s.add_hero(0, "Rook", "Tanker", sq("d4"))
		var t := tank(s, 1, sq(at))
		use(s, s.unit_at(sq("d4")), "roar")
		eq(t.pos, sq(at) + v(0, 1), "in front of it: " + at)

func test_b3_fire_breath() -> void:
	var s := duel(DRG)
	var k := put(s, 0, "dragon", sq("d2"))
	var foes: Array = ["d4", "d5", "d6", "d7"].map(func(n): return tank(s, 1, sq(n)))
	yes(use(s, k, "fire_breath", sq("d4")), "breathe")
	eq(foes.map(func(t): return t.hp), [7, 7, 7, 9], "4 squares from its body")
	pass_turns(s, 2)
	yes(use(s, k, "fire_breath", sq("d4")), "every turn")

# --- B4 Aether -----------------------------------------------------------

func test_b4_salvage() -> void:
	var s := duel(AET)
	var h := s.add_hero(0, "Pawn", "Supporter", sq("d3"))
	s.scrap = {sq("d4"): 2, sq("d6"): 2, sq("d7"): 1}
	s.players[0].mana = 0
	use(s, h, "salvage")
	eq([s.players[0].mana, s.scrap], [3, {sq("d6"): 1, sq("d7"): 1}], "3 of the nearest")

func test_b4_missiles() -> void:
	var s := duel(AET)
	var h := s.add_hero(0, "Pawn", "Archer", sq("d2"))
	var foes: Array = ["d3", "d4", "d5", "d6", "d7"].map(func(n): return tank(s, 1, sq(n)))
	use(s, h, "missiles")
	eq(foes.map(func(t): return t.hp), [8, 8, 8, 9, 9], "the 3 nearest")

func test_b4_rocket_dash() -> void:
	var s := duel(AET)
	var h := s.add_hero(0, "Pawn", "Fighter", sq("d2"))
	var t := tank(s, 1, sq("d6"))
	tank(s, 0, sq("b2"))
	tank(s, 1, sq("a2"))
	yes(use(s, h, "rocket_dash", sq("d6")), "4 squares")
	eq([h.pos, t.hp], [sq("d5"), 8], "next to it, 1 damage")
	yes(go(s, "d5", "d6"), "it can still attack")
	s = duel(AET)
	h = s.add_hero(0, "Pawn", "Fighter", sq("d2"))
	tank(s, 0, sq("c2"))
	tank(s, 1, sq("b2"))
	no(use(s, h, "rocket_dash", sq("b2")), "the line is not free")

func test_b4_magnet() -> void:
	var s := duel(AET)
	var h := s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	var t := tank(s, 1, sq("g5"))
	yes(use(s, h, "magnet", sq("g5")), "diagonal")
	eq([t.pos, h.shield, t.hp], [sq("e3"), 1, 9], "next to it, shield, no damage")

func crew(s: GameState, roles: Array) -> Array:
	var out: Array = []
	for i in roles.size():
		out.append(s.add_hero(0, "Pawn", roles[i], v(2 + i, 3)))
	return out

func test_b4_assemble_and_reconnect() -> void:
	var s := duel(AET)
	var four := crew(s, ["Tanker", "Fighter", "Archer"])
	four[0].hp = 1
	var k := s.king_of(0)
	yes(use(s, k, "assemble"), "3 classes")
	eq([k.parts.size(), parts_hp(k), s.damage_of(k)], [3, 9, 2], "parts, HP, damage")
	eq(s.skill_list(k).map(func(x): return x.id), ["magnet", "rocket_dash", "missiles", "reconnect"], "abilities")
	s.add_hero(0, "Pawn", "Supporter", sq("b4"))
	yes(use(s, k, "reconnect", sq("b4")), "the missing class")
	eq([k.parts.size(), s.unit_at(sq("b4"))], [4, null], "4 parts, and the hero is inside")

func test_b4_mech_parts_work() -> void:
	var s := duel(AET)
	var k := put(s, 0, "megamech", sq("c2"))
	k.parts = k.parts + [{"role": "Supporter", "hp": 3, "max": 3, "trap": ""}]
	s.players[0].ap = 9
	s.players[0].mana = 0
	var foes: Array = ["c5", "f3"].map(func(n): return tank(s, 1, sq(n)))
	s.scrap = {sq("b1"): 1}
	yes(use(s, k, "rocket_dash", sq("c5")), "dash")
	eq([k.pos, foes[0].hp], [sq("c2"), 8], "hits without moving")
	yes(use(s, k, "magnet", sq("f3")), "magnet")
	eq([foes[1].pos, k.shield], [sq("e3"), 1], "pulled")
	yes(use(s, k, "missiles"), "missiles")
	eq(foes.map(func(t): return t.hp), [7, 8], "both")
	yes(use(s, k, "salvage"), "salvage")
	eq(s.players[0].mana, 1, "mana")

# --- B5 Spells -----------------------------------------------------------

func test_b5_common_spells() -> void:
	var s := duel()
	var h := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	h.hp = 1
	s.players[0].ap = 9
	play(s, "mend", sq("d4"))
	eq(h.hp, 4, "Mend")
	play(s, "aegis", sq("d4"))
	eq(h.shield, 2, "Aegis")
	pass_turns(s, 1)
	eq(h.shield, 2, "through the turn of the enemy")
	pass_turns(s, 1)
	eq(h.shield, 0, "until my next turn")
	s.players[0].hand = []
	s.players[0].mana = 12
	s.players[0].deck = ["mend", "haste", "aegis"]
	play(s, "insight")
	eq(s.players[0].hand.size(), 2, "Insight")
	var t := tank(s, 1, sq("d5"))
	play(s, "war_cry")
	go(s, "d4", "d5")
	eq(t.hp, 7, "War Cry: 1 + 1")
	pass_turns(s, 2)
	go(s, "d4", "d5")
	eq(t.hp, 6, "only this turn")

func test_b5_recall() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("h1"))
	r.acted = true
	yes(play(s, "recall", sq("h1")), "recall")
	eq(GameState.dist(r.pos, sq("a1")), 1, "next to the King")

func test_b5_iron_spells() -> void:
	var s := duel()
	s.players[0].ap = 9
	play(s, "blueprints")
	eq(s.players[0].research, 3, "Blueprints")
	var h := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	var t := tank(s, 1, sq("d5"))
	yes(play(s, "overdrive", sq("d4")), "Overdrive")
	eq(h.hp, h.max_hp - 1, "1 HP")
	go(s, "d4", "d5")
	go(s, "d4", "d5")
	eq(t.hp, 9 - 3 - 1, "1 + 2, then 1")
	yes(play(s, "conscription", sq("b4")), "Conscription")
	eq(s.unit_at(sq("b4")).base, "Pawn", "a Pawn")
	no(play(s, "conscription", sq("b5")), "only the own half")

func test_b5_eldritch_spells() -> void:
	var s := duel(ELD)
	s.players[0].ap = 9
	s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	play(s, "brood_surge")
	var kids := s.units.values().filter(func(u): return u.form == "helling")
	eq([kids.size(), kids.all(func(k): return GameState.dist(k.pos, sq("d4")) == 1)], [2, true], "Brood Surge")
	s.players[0].respawns = [{"base": "Pawn", "role": "Fighter", "lives": 0, "turns": 2}, {"base": "Rook", "role": "Archer", "lives": 0, "turns": 1}]
	yes(play(s, "dark_rebirth"), "Dark Rebirth")
	eq([s.units.values().filter(func(u): return u.form == "hero" and u.role != "Tanker").size(), s.players[0].respawns], [2, []], "both are back")
	var t := s.add_hero(1, "Pawn", "Tanker", sq("d6"))
	play(s, "infest", sq("d6"))
	eq(t.infection, 1, "Infest")

func test_b5_dragon_spells() -> void:
	var s := duel(DRG)
	s.players[0].ap = 9
	var k := s.king_of(0)
	play(s, "egg_wings", k.pos)
	eq([k.timer, k.armor], [6, 2], "an egg")
	s.players[0].deck = ["mend"]
	play(s, "incubate")
	eq([k.timer, s.players[0].hand.size()], [5, 1], "Incubate")
	var t := tank(s, 1, sq("b3"))
	play(s, "wyrmfire", sq("b3"))
	eq(t.hp, 7, "Wyrmfire near an egg King")

func test_b5_aether_spells() -> void:
	var s := duel(AET)
	s.players[0].ap = 9
	var h := s.add_hero(0, "Pawn", "Supporter", sq("d4"))
	play(s, "scrap_drop", sq("d4"))
	eq([s.scrap.values().reduce(func(a, b): return a + b), s.scrap.keys().all(func(c): return GameState.dist(c, sq("d4")) == 1)], [2, true], "Scrap Drop")
	use(s, h, "salvage")
	no(use(s, h, "salvage"), "not ready")
	play(s, "overclock", sq("d4"))
	s.scrap = {sq("d5"): 1}
	s.players[0].mana = 5
	yes(use(s, h, "salvage"), "Overclock")
	play(s, "rebuild", sq("d4"))
	eq([h.evolved, h.max_hp, s.damage_of(h), SkillRules.power(s, h, "salvage")], [true, 4, 2, 4], "Rebuild evolves")

func test_b5_rebuild_gives_back_a_lost_part() -> void:
	var s := duel(AET)
	var k := put(s, 0, "megamech", sq("c2"))
	s.hit(k, 9, "attack", null, k.pos)
	eq(k.parts.size(), 2, "one is lost")
	yes(play(s, "rebuild", k.pos), "played")
	eq(k.parts.map(func(p): return p.role).has("Tanker"), true, "the lost one is back")

func test_b5_rebuild_needs_a_lost_part() -> void:
	var s := duel(AET)
	var k := put(s, 0, "megamech", sq("c2"))
	no(play(s, "rebuild", k.pos), "3 of 3 parts are there, none is lost")
	s.hit(k, 9, "attack", null, k.pos)
	eq([k.parts.size(), k.lost.size()], [2, 1], "one is lost")
	var role: String = k.lost[0]
	yes(play(s, "rebuild", k.pos), "now it can be played")
	eq([k.parts.size(), k.parts.any(func(p): return p.role == role), k.lost], [3, true, []], "the same part is back")
	s.hit(k, 9, "attack", null, k.pos)
	role = k.lost[0]
	s.add_hero(0, "Pawn", role, sq("e2"))
	yes(use(s, k, "reconnect", sq("e2")), "a hero replaces it")
	eq(k.lost, [], "then nothing is lost any more")

# --- B6 Items and runes --------------------------------------------------

func test_b6_damage_items() -> void:
	for card in ["iron_sword", "rune_might"]:
		var s := duel()
		s.add_piece(0, "Rook", sq("d4"))
		var t := tank(s, 1, sq("d6"))
		yes(play(s, card, sq("d4")), card)
		go(s, "d4", "d6")
		eq(t.hp, 7, card)

func test_b6_shields_each_turn() -> void:
	for card in ["rune_ward", "dragonscale"]:
		var s := duel(DRG)
		var r := s.add_piece(0, "Rook", sq("d4"))
		yes(play(s, card, sq("d4")), card)
		var seen: Array = [r.shield]
		for i in 2:
			pass_turns(s, 2)
			seen.append(r.shield)
		eq(seen, [0, 1, 1], card + ": a new one each turn, not more")

func test_b6_banner_fang_thorns() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	var b := s.add_piece(0, "Knight", sq("e4"))
	yes(play(s, "war_banner", sq("e4")), "banner")
	eq([s.damage_of(r), s.damage_of(b)], [2, 1], "next to it, itself")
	s = duel()
	var h := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	h.hp = 1
	tank(s, 1, sq("d6"))
	play(s, "vampire_fang", sq("d4"))
	go(s, "d4", "d6")
	eq(h.hp, 2, "Vampire Fang")
	s = duel()
	h = s.add_hero(0, "Pawn", "Archer", sq("d4"))
	var t := tank(s, 1, sq("d6"))
	t.items = ["thorn_mail"]
	go(s, "d4", "d6")
	eq([h.hp, t.hp], [2, 8], "Thorn Mail, also against a shot")

func test_b6_moves() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(1, "Pawn", sq("f5"))
	yes(play(s, "jump_jets", sq("d4")), "Jump Jets")
	yes("f5" in hits(s, "d4") and "b5" in moves(s, "d4"), "strikes and moves like a Knight")
	s = duel()
	s.add_piece(0, "Bishop", sq("b2"))
	s.add_piece(0, "Pawn", sq("c3"))
	s.add_piece(1, "Pawn", sq("e5"))
	s.add_piece(1, "Pawn", sq("f6"))
	yes(play(s, "longscope", sq("b2")), "Longscope")
	eq(hits(s, "b2"), "e5", "over an own piece, not over two")

func test_b6_parasite_crown() -> void:
	var s := duel(ELD)
	s.add_piece(0, "Rook", sq("d4"))
	var t := tank(s, 1, sq("d6"))
	yes(play(s, "parasite_crown", sq("d4")), "on a plain piece")
	go(s, "d4", "d6")
	eq([t.hp, t.infection], [8, 1], "damage and infection")

func test_b6_scrap_magnet() -> void:
	var s := duel(AET)
	var h := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	s.scrap = {sq("e6"): 1, sq("d5"): 1}
	yes(play(s, "scrap_magnet", sq("d4")), "equip")
	go(s, "d4", "d5")
	eq([h.scrap, s.scrap], [2, {}], "its square and the squares next to it")

func test_b6_scrap_magnet_collects_when_its_hero_moves() -> void:
	var s := duel(AET)
	var h := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	s.scrap = {sq("d5"): 1}
	play(s, "scrap_magnet", sq("d4"))
	pass_turns(s, 2)
	eq(h.scrap, 0, "Scrap next to it, without moving")
	yes("moves" in GameData.cards.scrap_magnet.text, "and the card says so")

# --- B7 Traps ------------------------------------------------------------

func ambush(trap: String, faction := IRON) -> Array:
	var s := duel(IRON, faction)
	var by := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	var mate := s.add_piece(0, "Rook", sq("c4"))
	mate.hp = 5
	mate.max_hp = 5
	var h := s.add_hero(1, "Pawn", "Fighter", sq("d5"))
	h.slots = [trap]
	go(s, "d4", "d5")
	return [s, by, mate, h]

func test_b7_traps() -> void:
	#             attacker HP of 5, HP of a piece next to both of 5, damage taken, infection, stunned
	var want := {"spike_trap": [3, 5, 1, 0, 0], "minefield": [3, 3, 1, 0, 0], "backdraft": [4, 4, 1, 0, 0],
		"spore_sac": [5, 5, 1, 2, 0], "counter_sigil": [5, 5, 0, 0, 0], "emp": [5, 5, 0, 0, 2]}
	for trap in want:
		var x := ambush(trap)
		eq([x[1].hp, x[2].hp, x[3].max_hp - x[3].hp, x[1].infection, x[1].stunned], want[trap], trap)
		eq(x[3].slots, [], trap + " works once")

func test_b7_emp_stuns_for_exactly_one_turn() -> void:
	var x := ambush("emp")
	var s: GameState = x[0]
	pass_turns(s, 2)
	no(s.can_act(x[1]), "its next turn")
	pass_turns(s, 2)
	yes(s.can_act(x[1]), "the one after")

func test_b7_traps_do_not_answer_cards_and_abilities() -> void:
	for trap in ["spike_trap", "minefield", "backdraft", "spore_sac", "counter_sigil", "emp"]:
		var s := duel()
		var a := s.add_hero(0, "Pawn", "Archer", sq("d4"))
		var h := s.add_hero(1, "Pawn", "Tanker", sq("d5"))
		h.slots = [trap]
		use(s, a, "railgun", sq("d5"))
		eq([a.hp, h.hp, h.slots], [3, 3, [trap]], trap)

# --- B8 Rites and land ---------------------------------------------------

func test_b8_rites_make_what_they_say() -> void:
	var hp := {"Supporter": 3, "Archer": 3, "Fighter": 4, "Tanker": 5}
	for f in GameData.FACTIONS:
		for role in GameData.ROLES:
			var text := GameData.card_text("rite_" + role.to_lower(), f)
			for base in GameData.rite_cost:
				var s := duel(f)
				var u := s.king_of(0) if base == "King" else s.add_piece(0, base, sq("d3"))
				s.place(u, sq("d3"))
				yes(play(s, "rite_" + role.to_lower(), sq("d3")), "%s %s" % [base, role])
				eq([20 - s.players[0].mana, 3 - s.players[0].ap], [int(GameData.rite_cost[base]), 1], "%s %s costs" % [base, role])
				if "never moves" in text and base != "King":
					yes(moves(s, "d3") == "" and MoveFunctions.options(s, u).moves.is_empty(), "%s %s never moves" % [f, base])
				if "2 damage" in text:
					eq(s.damage_of(u), 2, "%s %s damage" % [f, base])
				if "5 HP" in text and base != "King":
					eq(u.hp, 6 if base == "Rook" else 5, "%s %s HP" % [f, base])

func test_b8_land() -> void:
	for f in GameData.FACTIONS:
		var s := duel(f)
		s.players[0].max_mana = 9
		var hurt := s.add_hero(0, "Pawn", "Tanker", sq("d2"))
		hurt.hp = 1
		var foe := s.add_hero(1, "Pawn", "Tanker", sq("f2"))
		play(s, "dimension", null, "home")
		pass_turns(s, 2)
		var hellings := s.units.values().filter(func(u): return u.form == "helling").size()
		var scraps: int = s.scrap.values().reduce(func(a, b): return a + b, 0)
		eq([s.players[0].research, foe.infection, hellings, hurt.hp, scraps], {IRON: [1, 0, 0, 1, 0], ELD: [0, 1, 1, 1, 0], DRG: [0, 0, 0, 2, 0], AET: [0, 0, 0, 1, 1]}[f], f)
		if f != ELD:
			yes(play(s, "dimension", null, "left"), "a new board")
			pass_turns(s, 2)
			eq([s.players[0].research, s.scrap.values().reduce(func(a, b): return a + b, 0)], [3 if f == IRON else 0, 3 if f == AET else 0], f + " with two")

# --- B9 Always on --------------------------------------------------------

func test_b9_supporter_mana() -> void:
	for n in 3:
		var s := duel()
		for i in n:
			s.add_hero(0, "Pawn", "Supporter", v(2 + i, 3))
		s.players[0].max_mana = 3
		pass_turns(s, 2)
		eq(s.players[0].mana, 4 + mini(n, 1), "%d Supporters" % n)

func test_b9_knight_charge() -> void:
	var s := duel()
	s.add_hero(0, "Knight", "Archer", sq("d4"))
	s.add_piece(1, "Pawn", sq("e6"))
	s.add_piece(1, "Pawn", sq("c6"))
	go(s, "d4", "e6")
	eq(s.players[0].ap, 3, "a kill by a shot too")
	play(s, "haste", sq("d4"))
	go(s, "d4", "c6")
	eq(s.players[0].ap, 2, "once per turn, and the move from Haste is free")

func test_b9_charge_counts_a_killed_bodyguard() -> void:
	var s := duel()
	s.add_hero(0, "Knight", "Fighter", sq("d4"))
	s.add_piece(1, "Rook", sq("e6"))
	var g := s.add_hero(1, "Pawn", "Tanker", sq("e7"))
	g.hp = 1
	go(s, "d4", "e6")
	no(s.units.has(g.id), "the guard is dead")
	eq(s.players[0].ap, 3, "a kill with its attack")

func test_b9_killing_a_bodyguard_does_not_take_the_square() -> void:
	# In passing, the square it strikes is empty, and the Pawn it passes is still there.
	var s := duel()
	var p := s.add_piece(0, "Pawn", sq("e5"))
	var foe := s.add_piece(1, "Pawn", sq("d7"))
	var g := s.add_hero(1, "Pawn", "Tanker", sq("c5"))
	g.hp = 1
	s.turn = 1
	s.players[1].ap = 3
	go(s, "d7", "d5")
	s.apply({"t": "end"})
	yes(go(s, "e5", "d6"), "in passing")
	eq([s.units.has(g.id), s.units.has(foe.id), p.pos], [false, true, sq("e5")], "guard, Pawn, attacker")

func test_b9_hero_kings() -> void:
	for role in GameData.ROLES:
		var s := duel()
		var k := s.king_of(0)
		s.make_hero(k, role)
		var h := s.add_hero(0, "Pawn", "Archer", sq("d4"))
		h.hp = 1
		s.players[0].deck = ["mend", "mend", "mend"]
		eq(s.damage_of(h), 2 if role == "Fighter" else 1, role + " damage")
		pass_turns(s, 2)
		eq([h.hp, h.shield, s.players[0].hand.size()], [2 if role == "Supporter" else 1, 1 if role == "Tanker" else 0, 2 if role == "Archer" else 1], role)

func test_b9_virus_host() -> void:
	var s := duel(IRON, ELD)
	s.players[0].ap = 9
	var first := tank(s, 0, sq("d1"))
	var second := tank(s, 0, sq("a5"))
	var h := s.add_hero(1, "Pawn", "Archer", sq("d5"))
	go(s, "d1", "d5")
	go(s, "a5", "d5")
	eq([s.units.has(h.id), first.infection, second.infection], [false, 1, 2], "who hurt it, who killed it")
	var back: Array = []
	for i in 3:
		pass_turns(s, 1)
		back.append(s.units.values().filter(func(u): return u.side == 1 and u.form == "hero").size())
		pass_turns(s, 1)
	eq(back, [0, 1, 1], "2 turns later")

func test_b9_evolve() -> void:
	var s := duel(AET)
	var h := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	s.scrap = {sq("d5"): 3, sq("d6"): 1}
	go(s, "d4", "d5")
	eq([h.max_hp, s.damage_of(h), SkillRules.power(s, h, "missiles")], [4, 2, 4], "+1 each")
	h.hp = 1
	pass_turns(s, 2)
	go(s, "d5", "d6")
	eq(h.hp, 2, "later Scrap heals")

func test_b9_a_dead_piece_leaves_scrap() -> void:
	for state in STATES:
		if state in BARE + ["king", "dragon", "dragoneye", "egg", "megamech"]:
			continue
		var s := duel(AET, IRON)
		var u := put(s, 1, state, sq("d5"))
		u.shield = 0
		s.hit(u, 9, "skill", s.king_of(0), u.pos)
		var heroic: bool = state in ["hero", "hurt", "shielded", "infected", "stunned", "big", "building", "host"]
		var want := 0 if state in ["helling", "flock", "husk", "thrall"] else 2 if heroic else 1
		eq(s.scrap.values().reduce(func(a, b): return a + b, 0), want, "Glossary: a dead piece leaves 1, a dead hero 2: " + state)
	yes("Hellings, Husks and Thralls" in Glossary.find("Scrap").text, "and who leaves none")

func test_b9_mana_for_a_kill() -> void:
	# Help: 1 at once for a chess piece or hero, 2 more next turn for losing one. Glossary: nothing for Hellings,
	# Husks and Thralls, and none for losing a Virus host that returns.
	for state in STATES:
		if state in ["king", "hero king", "egg", "bare egg", "dragon", "dragoneye", "megamech", "flock"]:
			continue
		var s := duel(IRON, ELD)
		s.players[0].mana = 0
		var u := put(s, 1, state, sq("d5"))
		u.hp = 1
		u.shield = 0
		var r := s.add_piece(0, "Rook", sq("d1"))
		go(s, "d1", sq_name(s.cells_of(u)))
		no(s.units.has(u.id), state + " is dead")
		var none: bool = state in ["helling", "husk", "thrall"]
		eq([s.players[0].mana, s.players[1].momentum], [0 if none else 1, 0 if none or state == "host" else 2], state)
		eq(r.infection, 2 if state == "host" else 0, state + " infects its killer")

func sq_name(cells: Array) -> String:
	cells.sort_custom(func(a, b): return a.y < b.y)
	return names([cells.filter(func(c): return c.x == 3)[0]])

func test_b9_a_changed_piece_counts_as_lost() -> void:
	var s := duel(ELD)
	var t := s.add_piece(1, "Rook", sq("d5"))
	s.infect(t, 3, 0)
	eq([t.side, t.hp, t.form, s.players[1].momentum], [0, 1, "thrall", 2], "Thrall, and 2 mana for its old side")
	no(s.can_act(t), "it has to wait a turn")

func test_b9_items_and_hosts() -> void:
	# A host that comes back is a new one: nothing it carried comes with it.
	var s := duel(IRON, ELD)
	var h := s.add_hero(1, "Rook", "Fighter", sq("d5"))
	h.items = ["iron_sword"]
	h.shield = 0
	s.hit(h, 9, "skill", s.king_of(0), h.pos)
	pass_turns(s, 3)
	var back: UnitState = s.units.values().filter(func(u): return u.side == 1 and u.form == "hero")[0]
	eq([back.items, back.hp, back.offsets.size(), back.lives], [[], back.max_hp, 4, 0], "items, HP, squares, lives")
