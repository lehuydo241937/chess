extends TestCase

func body(s: GameState, u: UnitState) -> String:
	return names(s.cells_of(u))

func grid_is_right(s: GameState) -> bool:
	var want := {}
	for u in s.units.values():
		for c in s.cells_of(u):
			if want.has(c) or not s.tiles.has(c):
				return false
			want[c] = u.id
	return want == s.grid

func test_the_config_says_how_big_a_hero_is() -> void:
	eq(names(GameData.shape(IRON, "Rook", "Tanker", 0).map(func(o): return o + sq("d4"))), "d3 d4 e3 e4", "rook heroes are 2x2")
	eq(names(GameData.shape(IRON, "Knight", "Fighter", 0).map(func(o): return o + sq("d4"))), "d3 d4", "knight heroes are 1x2")
	eq(names(GameData.shape(IRON, "Knight", "Fighter", 1).map(func(o): return o + sq("d4"))), "d4 d5", "Black faces the other way")
	eq(GameData.shape(IRON, "Queen", "Fighter", 0), [Vector2i.ZERO], "others stay 1x1")

func test_every_hero_has_its_own_size() -> void:
	var want := {
		"2x2": ["Breacher Tank", "Bunker Crawler", "Hive Tower", "Siege Abomination", "Chitin Den", "Brood Mother", "Womb of Stone",
			"Temple Keeper", "Mountain Guardian", "Recycler Unit", "Piston Golem"],
		"2x1": ["Bone Bastion", "Drake Breaker", "Phoenix Empress", "Bulkhead Golem"],
		"1x2": ["Scout Engineer", "Outrider Gunner", "Hussar Walker", "Iron Cavalier", "Supply Hauler", "Siege Cannon",
			"Brood Burrow", "Spine Stalker", "Rabid Hunter", "Queen of Maggots", "Wind Rider", "Comet Lancer", "Drake Rider", "Jade Charger",
			"Rail Strider", "Rocket Strider", "Magnet Strider"],
	}
	var big := 0
	for faction in GameData.FACTIONS:
		for base in GameData.pieces[faction]:
			for role in GameData.pieces[faction][base]:
				var hero: String = GameData.pieces[faction][base][role].name
				var size := GameData.size_text(GameData.shape(faction, base, role, 0))
				big += int(size != "")
				yes(size == "" or hero in want.get(size, []), "%s is %s" % [hero, size if size != "" else "1x1"])
				eq(GameData.size_text(GameData.shape(faction, base, role, 1)), size, hero + " for Black")
				if base == "King":
					eq(size, "", hero + " must stay small, he is easier to take otherwise")
	eq(big, 32, "how many heroes are big")

func test_a_wide_hero_stands_side_by_side() -> void:
	var s := duel(ELD)
	var r := s.add_hero(0, "Rook", "Tanker", sq("d4"))
	eq(body(s, r), "d4 e4", "two squares wide")
	s = duel(DRG)
	var q := s.add_piece(0, "Queen", sq("h4"))
	yes(play(s, "rite_archer", sq("h4")), "at the edge there is room on the other side")
	eq(body(s, q), "g4 h4", "Phoenix Empress")

func test_a_rite_makes_the_piece_grow() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	yes(play(s, "rite_tanker", sq("d4")), "played")
	eq(body(s, r), "d3 d4 e3 e4", "covers four squares")
	yes(grid_is_right(s), "grid")

func test_growing_shifts_the_body_when_that_side_is_taken() -> void:
	var s := duel()
	var n := s.add_piece(0, "Knight", sq("d4"))
	s.add_piece(1, "Pawn", sq("d3"))
	play(s, "rite_fighter", sq("d4"))
	eq(body(s, n), "d4 d5", "grows forward instead")

func test_friends_step_aside_for_a_growing_hero() -> void:
	var s := duel()
	var n := s.add_piece(0, "Knight", sq("d1"))
	var p := s.add_piece(0, "Pawn", sq("d2"))
	yes(play(s, "rite_fighter", sq("d1")), "played")
	eq(body(s, n), "d1 d2", "two squares")
	eq(names([p.pos]), "d3", "the pawn steps forward")
	yes(grid_is_right(s), "grid")

func test_enemies_do_not_step_aside() -> void:
	var s := duel()
	s.add_piece(0, "Knight", sq("d4"))
	s.add_piece(1, "Pawn", sq("d3"))
	s.add_piece(1, "Pawn", sq("d5"))
	no(play(s, "rite_fighter", sq("d4")), "no room")
	s = duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	for c in ["c5", "e5", "c3", "e3"]:
		s.add_piece(1, "Pawn", sq(c))
	no(play(s, "rite_fighter", sq("d4")), "no room for four either")
	eq(r.form, "normal", "unchanged")

func test_a_pawn_is_never_pushed_onto_the_last_row() -> void:
	var s := duel()
	s.add_piece(0, "Knight", sq("d6"))
	var p := s.add_piece(0, "Pawn", sq("d7"))
	s.add_piece(1, "Pawn", sq("d5"))
	play(s, "rite_fighter", sq("d6"))
	eq(p.base, "Pawn", "still a pawn")
	yes(p.pos.y != 7, "not on the last row")

func test_a_rook_hero_slides_with_its_whole_body() -> void:
	var s := duel()
	s.add_hero(0, "Rook", "Fighter", sq("d4"))
	eq(moves(s, "d4"), "a4 b4 c4 d2 d3 d5 d6 d7 d8 e4 f4 g4", "every place with room for four squares")
	s.add_piece(0, "Pawn", sq("e6"))
	eq(moves(s, "d4"), "a4 b4 c4 d2 d3 d5 e4 f4 g4", "a friend in front of its right half blocks it")

func test_a_big_attacker_hits_everything_it_lands_on() -> void:
	var s := duel()
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.add_piece(1, "Pawn", sq("d7"))
	s.add_piece(1, "Pawn", sq("e7"))
	eq(hits(s, "d4"), "d7", "one attack")
	yes(go(s, "d4", "d7"), "attack")
	eq(body(s, r), "d6 d7 e6 e7", "takes both and moves in")
	eq(s.units.size(), 3, "two kings and the rook")
	yes(grid_is_right(s), "grid")

func test_a_big_attacker_stays_when_one_enemy_survives() -> void:
	var s := duel()
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.add_piece(1, "Pawn", sq("d7"))
	var q := s.add_hero(1, "Queen", "Tanker", sq("e7"))
	q.guard_ready = false
	go(s, "d4", "d7")
	eq(body(s, r), "d3 d4 e3 e4", "stays")
	eq(q.hp, 3, "but hurt the survivor")

func test_any_square_of_a_big_piece_can_be_hit() -> void:
	var s := duel()
	var r := s.add_hero(1, "Rook", "Tanker", sq("d5"))
	eq(body(s, r), "c5 c6 d5 d6", "Black grows towards its own side")
	s.add_piece(0, "Bishop", sq("a4"))
	eq(hits(s, "a4"), "c6", "through its far corner")
	go(s, "a4", "c6")
	eq(r.hp, r.max_hp - 1, "hit once")

func test_a_knight_hero_jumps_with_two_squares() -> void:
	var s := duel()
	var n := s.add_hero(0, "Knight", "Fighter", sq("d4"))
	s.add_piece(0, "Pawn", sq("e5"))
	s.add_piece(1, "Pawn", sq("c5"))
	eq(moves(s, "d4"), "b3 b5 c2 e2 f3 f5", "needs both squares free")
	eq(hits(s, "d4"), "c6", "lands with its back half on the pawn")
	go(s, "d4", "c6")
	eq(body(s, n), "c5 c6", "taken")

func test_big_archers_shoot_from_any_square_without_moving() -> void:
	var s := duel()
	var r := s.add_hero(0, "Rook", "Archer", sq("d4"))
	s.add_piece(1, "Pawn", sq("d7"))
	s.add_piece(1, "Pawn", sq("a3"))
	eq(hits(s, "d4"), "a3 d7", "the squares it can hit")
	go(s, "d4", "a3")
	eq(body(s, r), "d3 d4", "stays")
	yes(s.unit_at(sq("a3")) == null, "shot")

func test_a_big_structure_bites_whatever_touches_it() -> void:
	var s := duel(ELD)
	s.add_hero(0, "Rook", "Tanker", sq("d4"))
	s.add_piece(1, "Pawn", sq("f3"))
	s.add_piece(1, "Pawn", sq("d5"))
	eq(moves(s, "d4"), "", "rooted")
	eq(hits(s, "d4"), "d5 f3", "neighbours of both squares")

func test_winged_boots_on_a_big_archer_do_not_break_its_aim() -> void:
	var s := duel()
	var n := s.add_hero(0, "Knight", "Archer", sq("d4"))
	n.items = ["winged_boots"]
	s.add_piece(1, "Pawn", sq("e2"))
	var o := MoveFunctions.options(s, n)
	for c in o.attacks:
		eq(MoveFunctions.victims(s, n, c).size(), 1, "attack on %s hits something" % names([c]))
	yes(sq("e2") in o.attacks, "the pawn beside its back half")

func test_a_converted_big_hero_shrinks() -> void:
	var s := duel(ELD)
	var r := s.add_hero(1, "Rook", "Fighter", sq("d5"))
	s.infect(r, 9, 0)
	eq(r.form, "thrall", "converted")
	eq(body(s, r), "d5", "one square")
	yes(grid_is_right(s), "grid")

func test_the_dragon_hatches_on_four_squares() -> void:
	var s := GameState.blank([DRG, IRON])
	var k := s.add_piece(0, "King", sq("e1"))
	s.add_piece(1, "King", sq("h8"))
	var p := s.add_piece(0, "Pawn", sq("e2"))
	k.form = "egg"
	k.egg_kind = "wings"
	s.hatch(k)
	eq(s.cells_of(k).size(), 4, "2x2")
	yes(sq("e1") in s.cells_of(k), "around the egg")
	yes(s.units.has(p.id), "the pawn only stepped aside")
	yes(grid_is_right(s), "grid")

func test_the_dragon_still_hatches_without_room() -> void:
	var s := GameState.blank([DRG, IRON])
	var k := s.add_piece(0, "King", sq("a1"))
	s.add_piece(1, "King", sq("h8"))
	s.add_piece(1, "Rook", sq("b2"))
	k.form = "egg"
	k.egg_kind = "wings"
	s.hatch(k)
	eq(k.form, "dragon", "hatched")
	eq(body(s, k), "a1", "small for now")
	s.remove(s.unit_at(sq("b2")))
	pass_turns(s, 2)
	eq(body(s, k), "a1 a2 b1 b2", "spreads out as soon as there is room")

func test_a_big_host_returns_only_where_it_fits() -> void:
	var s := duel(ELD)
	for x in 8:
		for y in 4:
			if not Vector2i(x, y) in [sq("a1"), sq("c1"), sq("f3"), sq("g3"), sq("f2"), sq("g2")]:
				s.add_piece(0, "Pawn", Vector2i(x, y))
	s.players[0].respawns = [{"base": "Rook", "role": "Fighter", "lives": 0, "turns": 1}]
	s._return_hosts()
	var u := s.unit_at(sq("f3"))
	yes(u != null and u.form == "hero", "came back")
	eq(body(s, u) if u != null else "", "f2 f3 g2 g3", "in the only 2x2 hole")

func test_no_castling_with_a_rook_hero() -> void:
	var s := GameState.blank([IRON, IRON])
	s.add_piece(0, "King", sq("e1"))
	s.add_piece(1, "King", sq("e8"))
	var r := s.add_piece(0, "Rook", sq("h1"))
	yes("g1" in moves(s, "e1"), "a plain rook can castle")
	s.make_hero(r, "Tanker")
	no("g1" in moves(s, "e1"), "a big one cannot")

func test_a_big_hero_dashes_up_to_its_target() -> void:
	var s := duel(AET)
	var r := s.add_hero(0, "Rook", "Fighter", sq("b4"))
	var t := s.add_hero(1, "Queen", "Tanker", sq("f4"))
	yes(use(s, r, "rocket_dash", sq("f4")), "dash")
	eq(body(s, r), "d3 d4 e3 e4", "right next to it")
	yes(t.hp < t.max_hp, "and hits")

func test_recall_brings_a_big_hero_home() -> void:
	var s := duel()
	var r := s.add_hero(0, "Rook", "Tanker", sq("e7"))
	yes(play(s, "recall", r.pos), "played")
	yes(s.units_dist(r, s.king_of(0)) == 1, "beside the King")
	yes(grid_is_right(s), "grid")

func test_every_destination_of_a_big_piece_can_be_clicked() -> void:
	for setup in [["Rook", "Fighter"], ["Knight", "Fighter"], ["Rook", "Tanker"]]:
		for side in 2:
			var s := duel()
			var u := s.add_hero(side, setup[0], setup[1], sq("d4"))
			var o := MoveFunctions.options(s, u)
			var squares := MoveFunctions.by_square(s, u, o.moves)
			for to in o.moves:
				yes(to in squares.values(), "%s side %d to %s" % [setup[0], side, names([to])])
			for c in squares:
				yes((c - squares[c]) in u.offsets, "a click lands on a square it will cover")
				no(c in s.cells_of(u), "never on itself")

func test_clicking_a_square_takes_the_shortest_way_there() -> void:
	var s := duel()
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	var squares := MoveFunctions.by_square(s, r, MoveFunctions.options(s, r).moves)
	eq(names([squares[sq("f4")]]), "e4", "one step right covers it")
	eq(names([squares[sq("e7")]]), "d7", "with its right half")

func test_attacks_are_clicked_on_the_enemy() -> void:
	var s := duel()
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.add_piece(1, "Pawn", sq("e6"))
	var o := MoveFunctions.options(s, r)
	var squares := MoveFunctions.by_square(s, r, o.attacks, true)
	eq(names(squares.keys()), "e6", "only the enemy's square")
	eq(names(squares.values()), "d6", "leads to the right action")

func test_royal_switch_does_not_swap_a_dragon_of_four_squares() -> void:
	var s := duel(IRON, DRG)
	var r := s.add_piece(0, "Rook", sq("g2"))
	var k := s.king_of(1)
	s.place(k, sq("g6"))
	k.form = "egg"
	k.egg_kind = "wings"
	s.hatch(k)
	eq(k.offsets.size(), 4, "a big King")
	k.armor = 0
	var h := s.add_hero(1, "Pawn", "Fighter", sq("e8"))
	h.slots = ["royal_switch"]
	var at: Array = MoveFunctions.options(s, r).attacks
	yes(s.apply({"t": "move", "id": r.id, "to": at[0], "hit": true}), "attack")
	for u in s.units.values():
		for c in s.cells_of(u):
			yes(s.tiles.has(c), "%s stands on the board at %s" % [u.title(), c])
			eq(s.unit_at(c), u, "%s owns %s" % [u.title(), c])
	eq(h.pos, sq("e8"), "the hero stays")
	eq(s.winner, 0, "a dragon without scales falls")

func test_royal_switch_cannot_be_played_for_a_dragon_of_four_squares() -> void:
	var s := duel(DRG, IRON)
	var k := s.king_of(0)
	var h := s.add_hero(0, "Pawn", "Fighter", sq("e5"))
	s.players[0].ap = 9
	s.players[0].hand = ["royal_switch"]
	eq(CardRules.why_not(s, "royal_switch"), "", "for a King on one square")
	s.place(k, sq("c2"))
	k.form = "egg"
	k.egg_kind = "wings"
	eq(CardRules.why_not(s, "royal_switch"), "", "for an egg")
	s.hatch(k)
	eq(k.offsets.size(), 4, "a big King")
	no(play(s, "royal_switch", h.pos), "it would do nothing")
	eq(CardRules.why_not_on(s, "royal_switch", h), "Your King is too large to swap places", "it says why")
	eq(CardRules.why_not(s, "royal_switch"), "Your King is too large to swap places", "at the card too")
	s.players[0].hand = ["counter_sigil"]
	yes(play(s, "counter_sigil", h.pos), "other traps are fine")

func test_royal_switch_cannot_be_set_on_a_hero_too_big_to_swap() -> void:
	var s := duel()
	s.add_hero(0, "Rook", "Tanker", sq("d4"))
	no(play(s, "royal_switch", sq("d4")), "2x2")
	s.add_hero(0, "Queen", "Tanker", sq("g4"))
	yes(play(s, "royal_switch", sq("g4")), "1x1")
