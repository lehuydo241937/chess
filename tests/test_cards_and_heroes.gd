extends TestCase

func test_mana_grows_and_refills_each_turn() -> void:
	var s := GameState.new_match([IRON, IRON], ["Stim Mania", "Stim Mania"], 3)
	eq(s.players[0].mana, 1, "turn 1")
	pass_turns(s, 2)
	eq(s.players[0].mana, 2, "turn 2")
	eq(s.players[0].hand.size(), 5, "drew a card")

func test_capture_gives_mana_now_and_loss_gives_mana_next_turn() -> void:
	var s := duel()
	s.players[0].mana = 0
	s.players[1].max_mana = 0
	s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(1, "Pawn", sq("d6"))
	go(s, "d4", "d6")
	eq(s.players[0].mana, 1, "aggression")
	pass_turns(s, 1)
	eq(s.players[1].mana, 3, "1 for the turn + 2 vengeance")

func test_rite_turns_a_piece_into_a_hero_and_costs_by_piece() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	yes(play(s, "rite_tanker", sq("d4")), "play")
	eq(r.form, "hero", "form")
	eq(r.role, "Tanker", "role")
	eq(r.hp, 6, "5 + 1 rook perk")
	eq(s.players[0].mana, 16, "rook costs 4")
	eq(s.players[0].ap, 2, "1 AP")

func test_card_needs_mana() -> void:
	var s := duel()
	s.players[0].mana = 1
	s.add_piece(0, "Rook", sq("d4"))
	no(play(s, "rite_tanker", sq("d4")), "too expensive")

func test_king_hero_stays_at_one_hp_and_costs_more() -> void:
	var s := duel()
	yes(play(s, "rite_fighter", sq("a1")), "crown")
	eq(s.unit_at(sq("a1")).hp, 1, "hp")
	eq(s.players[0].mana, 11, "9 mana")
	eq(s.players[0].ap, 2, "and one action like every card")

func test_attack_that_does_not_kill_leaves_the_attacker_in_place() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	var h := s.add_hero(1, "Pawn", "Tanker", sq("d6"))
	yes(go(s, "d4", "d6"), "hit")
	eq(h.hp, 4, "5 - 1")
	eq(r.pos, sq("d4"), "stays")

func test_fighter_deals_two() -> void:
	var s := duel()
	s.add_hero(0, "Rook", "Fighter", sq("d4"))
	var h := s.add_hero(1, "Pawn", "Tanker", sq("d6"))
	go(s, "d4", "d6")
	eq(h.hp, 3, "5 - 2")

func test_archer_kills_without_moving() -> void:
	var s := duel()
	var a := s.add_hero(0, "Bishop", "Archer", sq("b2"))
	s.add_piece(1, "Pawn", sq("e5"))
	yes(go(s, "b2", "e5"), "shoot")
	eq(s.unit_at(sq("e5")), null, "dead")
	eq(a.pos, sq("b2"), "did not move")

func test_bodyguard_takes_one_hit_per_turn_for_a_neighbour() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d1"))
	s.add_piece(0, "Rook", sq("a5"))
	var p := s.add_piece(1, "Pawn", sq("d5"))
	var t := s.add_hero(1, "Pawn", "Tanker", sq("e6"))
	go(s, "d1", "d5")
	yes(s.units.has(p.id), "pawn saved")
	eq(t.hp, 4, "tanker hit instead")
	go(s, "a5", "d5")
	no(s.units.has(p.id), "second attack lands")

func test_bodyguard_protects_the_king() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("h2"))
	s.add_hero(1, "Rook", "Tanker", sq("g8"))
	go(s, "h2", "h8")
	eq(s.winner, -1, "king lives")

func test_knight_hero_capture_refunds_ap_once() -> void:
	var s := duel()
	s.add_hero(0, "Knight", "Fighter", sq("d4"))
	s.add_piece(1, "Pawn", sq("e6"))
	go(s, "d4", "e6")
	eq(s.players[0].ap, 3, "refunded")

func test_supporter_gives_one_mana_per_side() -> void:
	var s := duel()
	s.players[0].max_mana = 0
	s.add_hero(0, "Pawn", "Supporter", sq("c3"))
	s.add_hero(0, "Pawn", "Supporter", sq("d3"))
	s.players[0].mana = 0
	pass_turns(s, 2)
	eq(s.players[0].mana, 2, "1 + 1")

func test_items_upgrade_a_normal_piece_with_one_slot() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	yes(play(s, "plate_armor", sq("d4")), "equip")
	eq(r.hp, 2, "tougher")
	no(play(s, "iron_sword", sq("d4")), "only one slot")

func test_sword_adds_damage() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	play(s, "iron_sword", sq("d4"))
	var h := s.add_hero(1, "Pawn", "Tanker", sq("d6"))
	go(s, "d4", "d6")
	eq(h.hp, 3, "1 + 1 damage")

func test_plate_cannot_go_on_a_king() -> void:
	var s := duel()
	no(play(s, "plate_armor", sq("a1")), "king keeps 1 hp")

func test_boots_and_scope_change_reach() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	play(s, "winged_boots", sq("d4"))
	yes(moves(s, "d4").contains("e5"), "diagonal step")
	s.add_piece(0, "Rook", sq("c3"))
	s.add_piece(1, "Pawn", sq("c5"))
	s.add_piece(1, "Rook", sq("c7"))
	play(s, "longscope", sq("c3"))
	eq(hits(s, "c3"), "c5 c7", "through one blocker")

func test_traps_need_a_hero() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	no(play(s, "spike_trap", sq("d4")), "normal piece")
	s.add_hero(0, "Rook", "Tanker", sq("e4"))
	yes(play(s, "spike_trap", sq("e4")), "hero")

func test_spike_trap_kills_the_attacker_first() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	var h := s.add_hero(1, "Pawn", "Fighter", sq("d6"))
	h.slots = ["spike_trap"]
	go(s, "d4", "d6")
	no(s.units.has(r.id), "attacker died")
	eq(h.hp, 4, "no damage")
	eq(h.slots, [], "trap used up")

func test_counter_sigil_cancels_the_attack() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	var h := s.add_hero(1, "Pawn", "Archer", sq("d6"))
	h.slots = ["counter_sigil"]
	go(s, "d4", "d6")
	eq(h.hp, 3, "no damage")

func test_royal_switch_saves_the_king() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("h2"))
	var h := s.add_hero(1, "Queen", "Fighter", sq("f8"))
	h.slots = ["royal_switch"]
	go(s, "h2", "h8")
	eq(s.winner, -1, "king lives")
	eq(h.pos, sq("h8"), "hero took the square")
	eq(s.unit_at(sq("f8")).base, "King", "king moved away")
	eq(h.hp, 3, "4 - 1")

func test_traps_cannot_kill_a_king() -> void:
	var s := duel()
	var h := s.add_hero(1, "Pawn", "Fighter", sq("b2"))
	h.slots = ["spike_trap"]
	go(s, "a1", "b2")
	eq(s.winner, -1, "king survives a trap")

func test_shield_absorbs_then_expires() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	yes(play(s, "aegis", sq("d4")), "aegis")
	eq(r.shield, 2, "shield")
	pass_turns(s, 2)
	eq(r.shield, 0, "gone on my next turn")

func test_haste_allows_a_second_move() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	go(s, "d4", "d5")
	yes(play(s, "haste", sq("d5")), "haste")
	yes(go(s, "d5", "d6"), "moves again")

func test_dimension_turns_the_home_half_then_adds_a_board() -> void:
	var s := duel()
	yes(play(s, "dimension", null, "home"), "home")
	eq(s.tiles[sq("c2")].env, IRON, "home land")
	eq(s.tiles[sq("c6")].env, "", "enemy half untouched")
	no(play(s, "dimension", null, "home"), "only Eldritch upgrades")
	yes(play(s, "dimension", null, "left"), "expand")
	eq(s.tiles.size(), 128, "8x8 more squares")
	yes(s.tiles.has(v(-8, 0)), "to the left")

func test_cannot_expand_before_the_home_half_is_changed() -> void:
	var s := duel()
	no(play(s, "dimension", null, "left"), "home first")

func test_deck_reshuffles_the_discard() -> void:
	var s := duel()
	s.players[0].deck = []
	s.players[0].discard = ["mend", "haste"]
	play(s, "insight")
	eq(s.players[0].hand.size(), 2, "drew from the discard")
