## Undo against the computer: back to the closest turn, and only once until the next move.
extends ViewCase

## Iron against the computer, with a few pieces to play with.
func game(human := 0) -> MatchMonitor:
	var w := open([IRON, DRG], [human == 1, human == 0])
	return w

## Lets the computer play until the person has the next turn, or the match is over.
func wait_for_person(w: MatchMonitor) -> void:
	for i in 400:
		if w.state.winner != -1 or w.state.is_draw or not w.is_away(w.state.turn) and not w.busy:
			return
		await tree().process_frame

## Everything the rules know about a match, to compare two of them.
func all_of(s: GameState) -> String:
	var units := s.units.keys()
	units.sort()
	return var_to_str([units.map(func(id): return Wire._plain(s.units[id])), s.players.map(func(p): return Wire._plain(p)), s.tiles, s.scrap, s.en_passant,
		s.turn, s.turn_number, s.winner, s.is_draw, s.next_id, s.rng_state])

func step(w: MatchMonitor, from: String, to: String) -> void:
	w.click_cell(sq(from))
	w.click_cell(sq(to))

func test_there_is_nothing_to_undo_at_first() -> void:
	var w := game()
	yes(w.ui.undo_button().visible, "the button is there")
	yes(w.ui.undo_button().disabled, "but does nothing")
	yes("Nothing to undo" in w.ui.undo_button().tooltip_text, "it says why")
	w.undo()
	eq(w.state.turn_number, 1, "still turn 1")
	close(w)

func test_undo_takes_back_everything_done_this_turn() -> void:
	var w := game()
	var before := all_of(w.state)
	step(w, "b1", "c3")
	step(w, "e2", "e4")
	no(w.ui.undo_button().disabled, "there is something to undo")
	yes("start of this turn" in w.ui.undo_button().tooltip_text, "it says where it leads")
	w.ui.undo_button().pressed.emit()
	eq(all_of(w.state), before, "as at the start of the turn")
	eq(mismatches(w), "", "view and rules agree")
	eq(w.history, [], "the history too")
	eq(marks(w, "last"), "", "no mark of a move that never was")
	close(w)

func test_it_works_again_only_after_a_move() -> void:
	var w := game()
	var before := all_of(w.state)
	step(w, "b1", "c3")
	w.undo()
	yes(w.ui.undo_button().disabled, "used")
	yes("Make a move first" in w.ui.undo_button().tooltip_text, "it says why")
	step(w, "g1", "f3")
	no(w.ui.undo_button().disabled, "after a move")
	w.undo()
	eq(all_of(w.state), before, "back again")
	close(w)

func test_with_nothing_done_yet_it_leads_to_the_turn_before() -> void:
	var w := game()
	var first := all_of(w.state)
	step(w, "b1", "c3")
	w.end_turn()
	await wait_for_person(w)
	eq([w.state.turn, w.state.turn_number], [0, 2], "the computer has answered")
	yes("start of your last turn" in w.ui.undo_button().tooltip_text, "it says where it leads")
	w.undo()
	eq(all_of(w.state), first, "the move of the computer is taken back as well")
	eq(mismatches(w), "", "view and rules agree")
	yes(w.may_act(), "the person plays on")
	yes(w.ui.undo_button().disabled, "not further back")
	close(w)

func test_it_never_leads_back_more_than_one_turn() -> void:
	var w := game()
	step(w, "b1", "c3")
	w.end_turn()
	await wait_for_person(w)
	var second := all_of(w.state)
	step(w, "c3", "b5" if w.state.is_free(sq("b5")) else "a4")
	w.end_turn()
	await wait_for_person(w)
	eq(w.state.turn_number, 3, "turn 3")
	w.undo()
	eq(all_of(w.state), second, "turn 2")
	w.undo()
	eq(all_of(w.state), second, "and no further")
	# Ending the turn is no move.
	w.end_turn()
	await wait_for_person(w)
	yes(w.ui.undo_button().disabled, "still used up after an empty turn")
	var third := all_of(w.state)
	step(w, "a2", "a3" if w.state.is_free(sq("a3")) else "a4")
	w.undo()
	eq(all_of(w.state), third, "after a move it is back, for this turn")
	close(w)

func test_an_empty_turn_can_be_taken_back() -> void:
	var w := game()
	var first := all_of(w.state)
	w.end_turn()
	await wait_for_person(w)
	no(w.ui.undo_button().disabled, "End turn by mistake")
	w.undo()
	eq(all_of(w.state), first, "turn 1 again")
	close(w)

func test_the_same_cards_and_luck_come_again() -> void:
	var w := game()
	w.state.players[0].hand = ["insight"]
	w.state.players[0].mana = 5
	set_up(w, w.state)
	var play_it := func() -> Array:
		w.pick_card("insight")
		w.pick_card("insight")
		return w.state.players[0].hand
	var got: Array = play_it.call().duplicate()
	eq(got.size(), 2, "two cards drawn")
	w.undo()
	eq(w.state.players[0].hand, ["insight"], "given back")
	eq(play_it.call(), got, "the same two again")
	close(w)

func test_heroes_land_and_new_pieces_vanish_from_the_board() -> void:
	var w := game()
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("c3"))
	s.add_piece(0, "Pawn", sq("d2"))
	s.add_piece(1, "Pawn", sq("c6"))
	s.players[0].ap = 9
	s.players[0].hand = ["rite_fighter", "conscription", "dimension", "dimension"]
	set_up(w, s)
	var before := all_of(w.state)
	step(w, "c3", "c6")
	w.do({"t": "card", "card": "rite_fighter", "to": sq("d2"), "section": ""})
	w.do({"t": "card", "card": "conscription", "to": sq("g2"), "section": ""})
	w.do({"t": "card", "card": "dimension", "to": Vector2i.ZERO, "section": "home"})
	w.do({"t": "card", "card": "dimension", "to": Vector2i.ZERO, "section": "left"})
	eq(w.board.squares.size(), 128, "a second board")
	w.undo()
	eq(all_of(w.state), before, "the rules")
	eq(mismatches(w), "", "the board")
	eq(w.board.landmarks(), 0, "no landmark of land that is gone")
	eq(w.board.names_shown().size(), 16, "letters and numbers at the edge")
	# What was there before the turn stays.
	w.do({"t": "card", "card": "dimension", "to": Vector2i.ZERO, "section": "home"})
	var signs := w.board.landmarks()
	yes(signs > 0, "landmarks of the new land")
	w.end_turn()
	await wait_for_person(w)
	w.state.players[0].mana = 9
	w.do({"t": "card", "card": "dimension", "to": Vector2i.ZERO, "section": "left"})
	eq(w.board.squares.size(), 128, "a second board in the next turn")
	w.undo()
	eq(w.board.landmarks(), signs, "the older land keeps them")
	eq(mismatches(w), "", "the board again")
	close(w)

func test_what_is_left_of_an_undone_turn_does_not_reach_the_marks() -> void:
	# The same turn can be tried again and again, and always begins the same.
	var w := game()
	var before := all_of(w.state)
	var dice := RandomNumberGenerator.new()
	dice.seed = 4
	for round_ in 25:
		for i in 1 + dice.randi() % 2:
			var list := w.state.actions()
			if not list.is_empty():
				w.do(list[dice.randi() % list.size()])
		w.undo()
		if all_of(w.state) != before:
			eq(all_of(w.state), before, "try %d" % round_)
			break
	eq(mismatches(w), "", "view and rules agree")
	close(w)

func test_after_a_defeat_the_last_turn_can_be_taken_back() -> void:
	var w := game()
	var s := duel(IRON, DRG)
	s.place(s.king_of(0), sq("e1"))
	s.add_piece(0, "Rook", sq("e2"))
	s.add_piece(1, "Queen", sq("e7"))
	set_up(w, s)
	var before := all_of(w.state)
	step(w, "e2", "a2")
	w.do({"t": "end"})
	await wait_for_person(w)
	eq(w.state.winner, 1, "the computer has won")
	yes(w.can_undo(), "one more try")
	yes("Undo last turn" in w.ui.result_choices(), "offered with the result")
	w.undo()
	eq(all_of(w.state), before, "before the mistake")
	eq(w.state.winner, -1, "nobody has won")
	yes(w.may_act(), "playing on")
	eq(w.opened, [], "what the match has unlocked is not announced twice")
	close(w)

func test_a_victory_is_not_taken_back() -> void:
	var w := game()
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("h2"))
	set_up(w, s)
	step(w, "h2", "h8")
	eq(w.state.winner, 0, "won")
	no(w.can_undo(), "no Undo")
	no("Undo last turn" in w.ui.result_choices(), "nor with the result")
	close(w)

func test_a_match_counts_only_once() -> void:
	var saved := [Session.unlocked, Session.known, Session.file]
	Session.file = ""
	Session.unlocked = [IRON]
	Session.known = []
	var w := game()
	var lose := func() -> void:
		w.state.winner = 1
		w._next_step()
	step(w, "b1", "c3")
	lose.call()
	eq(w.opened, [ELD], "it has unlocked the next faction")
	w.undo()
	step(w, "b1", "c3")
	Session.unlocked = [IRON]
	lose.call()
	eq(Session.unlocked, [IRON], "not counted a second time")
	Session.unlocked = saved[0]
	Session.known = saved[1]
	Session.file = saved[2]
	close(w)

func test_the_person_may_play_black() -> void:
	var w := game(1)
	await wait_for_person(w)
	eq(w.state.turn, 1, "Black to move")
	yes(w.ui.undo_button().disabled, "nothing to undo yet: the first move was not theirs")
	var before := all_of(w.state)
	step(w, "b8", "c6" if w.state.is_free(sq("c6")) else "a6")
	w.undo()
	eq(all_of(w.state), before, "the start of their turn")
	eq(w.viewer, 1, "seen from their side")
	close(w)

func test_only_against_the_computer() -> void:
	for who in [[false, false], [true, true]]:
		var w := open([IRON, DRG], who)
		no(w.ui.undo_button().visible, "computer plays %s" % [who])
		if not who[0]:
			step(w, "b1", "c3")
			w.undo()
			eq(w.state.unit_at(sq("c3")).base, "Knight", "nothing is taken back")
		close(w)

func test_not_while_the_computer_plays() -> void:
	var w := game()
	step(w, "b1", "c3")
	w.end_turn()
	eq(w.state.turn, 1, "its turn")
	no(w.can_undo(), "it has to finish first")
	yes(w.ui.undo_button().disabled, "the button knows")
	await wait_for_person(w)
	close(w)

func test_the_clock_starts_anew() -> void:
	var w := game()
	Session.turn_time = 60
	w.load_state(w.state)
	step(w, "b1", "c3")
	w._seconds = 7.0
	w.undo()
	near(w.time_left(), 1.0, "a whole turn")
	Session.turn_time = 0
	close(w)

func test_ctrl_and_z_do_the_same() -> void:
	var w := game()
	step(w, "b1", "c3")
	var e := InputEventKey.new()
	e.physical_keycode = KEY_Z
	e.keycode = KEY_Z
	e.pressed = true
	w._unhandled_input(e)
	yes(w.state.is_free(sq("b1")), "Z alone does nothing")
	e.ctrl_pressed = true
	w._unhandled_input(e)
	eq(w.state.unit_at(sq("b1")).base, "Knight", "taken back")
	close(w)

func test_undo_lets_go_of_what_was_chosen() -> void:
	var w := game()
	step(w, "b1", "c3")
	w.state.players[0].hand = ["rite_fighter"]
	w.state.players[0].mana = 9
	w.pick_card("rite_fighter")
	w.undo()
	eq([w.selected, w.tool], [0, {}], "nothing is chosen")
	eq(marks(w, "card"), "", "and nothing glows")
	close(w)
