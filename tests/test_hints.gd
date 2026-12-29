extends ViewCase

func _open(factions := [IRON, DRG]) -> MatchMonitor:
	Session.hints = true
	return open(factions, [false, true])

func _labels(w: MatchMonitor) -> Array:
	return Wording.all_in(w.ui, true)

func test_a_chosen_ability_hints_how_to_use_it() -> void:
	var w := _open()
	var s := duel(IRON, DRG)
	s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.add_hero(0, "Pawn", "Archer", sq("b2"))
	s.add_piece(1, "Queen", sq("b5"))
	set_up(w, s)
	eq(w.ui.tip_text(), "", "nothing is chosen")
	w.click_cell(sq("d4"))
	w.pick_skill("stim")
	eq(w.ui.tip_text(), "Stim Pack: click the glowing Breacher Tank to use it.", "on itself")
	w.cancel()
	eq(w.ui.tip_text(), "", "gone when it is put down")
	w.click_cell(sq("b2"))
	w.pick_skill("railgun")
	eq(w.ui.tip_text(), "Railgun: click a glowing enemy.", "on an enemy")
	w.click_cell(sq("b5"))
	eq(w.ui.tip_text(), "", "gone when it has been used")
	close(w)

func test_a_chosen_card_hints_how_to_play_it() -> void:
	var w := _open()
	var s := duel(IRON, DRG)
	s.add_piece(0, "Pawn", sq("d2"))
	s.players[0].hand = ["insight", "rite_fighter", "conscription", "dimension"]
	set_up(w, s)
	w.pick_card("insight")
	eq(w.ui.tip_text(), "Insight: click the card to play it, or drag it onto the board.", "without a target")
	eq(w.ui.toast_text(), "", "and no message in the way")
	w.pick_card("rite_fighter")
	eq(w.ui.tip_text(), "Fighter Rite: click one of your glowing pieces.", "on a piece")
	w.pick_card("conscription")
	eq(w.ui.tip_text(), "Conscription: click a glowing square.", "on a square")
	w.pick_card("dimension")
	eq(w.ui.tip_text(), "Dimension Shift: click the card to play it, or drag it onto the board.", "only one land to shape")
	close(w)

func test_nothing_asks_to_click_again() -> void:
	var w := _open()
	var s := duel(IRON, DRG)
	s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	s.players[0].hand = ["insight"]
	set_up(w, s)
	w.click_cell(sq("d2"))
	w.pick_skill("fortify")
	var said := _labels(w)
	w.pick_card("insight")
	said += _labels(w)
	w.ui.open_pause()
	w.ui.press_choice("Main menu")
	said += _labels(w)
	eq(said.filter(func(t): return "lick again" in t or "lick the card again" in t or "second click" in t or "turn again" in t), [], "nowhere")
	no("Choose a target." in "\n".join(said), "and the panel stays free of instructions")
	close(w)

func test_the_hint_lies_at_the_bottom_in_the_middle() -> void:
	var w := _open()
	var s := duel(IRON, DRG)
	s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	set_up(w, s)
	w.click_cell(sq("d2"))
	w.pick_skill("fortify")
	await tree().process_frame
	await tree().process_frame
	var box: Rect2 = w.ui.tip.get_global_rect()
	var screen: Rect2 = w.ui._root.get_global_rect()
	near(box.get_center().x, screen.get_center().x, "in the middle")
	yes(box.end.y <= screen.end.y and box.end.y > screen.end.y - 30.0, "at the bottom: %s of %s" % [box.end.y, screen.end.y])
	eq(w.ui.tip.mouse_filter, Control.MOUSE_FILTER_IGNORE, "clicks go through it")
	close(w)

func test_hints_can_be_turned_off() -> void:
	Session.known = []
	var w := _open()
	var s := duel(IRON, DRG)
	s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	set_up(w, s)
	yes(w.ui.coach.visible, "the first match explains itself")
	Session.hints = false
	w.click_cell(sq("d2"))
	w.pick_skill("fortify")
	eq(w.ui.tip_text(), "", "no hint")
	no(w.ui.coach.visible, "and no advice either")
	Session.hints = true
	w.ui.refresh()
	yes(w.ui.tip_text() != "", "back at once")
	close(w)

func test_the_settings_have_a_switch_for_hints() -> void:
	Session.hints = true
	var p := SettingsPanel.new()
	var found := p.find_children("*", "CheckButton", true, false).filter(func(b): return b.text == "Hints")
	eq(found.size(), 1, "one switch")
	yes(found[0].button_pressed, "it is on")
	found[0].button_pressed = false
	no(Session.hints, "off")
	p.free()
	var file := "user://test_hints.cfg"
	Session.write(file)
	Session.hints = true
	Session.read(file)
	no(Session.hints, "and remembered")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	Session.hints = true

func test_a_used_ability_says_only_once_when_it_is_back() -> void:
	var w := _open()
	var s := duel(IRON, DRG)
	s.add_hero(0, "Rook", "Fighter", sq("d4"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	w.pick_skill("stim")
	w.click_cell(sq("d4"))
	eq(_labels(w).filter(func(t): return "eady in" in t), ["ready in 2 turns"], "beside its name")
	close(w)

func test_leaving_a_match_asks_first() -> void:
	var w := _open()
	set_up(w, duel(IRON, DRG))
	w.ui.open_pause()
	w.ui.press_choice("Main menu")
	eq(w.ui.dialog_choices(), ["Keep playing", "Main menu"], "two clear answers")
	yes("Return to the main menu?" in _labels(w), "the question")
	yes("This match will not be saved." in _labels(w), "what it means")
	w.ui.press_choice("Keep playing")
	no(w.ui.is_blocking(), "back in the match")
	w.ui.open_pause()
	w.ui.press_choice("Restart match")
	eq(w.ui.dialog_choices(), ["Keep playing", "Restart"], "the same for a new start")
	yes("Restart this match?" in _labels(w), "with its own question")
	close(w)

func test_a_question_does_what_was_answered() -> void:
	var w := _open()
	set_up(w, duel(IRON, DRG))
	var done := [0]
	w.ui.ask("Sure?", "", "Yes", func(): done[0] += 1)
	eq(done[0], 0, "asked first")
	w.ui.press_choice("Keep playing")
	eq(done[0], 0, "no")
	w.ui.ask("Sure?", "", "Yes", func(): done[0] += 1)
	w.ui.press_choice("Yes")
	eq([done[0], w.ui.is_blocking()], [1, false], "yes")
	close(w)

func test_a_finished_match_is_left_without_a_question() -> void:
	var w := _open()
	var s := duel(IRON, DRG)
	s.winner = 0
	set_up(w, s)
	var left := [0]
	w.ui.leave("Sure?", "Yes", func(): left[0] += 1)
	eq(left[0], 1, "nothing can be lost")
	close(w)

func test_ending_the_turn_with_the_king_in_danger_asks() -> void:
	var w := _open()
	var s := duel(IRON, DRG)
	s.add_piece(1, "Rook", sq("a5"))
	set_up(w, s)
	w.end_turn()
	eq(w.state.turn, 0, "not yet")
	yes("End your turn?" in _labels(w), "the question")
	yes("The Rook can kill your King!" in _labels(w), "and why it is asked")
	eq(w.ui.dialog_choices(), ["Keep playing", "End turn"], "two clear answers")
	w.ui.press_choice("Keep playing")
	eq(w.state.turn, 0, "still the same turn")
	w.end_turn()
	w.ui.press_choice("End turn")
	eq(w.state.turn, 1, "ended")
	close(w)

func test_a_stimmed_piece_stays_chosen_for_its_second_move() -> void:
	var w := _open()
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	w.pick_skill("stim")
	w.click_cell(sq("d4"))
	yes("One more move" in w.ui.unit_text(), "the panel tells that it worked: " + w.ui.unit_text())
	w.click_cell(sq("d6"))
	eq([w.selected, w.state.players[0].ap], [u.id, 2], "it can go on at once")
	no("One more move" in w.ui.unit_text(), "that was the first of two")
	w.click_cell(sq("d4"))
	eq([w.selected, w.state.players[0].ap], [0, 1], "and is done after that")
	close(w)

func test_a_spell_with_a_range_shows_how_far_it_reaches() -> void:
	var w := _open([DRG, IRON])
	var s := duel(DRG, IRON)
	s.add_hero(0, "Pawn", "Tanker", sq("e5"))
	s.add_piece(1, "Queen", sq("d6"))
	s.add_piece(1, "Rook", sq("d8"))
	s.players[0].hand = ["wyrmfire"]
	set_up(w, s)
	w.pick_card("wyrmfire")
	eq(marks(w, "card"), "d6", "who can be hit")
	var lit := marks(w, "range")
	yes("e7" in lit and "c3" in lit and "g7" in lit, "2 squares around the hero and the King: " + lit)
	no("d8" in lit or "e5" in lit, "no further, and not where the hero stands")
	w.click_cell(sq("d8"))
	eq(w.ui.toast_text(), "Too far: only within 2 squares of your heroes or your King", "and why not")
	w.cancel()
	eq(marks(w, "range"), "", "gone with the card")
	yes(Reach.of_card("wyrmfire").cells.has(Vector2i(2, 2)) and not Reach.of_card("wyrmfire").cells.has(Vector2i(3, 0)), "the compendium has a map of it")
	yes(not Reach.of_card("infest").is_empty(), "and of Infest")
	close(w)

func dragon(s: GameState, side: int, at: Vector2i, armor := 5) -> UnitState:
	var k := s.king_of(side)
	s.place(k, at)
	k.form = "egg"
	k.egg_kind = "wings"
	s.hatch(k)
	k.armor = armor
	return k

func test_a_large_target_glows_on_all_its_squares() -> void:
	var w := _open([IRON, DRG])
	var s := duel(IRON, DRG)
	var k := dragon(s, 1, sq("d5"))
	eq(k.offsets.size(), 4, "a target of four squares")
	var r := s.add_piece(0, "Rook", Vector2i(k.pos.x, 0))
	set_up(w, s)
	w.click_cell(r.pos)
	var body := names(s.cells_of(k))
	eq(marks(w, "attack"), body, "every square of it glows")
	eq(w.aims(), {k.id: "Attack"}, "and a sword floats over it")
	w.click_cell(s.cells_of(k)[3])
	yes(w.state.king_of(1).armor < 5, "a click on any of them attacks")
	close(w)

func test_the_sign_over_a_target_tells_what_hits_it() -> void:
	var w := _open([DRG, IRON])
	var s := duel(DRG, IRON)
	var h := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	var foe := s.add_hero(1, "Pawn", "Tanker", sq("d6"))
	s.players[0].hand = ["wyrmfire", "mend"]
	h.hp = 1
	set_up(w, s)
	eq(w.aims(), {}, "nothing is chosen")
	w.click_cell(h.pos)
	eq(w.aims(), {foe.id: "Attack"}, "a shot")
	w.pick_skill("flame_line")
	eq(w.aims(), {foe.id: "Ability"}, "an ability")
	w.cancel()
	w.pick_card("wyrmfire")
	eq(w.aims(), {foe.id: "Spell"}, "a spell")
	w.cancel()
	w.pick_card("mend")
	eq(w.aims(), {}, "own pieces only glow")
	close(w)

func test_an_ability_says_why_it_cannot_hit() -> void:
	var w := _open([DRG, IRON])
	var s := duel(IRON, DRG)
	var h := s.add_hero(0, "Bishop", "Archer", sq("d4"))
	var k := dragon(s, 1, sq("d6"), 0)
	var near := s.add_hero(1, "Pawn", "Tanker", sq("a4"))
	var far := s.add_hero(1, "Pawn", "Tanker", sq("h2"))
	set_up(w, s)
	w.click_cell(h.pos)
	w.pick_skill("railgun")
	eq(w.aims(), {near.id: "Ability"}, "the King without scales is no target")
	w.click_cell(k.pos)
	eq(w.ui.toast_text(), "He has no scales or shield. Only an attack can hurt this King", "and the game says why")
	eq(w.tool.get("skill", ""), "railgun", "the ability stays chosen")
	w.click_cell(far.pos)
	eq(w.ui.toast_text(), "Railgun does not reach that far", "too far away")
	k.armor = 2
	s.units.erase(near.id)
	set_up(w, s)
	w.click_cell(h.pos)
	w.pick_skill("railgun")
	eq(w.aims(), {k.id: "Ability"}, "with scales he is one")
	k.armor = 0
	set_up(w, s)
	w.click_cell(h.pos)
	eq(entry(w.state, w.state.units[h.id], "Railgun").skill.why_not, "Only an attack can hurt this King", "the panel says it as well")
	close(w)
