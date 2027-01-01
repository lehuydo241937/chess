extends TestCase

func started(a := IRON, b := DRG, match_seed := 5) -> Array:
	var s := GameState.new_match([a, b], [GameData.styles(a)[0], GameData.styles(b)[0]], match_seed)
	return [s, MatchLog.new(s, {"mode": "pve", "seed": match_seed, "by": ["person", "computer"]})]

func note(s: GameState, l: MatchLog, a: Dictionary) -> bool:
	l.before(s, a)
	if not s.apply(a):
		return false
	l.after(s, a, s.events)
	s.events.clear()
	return true

func test_a_move_is_told_with_piece_and_squares() -> void:
	var x := started()
	var s: GameState = x[0]
	yes(note(s, x[1], {"t": "move", "id": s.unit_at(sq("e2")).id, "to": sq("e4")}), "played")
	var m: Dictionary = x[1].moves[0]
	eq([m.turn, m.side, m.kind, m.piece, m.from, m.to], [1, "White", "move", "Pawn", "e2", "e4"], "who, from, to")
	eq(m.text, "Pawn e2 to e4", "in words")
	eq(m.do, {"t": "move", "id": s.unit_at(sq("e4")).id, "to": [4, 3]}, "and so that it can be played again")

func test_an_attack_tells_who_died() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d1"))
	s.add_piece(1, "Bishop", sq("d5"))
	s.events.clear()
	var l := MatchLog.new(s, {})
	note(s, l, {"t": "move", "id": s.unit_at(sq("d1")).id, "to": sq("d5")})
	eq(l.moves[0].kind, "attack", "an attack")
	eq(l.moves[0].text, "Rook d1 attacks Black Bishop d5", "on whom")
	eq(l.moves[0].results, ["Black Bishop d5 dies"], "and what came of it")

func test_cards_abilities_and_the_end_of_a_turn_are_moves() -> void:
	var s := duel()
	s.add_piece(0, "Knight", sq("d4"))
	s.add_piece(1, "Pawn", sq("d6"))
	s.players[0].hand = ["rite_archer"]
	s.players[0].ap = 3
	s.events.clear()
	var l := MatchLog.new(s, {})
	yes(note(s, l, {"t": "card", "card": "rite_archer", "to": sq("d4"), "section": ""}), "a rite")
	eq([l.moves[0].kind, l.moves[0].card, l.moves[0].text], ["card", "Archer Rite", "Archer Rite on Knight d4"], "a card")
	yes("White Knight d4 becomes Knight Archer" in l.moves[0].results, "what it did: %s" % [l.moves[0].results])
	s = duel()
	var h := s.add_hero(0, "Bishop", "Archer", sq("d4"))
	s.add_piece(1, "Pawn", sq("d6"))
	s.players[0].ap = 3
	s.events.clear()
	l = MatchLog.new(s, {})
	yes(note(s, l, {"t": "skill", "id": h.id, "skill": "railgun", "to": sq("d6")}), "an ability")
	eq([l.moves[0].kind, l.moves[0].ability, l.moves[0].text], ["ability", "Railgun", "Bishop Archer d4 uses Railgun on d6"], "an ability")
	yes(note(s, l, {"t": "end"}), "the end")
	eq([l.moves[1].kind, l.moves[1].text], ["end", "ends the turn"], "the end of a turn")

func test_the_report_has_everything_about_a_match() -> void:
	var x := started()
	var s: GameState = x[0]
	note(s, x[1], {"t": "move", "id": s.unit_at(sq("e2")).id, "to": sq("e4")})
	var r: Dictionary = x[1].report(s, "left")
	eq(r.sides, [{"color": "White", "faction": IRON, "deck": GameData.styles(IRON)[0], "by": "person"}, {"color": "Black", "faction": DRG, "deck": GameData.styles(DRG)[0], "by": "computer"}], "who played what")
	eq([r.mode, r.seed, r.turns, r.undos, r.moves.size()], ["pve", 5, 1, 0, 1], "how")
	eq(r.result, {"finished": false, "winner": "", "how": "left"}, "it was left")
	eq([r.pieces.White.size(), r.pieces.Black.size()], [16, 16], "all pieces that are left")
	eq(r.id.length(), 32, "a number of its own")
	yes(r.started > 1700000000 and r.seconds >= 0, "when and how long")
	eq(JSON.parse_string(JSON.stringify(r)).moves.size(), 1, "it can be written down")

func test_a_piece_is_listed_with_what_it_has() -> void:
	var s := duel()
	var h := s.add_hero(0, "Rook", "Tanker", sq("c3"))
	h.items = ["iron_sword"]
	h.hp -= 1
	var p: Dictionary = MatchLog.pieces(s, 0)[1]
	eq([p.piece, p.name, p.at, p.hp, p.max_hp, p.squares.size(), p.squares.has("c3")], ["Rook Tanker", h.title(), "c3", h.hp, h.max_hp, h.offsets.size(), true], "a hero")
	eq(p.items, ["Great Sword"], "with its items")

func test_the_end_of_a_match_says_how_it_was_won() -> void:
	var s := duel()
	var l := MatchLog.new(s, {})
	s.winner = 1
	eq(l.report(s).result, {"finished": true, "winner": "Black", "how": "King captured"}, "a King fell")
	eq(l.report(s, "gave up").result, {"finished": true, "winner": "Black", "how": "gave up"}, "somebody gave up")
	s.winner = -1
	s.is_draw = true
	eq(l.report(s).result, {"finished": true, "winner": "draw", "how": "draw"}, "nobody won")

func test_an_undone_turn_is_taken_out_and_counted() -> void:
	var x := started()
	var s: GameState = x[0]
	var l: MatchLog = x[1]
	note(s, l, {"t": "move", "id": s.unit_at(sq("e2")).id, "to": sq("e4")})
	note(s, l, {"t": "move", "id": s.unit_at(sq("d2")).id, "to": sq("d4")})
	l.back_to(1)
	eq([l.moves.size(), l.undone], [1, 1], "one move is left")

func ends_match(s: GameState, a: Dictionary) -> bool:
	var c := s.clone_light()
	c.apply(a)
	return c.winner != -1 or c.is_draw

func test_a_whole_match_can_be_played_again_from_its_log() -> void:
	for pair in [[IRON, ELD], [DRG, AET], [AET, ELD]]:
		var x := started(pair[0], pair[1], 11)
		var s: GameState = x[0]
		var l: MatchLog = x[1]
		var r := RandomNumberGenerator.new()
		r.seed = 4
		for i in 220:
			if s.winner != -1 or s.is_draw:
				break
			var all := s.actions()
			if l.moves.size() < 80:
				all = all.filter(func(a): return not ends_match(s, a))
			note(s, l, {"t": "end"} if all.is_empty() or r.randf() < 0.12 else all[r.randi() % all.size()])
		var report: Dictionary = JSON.parse_string(JSON.stringify(l.report(s)))
		var again := GameState.new_match(report.sides.map(func(p): return p.faction), report.sides.map(func(p): return p.deck), int(report.seed))
		var refused := 0
		for m in report.moves:
			refused += int(not again.apply(MatchLog.action(m.do)))
		eq(refused, 0, "every move is allowed again")
		eq(MatchLog.pieces(again, 0) + MatchLog.pieces(again, 1), MatchLog.pieces(s, 0) + MatchLog.pieces(s, 1), "and it ends with the same pieces")
		yes(report.moves.size() > 60, "a real match")
