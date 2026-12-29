extends TestCase

func play_turn(s: GameState, level: int) -> Array:
	var side := s.turn
	var did: Array = []
	for i in 12:
		var a := ComputerPlayer.choose(s, level, 5)
		did.append(a)
		if not s.apply(a):
			failures.append("illegal action %s" % a)
			return did
		if a.t == "end" or s.winner != -1:
			return did
	failures.append("never ended its turn (side %d)" % side)
	return did

func test_on_easy_every_deck_makes_its_own_number_of_mistakes() -> void:
	for faction in GameData.FACTIONS:
		for deck in GameData.styles(faction):
			yes(ComputerPlayer.EASY_NOISE.has(deck), "%s has a number" % deck)
			yes(ComputerPlayer.noise(0, deck) > ComputerPlayer.noise(1, deck), "%s: more mistakes on Easy than on Normal" % deck)
			near(ComputerPlayer.noise(1, deck), ComputerPlayer.NOISE[1], "%s on Normal" % deck)
	yes(ComputerPlayer.noise(0, "Scrap Evolution") < ComputerPlayer.noise(0, "Technology Advancing"), "the weakest deck makes fewer mistakes than the strongest")

func test_takes_the_king_when_it_can() -> void:
	for level in 3:
		var s := duel()
		s.add_piece(0, "Rook", sq("h2"))
		s.add_piece(1, "Queen", sq("a5"))
		play_turn(s, level)
		eq(s.winner, 0, "level %d" % level)

func test_clears_a_guard_to_reach_the_king() -> void:
	var s := duel()
	s.add_piece(0, "Bishop", sq("c3"))
	s.add_piece(1, "Pawn", sq("g7"))
	s.add_hero(0, "Pawn", "Archer", sq("g5"))
	play_turn(s, 1)
	eq(s.winner, 0, "archer shoots g7, bishop takes h8")

func test_moves_its_king_out_of_danger() -> void:
	for level in [1, 2]:
		var s := duel()
		s.add_piece(1, "Rook", sq("a6"))
		yes(s.king_threatened(0), "in danger before")
		play_turn(s, level)
		no(s.king_threatened(0), "safe after, level %d" % level)

func test_takes_a_free_queen() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("c3"))
	s.add_piece(1, "Queen", sq("c6"))
	play_turn(s, 1)
	eq(s.units.values().filter(func(u): return u.base == "Queen").size(), 0, "queen taken")

func test_cannot_see_enemy_traps_or_cards() -> void:
	var s := duel()
	var h := s.add_hero(1, "Rook", "Tanker", sq("d6"))
	h.slots = ["spike_trap", "rune_might"]
	s.players[1].hand = ["mend"]
	var seen := s.clone_seen_by(0, 1)
	eq(seen.units[h.id].slots, ["rune_might"], "trap hidden, rune visible")
	eq(seen.players[1].hand, [], "hand hidden")
	eq(h.slots.size(), 2, "real state untouched")

func test_plays_legal_turns_quickly_from_the_start() -> void:
	var s := GameState.new_match([DRG, ELD], ["Wings and Claws", "Helling Spawner"], 21)
	var worst := 0
	for i in 6:
		var t := Time.get_ticks_msec()
		play_turn(s, 2)
		worst = maxi(worst, Time.get_ticks_msec() - t)
	yes(worst < 8000, "slowest hard turn took %d ms" % worst)

func test_wants_scrap_next_to_its_heroes() -> void:
	var s := duel(AET)
	s.add_hero(0, "Rook", "Fighter", sq("d2"))
	var before := ComputerPlayer.score(s, 0)
	s.scrap = {sq("d3"): 1}
	yes(ComputerPlayer.score(s, 0) > before, "scrap is worth something")

func test_uses_its_actions_instead_of_waiting() -> void:
	var s := GameState.new_match([IRON, DRG], ["Stim Mania", "Wings and Claws"], 9)
	var spent := 0
	for i in 8:
		var had: int = s.players[s.turn].ap
		var did := play_turn(s, 1)
		spent += did.size() - 1
		if s.winner != -1:
			return
	yes(spent >= 18, "8 turns used %d actions" % spent)

func test_a_defended_piece_worries_it_less_than_a_lone_one() -> void:
	var lone := duel()
	lone.add_piece(0, "Knight", sq("d4"))
	lone.add_piece(1, "Rook", sq("d8"))
	var guarded := lone.clone()
	guarded.add_piece(0, "Pawn", sq("c3"))
	var pawn_value := ComputerPlayer.worth(guarded, guarded.unit_at(sq("c3")))
	yes(ComputerPlayer.score(guarded, 0) - pawn_value > ComputerPlayer.score(lone, 0) + 0.3, "cover counts")

func test_does_not_kill_a_virus_host_with_its_queen_if_a_pawn_can() -> void:
	var s := duel(IRON, ELD)
	s.players[0].ap = 1
	s.players[0].mana = 0
	var queen := s.add_piece(0, "Queen", sq("d1"))
	s.add_piece(0, "Pawn", sq("c4"))
	s.add_hero(1, "Pawn", "Fighter", sq("d5")).hp = 1
	play_turn(s, 1)
	eq(queen.infection, 0, "queen stays clean")
	yes(s.unit_at(sq("d5")) != null and s.unit_at(sq("d5")).base == "Pawn", "the pawn did it")

func test_a_badly_infected_queen_is_worth_much_less() -> void:
	var s := duel(IRON, ELD)
	var queen := s.add_piece(0, "Queen", sq("d1"))
	var clean := ComputerPlayer.worth(s, queen)
	queen.infection = 2
	yes(clean - ComputerPlayer.worth(s, queen) > 4.0, "one more and it belongs to the enemy")

func test_a_big_piece_does_not_cover_itself() -> void:
	var s := duel()
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	no(ComputerPlayer._is_covered(s, r), "nobody is near")
	s.add_piece(0, "Rook", sq("h3"))
	yes(ComputerPlayer._is_covered(s, r), "a rook beside its lower right square covers it")
	s = duel()
	r = s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.add_piece(0, "Pawn", sq("f2"))
	yes(ComputerPlayer._is_covered(s, r), "so does a pawn behind its right half")
