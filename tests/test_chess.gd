extends TestCase

func test_new_match_has_the_chess_setup() -> void:
	var s := GameState.new_match([IRON, ELD], ["Technology Advancing", "The Virus"], 7)
	eq(s.units.size(), 32, "pieces")
	eq(s.unit_at(sq("e1")).base, "King", "white king on e1")
	eq(s.unit_at(sq("d8")).base, "Queen", "black queen on d8")
	eq(s.unit_at(sq("d8")).side, 1, "d8 is black")
	eq(s.players[0].hand.size(), 4, "white hand")
	eq(s.players[1].hand.size(), 5, "black hand")

func test_pawn_moves_one_or_two_from_start() -> void:
	var s := duel()
	s.add_piece(0, "Pawn", sq("e2"))
	eq(moves(s, "e2"), "e3 e4", "white pawn")
	s.add_piece(1, "Pawn", sq("c7"))
	eq(moves(s, "c7"), "c5 c6", "black pawn goes down")

func test_pawn_is_blocked_and_takes_diagonally() -> void:
	var s := duel()
	s.add_piece(0, "Pawn", sq("e2"))
	s.add_piece(1, "Rook", sq("e3"))
	s.add_piece(1, "Rook", sq("d3"))
	eq(moves(s, "e2"), "", "blocked")
	eq(hits(s, "e2"), "d3", "takes diagonally only")

func test_sliders_stop_at_pieces() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(0, "Pawn", sq("d6"))
	s.add_piece(1, "Pawn", sq("f4"))
	eq(moves(s, "d4"), "a4 b4 c4 d1 d2 d3 d5 e4", "rook moves")
	eq(hits(s, "d4"), "f4", "rook hits")

func test_knight_jumps() -> void:
	var s := duel()
	s.add_piece(0, "Knight", sq("b1"))
	s.add_piece(0, "Pawn", sq("b2"))
	s.add_piece(0, "Pawn", sq("d2"))
	eq(moves(s, "b1"), "a3 c3", "knight")

func test_move_costs_one_ap_and_a_piece_moves_once_per_turn() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	eq(s.players[0].ap, 3, "ap at start")
	yes(go(s, "d4", "d5"), "first move")
	eq(s.players[0].ap, 2, "ap after")
	no(go(s, "d5", "d6"), "same piece again")

func test_no_action_without_ap() -> void:
	var s := duel()
	for i in 4:
		s.add_piece(0, "Rook", v(i + 1, 2))
	for i in 3:
		yes(s.apply({"t": "move", "id": s.unit_at(v(i + 1, 2)).id, "to": v(i + 1, 3)}), "move")
	no(s.apply({"t": "move", "id": s.unit_at(v(4, 2)).id, "to": v(4, 3)}), "fourth action")

func test_cannot_move_enemy_pieces_or_make_illegal_moves() -> void:
	var s := duel()
	s.add_piece(1, "Rook", sq("d4"))
	s.add_piece(0, "Rook", sq("b2"))
	no(go(s, "d4", "d5"), "enemy piece")
	no(go(s, "b2", "c3"), "rook diagonal")
	eq(s.players[0].ap, 3, "nothing spent")

func test_capture_removes_and_moves_in() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	var p := s.add_piece(1, "Pawn", sq("d6"))
	yes(go(s, "d4", "d6"), "capture")
	no(s.units.has(p.id), "pawn is gone")
	eq(r.pos, sq("d6"), "rook moved in")
	eq(s.unit_at(sq("d4")), null, "old square empty")

func test_taking_the_king_wins() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("h2"))
	yes(go(s, "h2", "h8"), "take the king")
	eq(s.winner, 0, "white wins")
	no(s.apply({"t": "end"}), "no actions after the end")

func test_castling_moves_both_pieces() -> void:
	var s := GameState.blank([IRON, IRON])
	s.add_piece(0, "King", sq("e1"))
	s.add_piece(1, "King", sq("e8"))
	s.add_piece(0, "Rook", sq("h1"))
	yes(moves(s, "e1").contains("g1"), "offered")
	yes(go(s, "e1", "g1"), "castle")
	eq(s.unit_at(sq("f1")).base, "Rook", "rook hopped over")

func test_no_castling_after_the_rook_moved() -> void:
	var s := GameState.blank([IRON, IRON])
	s.add_piece(0, "King", sq("e1"))
	s.add_piece(1, "King", sq("e8"))
	s.add_piece(0, "Rook", sq("h1")).has_moved = true
	no(moves(s, "e1").contains("g1"), "not offered")

func test_en_passant_only_right_after_the_double_step() -> void:
	var s := duel()
	s.add_piece(1, "Pawn", sq("d4"))
	s.add_piece(0, "Pawn", sq("e2"))
	go(s, "e2", "e4")
	pass_turns(s, 1)
	eq(hits(s, "d4"), "e3", "offered")
	var later := s.clone()
	yes(go(s, "d4", "e3"), "take in passing")
	eq(s.unit_at(sq("e4")), null, "passed pawn removed")
	eq(s.unit_at(sq("e3")).side, 1, "taker on e3")
	pass_turns(later, 2)
	eq(hits(later, "d4"), "", "too late a turn later")

func test_pawn_promotes_on_the_far_rank() -> void:
	var s := duel()
	var p := s.add_piece(0, "Pawn", sq("c7"))
	yes(go(s, "c7", "c8"), "step")
	eq(p.base, "Queen", "promoted")

func test_king_threat_is_reported() -> void:
	var s := duel()
	no(s.king_threatened(1), "safe")
	s.add_piece(0, "Rook", sq("h2"))
	yes(s.king_threatened(1), "rook on the file")

func test_clone_is_independent() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	var c := s.clone()
	go(c, "d4", "d5")
	eq(s.unit_at(sq("d4")).base, "Rook", "original unchanged")
	eq(s.players[0].ap, 3, "original ap")

func test_light_clone_never_changes_the_original() -> void:
	var s := GameState.new_match([DRG, AET], ["Wings and Claws", "Scrap Evolution"], 4)
	s.players[0].mana = 12
	s.players[0].ap = 3
	var snapshot := func() -> String:
		var out := ""
		for u in s.units.values():
			out += "%s%s%d%d%d%s%s|" % [u.form, u.pos, u.hp, u.shield, u.infection, u.acted, u.cooldowns]
		return out + str(s.grid.size()) + str(s.players[0].hand)
	var before: String = snapshot.call()
	for a in s.actions():
		var c := s.clone_light()
		yes(c.apply(a), "legal")
		c.apply({"t": "end"})
	eq(snapshot.call(), before, "original")
