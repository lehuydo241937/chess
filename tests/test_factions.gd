extends TestCase

# --- Iron Sovereignty ---
func test_scholar_research_raises_the_tier_and_hero_hp() -> void:
	var s := duel()
	var b := s.add_hero(0, "Bishop", "Supporter", sq("c3"))
	yes(use(s, b, "research"), "research")
	eq(s.players[0].tier, 1, "3 points make tier 1")
	eq(b.hp, 4, "+1 hp")
	no(go(s, "c3", "d4"), "research used its move")

func test_only_iron_bishops_research() -> void:
	var s := duel(DRG)
	var b := s.add_hero(0, "Bishop", "Supporter", sq("c3"))
	no(use(s, b, "research"), "dragon bishop")

func test_warfare_scholar_makes_two_cards() -> void:
	var s := duel()
	var b := s.add_hero(0, "Bishop", "Fighter", sq("c3"))
	yes(use(s, b, "synthesize"), "synthesize")
	eq(s.players[0].hand.size(), 2, "cards")

func test_railgun_pierces_two_but_not_kings() -> void:
	var s := duel()
	var a := s.add_hero(0, "Rook", "Archer", sq("h3"))
	var one := s.add_hero(1, "Pawn", "Tanker", sq("h5"))
	s.add_piece(1, "Pawn", sq("h6"))
	yes(use(s, a, "railgun", sq("h5")), "fire")
	eq(one.hp, 3, "first")
	eq(s.unit_at(sq("h6")), null, "second")
	eq(s.players[0].ap, 1, "2 AP")
	var s2 := duel()
	var a2 := s2.add_hero(0, "Rook", "Archer", sq("h5"))
	no(use(s2, a2, "railgun", sq("h8")), "a king is not a target")

func test_a_line_of_fire_hits_a_big_piece_once() -> void:
	var s := duel(IRON, DRG)
	var gun := s.add_hero(0, "Pawn", "Archer", sq("d2"))
	var tower := s.add_hero(1, "Rook", "Tanker", sq("d4"))
	var behind := s.add_hero(1, "Pawn", "Tanker", sq("d7"))
	eq(tower.offsets.size(), 4, "covers d4 and d5")
	yes(use(s, gun, "railgun", sq("d4")), "fire")
	eq(tower.hp, tower.max_hp - 2, "one hit for 2")
	eq(behind.hp, behind.max_hp - 2, "the second enemy is the one behind it")

func test_stim_lets_a_fighter_hit_harder_and_again() -> void:
	var s := duel()
	var f := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	var h := s.add_hero(1, "Rook", "Tanker", sq("d7"))
	go(s, "d4", "d7")
	yes(use(s, f, "stim"), "stim")
	eq(f.hp, 4, "5 - 1")
	go(s, "d4", "d7")
	eq(h.hp, 0, "6 - 2 - 4")

func test_stim_before_the_first_move_gives_two_moves() -> void:
	var s := duel()
	var f := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.players[0].ap = 4
	yes(use(s, f, "stim"), "the Breacher Tank takes it first")
	yes(go(s, "d4", "d6"), "its own move")
	yes(go(s, "d6", "f6"), "and one more")
	no(go(s, "f6", "f4"), "but not a third")
	s.players[0].ap = 3
	f.cooldowns = {}
	f.acted = false
	use(s, f, "stim")
	pass_turns(s, 2)
	yes(go(s, "f6", "f4"), "the next turn")
	no(go(s, "f4", "f6"), "the second move was only for that turn")

func test_overdrive_before_the_first_move_gives_two_moves() -> void:
	var s := duel()
	s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	s.players[0].ap = 4
	yes(play(s, "overdrive", sq("d4")), "played")
	yes(go(s, "d4", "d5"), "its own move")
	yes(go(s, "d5", "d6"), "and one more")
	no(go(s, "d6", "d7"), "but not a third")

func test_whoever_changes_sides_brings_no_second_move() -> void:
	var s := duel(IRON, ELD)
	var f := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	use(s, f, "stim")
	s.infect(f, 5, 1)
	eq([f.side, f.extra], [1, 0], "gone with the infection")

func test_ability_cooldown() -> void:
	var s := duel()
	var t := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	yes(use(s, t, "fortify"), "first")
	eq(t.shield, 2, "shield")
	no(use(s, t, "fortify"), "same turn")
	pass_turns(s, 2)
	no(use(s, t, "fortify"), "one turn later")
	pass_turns(s, 2)
	yes(use(s, t, "fortify"), "two turns later")

# --- Eldritch Pact ---
func test_structures_do_not_move_but_spawn() -> void:
	var s := duel(ELD)
	var hive := s.add_hero(0, "Pawn", "Supporter", sq("d3"))
	eq(moves(s, "d3"), "", "rooted")
	yes(use(s, hive, "spawn_helling", sq("d4")), "spawn")
	eq(s.unit_at(sq("d4")).form, "helling", "helling")

func test_hellings_join_and_move_together() -> void:
	var s := duel(ELD)
	var a := helling(s, 0, sq("c3"))
	helling(s, 0, sq("d3"))
	yes(use(s, a, "join"), "join")
	eq(a.offsets.size(), 2, "two cells")
	eq(a.hp, 2, "hp per member")
	yes(s.apply({"t": "move", "id": a.id, "to": sq("c4")}), "march")
	eq(names(s.cells_of(a)), "c4 d4", "both moved")
	eq(s.unit_at(sq("d3")), null, "old square free")

func test_flock_loses_a_member_per_damage() -> void:
	var s := duel(IRON, ELD)
	s.add_piece(0, "Rook", sq("c1"))
	var f := helling(s, 1, sq("c5"))
	f.offsets = [v(0, 0), v(1, 0), v(0, 1)]
	f.hp = 3
	s.rebuild_grid()
	go(s, "c1", "c5")
	eq(s.cells_of(f).size(), 2, "one member down")

func test_flock_crushes_what_it_walks_into() -> void:
	var s := duel(ELD)
	var f := helling(s, 0, sq("c3"))
	f.offsets = [v(0, 0), v(1, 0)]
	f.hp = 2
	s.rebuild_grid()
	s.add_piece(1, "Pawn", sq("d4"))
	yes(s.apply({"t": "move", "id": f.id, "to": sq("c4")}), "charge")
	eq(names(s.cells_of(f)), "c4 d4", "took both squares")

func test_virus_host_infects_the_killer_and_respawns() -> void:
	var s := duel(IRON, ELD)
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	var h := s.add_hero(1, "Pawn", "Fighter", sq("d6"))
	go(s, "d4", "d6")
	no(s.units.has(h.id), "host died")
	eq(r.infection, 2, "killer infected")
	pass_turns(s, 4)
	var back := 0
	for u in s.units.values():
		if u.side == 1 and u.form == "hero":
			back += 1
	eq(back, 1, "respawned")

func test_a_virus_host_infects_by_dying_not_by_attacking() -> void:
	var s := duel(ELD, IRON)
	var h := s.add_hero(0, "Rook", "Archer", sq("d4"))
	var t := s.add_hero(1, "Pawn", "Tanker", sq("d6"))
	go(s, "d4", "d6")
	eq(t.hp, 4, "hit")
	eq(t.infection, 0, "a plain attack does not infect")
	pass_turns(s, 2)
	h.items = ["parasite_crown"]
	go(s, "d4", "d6")
	eq(t.infection, 1, "with the Parasite Crown it does")

func test_one_kill_never_flips_the_killer_at_once() -> void:
	var s := duel(IRON, ELD)
	var pawn := s.add_piece(0, "Pawn", sq("d4"))
	s.add_hero(1, "Pawn", "Fighter", sq("e5")).hp = 1
	go(s, "d4", "e5")
	eq(pawn.side, 0, "still White's")
	eq(pawn.infection, 2, "but nearly gone")

func test_enough_infection_flips_a_piece_into_a_thrall() -> void:
	var s := duel(ELD)
	var r := s.add_piece(1, "Rook", sq("d6"))
	s.add_hero(0, "Pawn", "Archer", sq("e4"))
	s.players[0].ap = 4
	play(s, "infest", sq("d6"))
	play(s, "infest", sq("d6"))
	eq(r.side, 1, "not yet")
	play(s, "infest", sq("d6"))
	eq(r.side, 0, "flipped")
	eq(r.form, "thrall", "weakened")
	pass_turns(s, 2)
	eq(moves(s, "d6"), "b6 c6 d4 d5 d7 d8 e6 f6", "range 2 only")

func test_infest_only_reaches_enemies_near_a_hero_or_a_helling() -> void:
	var s := duel(ELD)
	s.add_piece(1, "Queen", sq("d6"))
	s.add_piece(0, "Rook", sq("d5"))
	eq(targets(s, "infest"), "", "a plain piece carries no infection")
	var h := helling(s, 0, sq("g6"))
	eq(targets(s, "infest"), "", "3 squares are too far")
	s.place(h, sq("f6"))
	eq(targets(s, "infest"), "d6", "2 squares are near enough")
	s.remove(h)
	s.add_hero(0, "Pawn", "Archer", sq("b4"))
	eq(targets(s, "infest"), "d6", "a hero does as well")

func test_wyrmfire_only_reaches_enemies_near_a_hero_or_the_king() -> void:
	var s := duel(DRG)
	s.add_piece(1, "Queen", sq("d6"))
	s.add_piece(1, "Rook", sq("c3"))
	s.add_piece(0, "Rook", sq("d5"))
	eq(targets(s, "wyrmfire"), "c3", "the King burns what comes near him, a plain piece nobody")
	no(play(s, "wyrmfire", sq("d6")), "the Queen is out of reach")
	s.add_hero(0, "Pawn", "Tanker", sq("f4"))
	eq(targets(s, "wyrmfire"), "c3 d6", "until a hero stands 2 squares from her")
	yes(play(s, "wyrmfire", sq("d6")), "burnt")
	eq(s.unit_at(sq("d6")), null, "and gone")

func test_a_spell_reaches_every_square_of_a_big_piece() -> void:
	var s := duel(DRG)
	var tank := s.add_hero(1, "Rook", "Fighter", sq("e7"))
	s.add_hero(0, "Pawn", "Tanker", sq("a7"))
	var nearest: int = s.cells_of(tank).map(func(c): return GameState.dist(c, sq("a7"))).min()
	eq(nearest, 3, "its nearest square")
	eq(targets(s, "wyrmfire"), "", "too far")
	s.place(s.unit_at(sq("a7")), sq("b7"))
	eq(targets(s, "wyrmfire"), names([tank.pos]), "near enough")

func test_a_spell_out_of_reach_says_why() -> void:
	var s := duel(DRG)
	s.players[0].hand = ["wyrmfire"]
	var q := s.add_piece(1, "Queen", sq("d6"))
	eq(CardRules.why_not(s, "wyrmfire"), "No enemy within 2 squares of your heroes or your King", "the card")
	eq(CardRules.why_not_on(s, "wyrmfire", q), "Too far: only within 2 squares of your heroes or your King", "the piece")
	s = duel(ELD)
	q = s.add_piece(1, "Queen", sq("d6"))
	eq(CardRules.why_not_on(s, "infest", q), "Too far: only within 2 squares of your heroes or Hellings", "Infest")

func test_no_spell_hurts_an_enemy_from_anywhere() -> void:
	for card in GameData.cards:
		if GameData.cards[card].target.begins_with("enemy"):
			yes(GameData.cards[card].has("reach"), card + " has a range")
			yes("within %d squares" % int(GameData.cards[card].reach) in GameData.cards[card].text, card + " says so")

func test_a_virus_host_comes_back_once() -> void:
	var s := duel(IRON, ELD)
	eq(s.add_hero(1, "Pawn", "Fighter", sq("d6")).lives, 1, "one more life")

func test_kings_cannot_be_infected() -> void:
	var s := duel(ELD)
	s.add_hero(0, "Pawn", "Archer", sq("g7"))
	no(play(s, "infest", sq("h8")), "not a target")

func dragon(s: GameState, side: int) -> UnitState:
	var k := s.king_of(side)
	k.form = "egg"
	k.egg_kind = "wings"
	s.hatch(k)
	return k

func test_infection_eats_dragon_scales() -> void:
	var s := duel(ELD, DRG)
	var k := dragon(s, 1)
	var scales := k.armor
	s.add_hero(0, "Pawn", "Archer", sq("f6"))
	yes(play(s, "infest", k.pos), "a target while it has scales")
	eq(k.armor, scales - 1, "one scale less")
	eq(k.infection, 0, "but never on its way to change sides")

func test_infection_never_harms_the_king_under_the_scales() -> void:
	var s := duel(ELD, DRG)
	var k := dragon(s, 1)
	s.add_hero(0, "Pawn", "Archer", sq("f6"))
	k.armor = 1
	s.infect(k, 3, 0)
	eq([k.armor, k.hp, k.side, k.form], [0, 1, 1, "dragon"], "only the scale is gone")
	s.infect(k, 3, 0)
	eq([k.hp, k.side, s.winner], [1, 1, -1], "nothing more happens")
	no(play(s, "infest", k.pos), "no target without scales")

func test_an_egg_shell_rots_too_but_not_on_its_own_side() -> void:
	var s := duel(ELD, DRG)
	var k := s.king_of(1)
	k.form = "egg"
	k.armor = 2
	s.infect(k, 1, 1)
	eq(k.armor, 2, "not by its own side")
	s.infect(k, 1, 0)
	eq(k.armor, 1, "by the enemy")

func test_creep_infects_enemies_and_level_two_grows_hellings() -> void:
	var s := duel(ELD)
	play(s, "dimension", null, "home")
	yes(play(s, "dimension", null, "home"), "Eldritch upgrades")
	var r := s.add_hero(1, "Rook", "Tanker", sq("d2"))
	pass_turns(s, 2)
	eq(r.infection, 1, "infected")
	var hell := 0
	for u in s.units.values():
		if u.form == "helling":
			hell += 1
	eq(hell, 1, "one grew")

# --- Dragon Soul ---
func test_egg_of_wings_hatches_a_dragon_with_scales() -> void:
	var s := duel(DRG)
	var k := s.unit_at(sq("a1"))
	yes(play(s, "egg_wings", sq("a1")), "egg")
	eq(moves(s, "a1"), "", "cannot move")
	pass_turns(s, 10)
	eq(k.form, "egg", "5 turns is not enough")
	pass_turns(s, 2)
	eq(k.form, "dragon", "hatched")
	eq(k.hp, 1, "king hp stays 1")
	eq(k.armor, 4, "scales")
	eq(s.damage_of(k), 2, "bite")

func test_scales_soak_attacks_before_the_king_dies() -> void:
	var s := duel(IRON, DRG)
	var k := s.unit_at(sq("h8"))
	k.form = "dragon"
	k.armor = 1
	s.add_piece(0, "Rook", sq("h2"))
	s.add_piece(0, "Rook", sq("a8"))
	go(s, "h2", "h8")
	eq(s.winner, -1, "scale broke")
	eq(k.armor, 0, "no scales left")
	go(s, "a8", "h8")
	eq(s.winner, 0, "now it dies")

func test_dragon_eye_buffs_present_and_future_heroes() -> void:
	var s := duel(DRG)
	var h := s.add_hero(0, "Pawn", "Fighter", sq("c3"))
	play(s, "egg_eye", sq("a1"))
	pass_turns(s, 6)
	eq(s.unit_at(sq("a1")).form, "egg", "not yet")
	pass_turns(s, 2)
	eq(s.unit_at(sq("a1")).form, "dragoneye", "hatched after 4 turns")
	eq(h.max_hp, 5, "4 + 1")
	eq(s.damage_of(h), 3, "2 + 1")
	eq(s.add_hero(0, "Pawn", "Tanker", sq("e3")).hp, 6, "new hero too")

func test_blessing_speeds_up_the_egg() -> void:
	var s := duel(DRG)
	play(s, "egg_wings", sq("a1"))
	var h := s.add_hero(0, "Pawn", "Supporter", sq("b2"))
	yes(use(s, h, "blessing", sq("a1")), "bless")
	eq(s.unit_at(sq("a1")).timer, 5, "6 - 1")

func test_roar_pushes_but_not_kings() -> void:
	var s := duel(DRG)
	var t := s.add_hero(0, "Pawn", "Tanker", sq("g7"))
	var p := s.add_piece(1, "Pawn", sq("f6"))
	yes(use(s, t, "roar"), "roar")
	eq(p.pos, sq("e5"), "pushed away")
	eq(s.unit_at(sq("h8")).base, "King", "king stays")

# --- Aether-Mech ---
func test_captures_leave_scrap_that_evolves_a_hero() -> void:
	var s := duel(AET)
	var r := s.add_hero(0, "Rook", "Fighter", sq("d1"))
	r.scrap = 2
	s.add_piece(1, "Pawn", sq("d5"))
	go(s, "d1", "d5")
	eq(r.scrap, 3, "picked up")
	yes(r.evolved, "evolved")
	eq(r.max_hp, 6, "5 + 1")
	eq(s.damage_of(r), 3, "2 + 1")

func test_no_scrap_without_an_aether_player() -> void:
	var s := duel()
	s.add_hero(0, "Rook", "Archer", sq("d1"))
	s.add_piece(1, "Pawn", sq("d5"))
	go(s, "d1", "d5")
	eq(s.scrap.size(), 0, "none")

func test_salvage_turns_scrap_into_mana() -> void:
	var s := duel(AET)
	var h := s.add_hero(0, "Pawn", "Supporter", sq("d3"))
	s.scrap = {sq("d4"): 1, sq("e5"): 1, sq("h7"): 1}
	s.players[0].mana = 0
	yes(use(s, h, "salvage"), "salvage")
	eq(s.players[0].mana, 2, "two in range")
	eq(s.scrap.size(), 1, "far one stays")

func mech() -> GameState:
	var s := duel(AET)
	s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	s.add_hero(0, "Pawn", "Fighter", sq("e2"))
	s.add_hero(0, "Pawn", "Archer", sq("f2"))
	return s

func test_assembly_needs_three_roles() -> void:
	var s := duel(AET)
	s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	s.add_hero(0, "Rook", "Tanker", sq("e2"))
	s.add_hero(0, "Pawn", "Archer", sq("f2"))
	no(use(s, s.unit_at(sq("a1")), "assemble"), "only two roles")

func test_megamech_is_two_by_two_with_part_abilities() -> void:
	var s := mech()
	var k := s.unit_at(sq("a1"))
	yes(use(s, k, "assemble"), "assemble")
	eq(k.form, "megamech", "form")
	eq(s.cells_of(k).size(), 4, "2x2")
	eq(k.parts.size(), 3, "parts")
	eq(s.unit_at(sq("d2")), null, "hero mounted")
	var ids: Array = []
	for sk in s.skill_list(k):
		ids.append(sk.id)
	yes(ids.has("magnet") and ids.has("rocket_dash") and ids.has("missiles"), "has the parts' abilities")
	no(ids.has("salvage"), "no supporter part")

func test_megamech_falls_apart_into_a_king_when_all_parts_are_gone() -> void:
	var s := mech()
	var k := s.unit_at(sq("a1"))
	use(s, k, "assemble")
	for i in 3:
		s.hit(k, 3, "attack", null, k.pos)
	eq(s.winner, -1, "king is not dead yet")
	eq(k.form, "normal", "popped out")
	eq(s.cells_of(k).size(), 1, "one square again")
	s.hit(k, 1, "attack", null, k.pos)
	eq(s.winner, 1, "now it is")

func test_a_fallen_hero_leaves_two_scrap() -> void:
	var s := duel(AET)
	s.add_piece(0, "Rook", sq("d1"))
	s.add_hero(1, "Pawn", "Archer", sq("d6")).hp = 1
	s.add_piece(1, "Pawn", sq("a7"))
	s.add_piece(0, "Rook", sq("a5"))
	go(s, "d1", "d6")
	go(s, "a5", "a7")
	eq(s.scrap, {sq("d6"): 2, sq("a7"): 1}, "hero 2, piece 1")

func test_assembly_mounts_the_cheapest_hero_of_a_role() -> void:
	var s := mech()
	var rook := s.add_hero(0, "Rook", "Fighter", sq("g4"))
	use(s, s.unit_at(sq("a1")), "assemble")
	yes(s.units.has(rook.id), "the rook stays on the board")

func test_reconnect_restores_a_lost_part() -> void:
	var s := mech()
	var k := s.unit_at(sq("a1"))
	use(s, k, "assemble")
	pass_turns(s, 2)
	s.add_hero(0, "Pawn", "Supporter", sq("c3"))
	yes(use(s, k, "reconnect", sq("c3")), "mount the spare")
	eq(k.parts.size(), 4, "four parts")

func test_a_hero_resists_infection_longer_than_a_plain_piece() -> void:
	var s := duel(ELD)
	var h := s.add_hero(1, "Rook", "Tanker", sq("d6"))
	s.infect(h, 4, 0)
	eq(h.side, 1, "still loyal at 4")
	s.infect(h, 1, 0)
	eq(h.side, 0, "changes sides at 5")

func test_eldritch_land_infects_on_even_turns() -> void:
	var s := duel(ELD, IRON)
	for c in s.section_cells(0, "home"):
		s.tiles[c] = {"env": ELD, "owner": 0, "level": 1}
	s.players[0].sections = {"home": 1}
	var t := s.add_hero(1, "Pawn", "Tanker", sq("d2"))
	var seen: Array = []
	for i in 4:
		eq(s.land_wakes_on(0), 2 if s.turn_number < 2 else 4 if s.turn_number < 4 else 6, "what is announced on turn %d" % s.turn_number)
		pass_turns(s, 2)
		seen.append([s.turn_number, t.infection])
	eq(seen, [[2, 1], [3, 1], [4, 2], [5, 2]], "turn and infection")

func test_eldritch_land_spawns_a_helling_every_2nd_turn_and_later_each_turn() -> void:
	for level in [1, 2]:
		var s := duel(ELD, IRON)
		for c in s.section_cells(0, "home"):
			s.tiles[c] = {"env": ELD, "owner": 0, "level": level}
		s.players[0].sections = {"home": level}
		var seen: Array = []
		for i in 4:
			pass_turns(s, 2)
			seen.append([s.turn_number, s.units.values().filter(func(u): return u.form == "helling" and u.side == 0).size()])
		eq(seen, [[2, 1], [3, 1], [4, 2], [5, 2]] if level == 1 else [[2, 1], [3, 2], [4, 3], [5, 4]], "turn and Hellings on land shaped %d times" % level)

func test_a_rocket_dash_hits_for_1_and_for_2_once_evolved() -> void:
	for evolved in [false, true]:
		var s := duel(AET)
		var h := s.add_hero(0, "Knight", "Fighter", sq("b4"))
		if evolved:
			s.evolve(h)
		var t := s.add_hero(1, "Queen", "Tanker", sq("f4"))
		var hp := t.hp
		yes(use(s, h, "rocket_dash", sq("f4")), "dash")
		eq(hp - t.hp, 2 if evolved else 1, "damage, evolved: %s" % evolved)
