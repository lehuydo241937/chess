## The points at the top of the screen: the last ten moves, the number of the turn and the clock.
extends ViewCase

func move(w: MatchMonitor, a: String, b: String) -> void:
	w.click_cell(sq(a))
	w.click_cell(sq(b))

func test_a_new_match_has_no_moves_behind_it() -> void:
	var w := open([IRON, DRG])
	eq(w.history.size(), 0, "moves")
	eq(w.ui.timeline.number(), "1", "turn")
	eq(w.ui.timeline.side, 0, "White plays")
	close(w)

func test_a_move_becomes_the_newest_point() -> void:
	var w := open([IRON, DRG])
	move(w, "b1", "c3")
	eq(w.history.size(), 1, "one move")
	var e: Dictionary = w.history[-1]
	eq(e.kind, "move", "kind")
	eq(e.side, 0, "by White")
	eq(e.text, "Knight from b1 to c3", "what happened")
	yes(sq("b1") in e.cells and sq("c3") in e.cells, "where")
	move(w, "d2", "d4")
	eq(w.history[-1].text, "Pawn from d2 to d4", "newest at the end")
	close(w)

func test_a_capture_and_a_wound_are_told_apart() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(0, "Rook", sq("f4"))
	s.add_piece(1, "Pawn", sq("d6"))
	s.add_hero(1, "Pawn", "Tanker", sq("f6"))
	set_up(w, s)
	move(w, "d4", "d6")
	eq(w.history[-1].kind, "attack", "kind")
	eq([w.history[-1].text, w.history[-1].more], ["Rook attacks %s Pawn" % Chronicle.OTHER, ["%s Pawn dies" % Chronicle.OTHER]], "it died")
	move(w, "f4", "f6")
	eq([w.history[-1].text, w.history[-1].more], ["Rook attacks %s Pawn Tanker" % Chronicle.OTHER, ["%s Pawn Tanker -1 HP" % Chronicle.OTHER]], "it lives")
	close(w)

func test_abilities_and_cards_are_moves_too() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	s.players[0].hand = ["insight", "iron_sword"]
	set_up(w, s)
	w.click_cell(sq("d4"))
	w.pick_skill("fortify")
	w.pick_skill("fortify")
	eq(w.history[-1].kind, "skill", "ability")
	eq(w.history[-1].text, "%s uses Fortify" % u.plain_name(), "its text")
	w.pick_card("insight")
	w.pick_card("insight")
	eq(w.history[-1].text, "Insight", "a card without a target")
	w.pick_card("iron_sword")
	w.click_cell(sq("d4"))
	eq(w.history[-1].text, "Great Sword on %s" % u.plain_name(), "a card with one")
	eq(w.history.size(), 3, "three moves")
	close(w)

func test_only_ten_moves_are_remembered_and_ending_a_turn_is_none() -> void:
	var w := open([IRON, DRG])
	for i in 7:
		move(w, "b1" if i % 2 == 0 else "c3", "c3" if i % 2 == 0 else "b1")
		w.end_turn()
		w.ui.close_curtain()
		move(w, "b8" if i % 2 == 0 else "c6", "c6" if i % 2 == 0 else "b8")
		w.end_turn()
		w.ui.close_curtain()
	eq(w.history.size(), 10, "ten")
	eq(w.history.map(func(e): return e.side), [0, 1, 0, 1, 0, 1, 0, 1, 0, 1], "both players in turn")
	eq(w.ui.timeline.number(), "8", "the turn being played")
	close(w)

func test_the_points_grow_towards_the_turn() -> void:
	var w := open([IRON, DRG])
	var line: Timeline = w.ui.timeline
	var last := 0.0
	var x := -1.0
	for i in 11:
		yes(line.radius_of(i) > last, "point %d is larger" % i)
		yes(line.place_of(i).x > x, "and further right")
		last = line.radius_of(i)
		x = line.place_of(i).x
	close(w)

func test_the_turn_stands_close_to_the_last_move() -> void:
	var line := Timeline.new()
	var gap := func(i: int) -> float: return line.place_of(i + 1).x - line.place_of(i).x - line.radius_of(i) - (line.radius_of(i + 1) if i < 9 else Timeline.RIM)
	for i in 9:
		near(gap.call(i), gap.call(0), "the points have equal gaps, %d" % i)
	near(gap.call(9), gap.call(0) * 1.5, "the last gap is one and a half of them")
	yes(line.place_of(10).x + Timeline.RIM <= Timeline.SIZE.x, "it is all inside")
	line.free()

func test_pointing_at_a_point_names_the_move_and_shows_its_squares() -> void:
	var w := open([IRON, DRG])
	move(w, "b1", "c3")
	w.ui.timeline.point_at(w.ui.timeline.place_of(9))
	yes("Knight from b1 to c3" in w.ui.timeline.note(), "text: " + w.ui.timeline.note())
	eq(marks(w, "past"), "b1 c3", "squares on the board")
	w.ui.timeline.point_at(Vector2(-99, -99))
	eq(w.ui.timeline.note(), "", "no text")
	eq(marks(w, "past"), "", "no squares")
	w.ui.timeline.point_at(w.ui.timeline.place_of(0))
	eq(w.ui.timeline.note(), "", "an empty point says nothing")
	close(w)

func test_an_enemy_trap_on_the_line_stays_secret() -> void:
	var w := open([IRON, DRG], [false, false])
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	s.players[0].hand = ["spike_trap"]
	set_up(w, s)
	w.pick_card("spike_trap")
	w.click_cell(sq("d4"))
	eq(Chronicle.seen_by(w.history[-1], 0).text, "Spike Trap on %s" % u.plain_name(), "the owner reads it")
	var seen: Dictionary = Chronicle.seen_by(w.history[-1], 1)
	eq(seen.text, "A hidden trap on a hero", "the enemy does not")
	eq(seen.cells, [], "nor where")
	no("spike" in seen.art, "nor in the picture: " + seen.art)
	close(w)

func test_a_new_position_forgets_the_old_moves() -> void:
	var w := open([IRON, DRG])
	move(w, "b1", "c3")
	set_up(w, duel())
	eq(w.history.size(), 0, "moves")
	close(w)

# --- The clock -----------------------------------------------------------

func timed(seconds: int, computer := [false, false]) -> MatchMonitor:
	var w := open([IRON, DRG], computer)
	Session.turn_time = seconds
	w.load_state(w.state)
	return w

func test_the_clock_runs_out_and_ends_the_turn() -> void:
	var w := timed(60)
	near(w.time_left(), 1.0, "full")
	w.tick(15.0)
	near(w.time_left(), 0.75, "a quarter is gone")
	w.tick(44.0)
	eq(w.state.turn, 0, "still White's turn")
	w.click_cell(sq("b1"))
	w.tick(1.5)
	eq(w.state.turn, 1, "time is up")
	eq(w.selected, 0, "nothing stays picked")
	near(w.time_left(), 1.0, "Black has a full clock")
	close(w)

func test_the_clock_waits_while_a_window_is_open() -> void:
	var w := timed(60)
	w.ui.open_pause()
	w.tick(30.0)
	near(w.time_left(), 1.0, "paused")
	w.ui.close_dialog()
	w.tick(30.0)
	near(w.time_left(), 0.5, "goes on")
	w.end_turn()
	w.ui.raise_curtain(1)
	w.tick(30.0)
	near(w.time_left(), 1.0, "nobody sits at the board yet")
	close(w)

func test_the_clock_waits_for_the_computer_and_the_end() -> void:
	var w := timed(60)
	w.state.winner = 0
	w.tick(90.0)
	near(w.time_left(), 1.0, "the match is over")
	close(w)

func test_without_a_limit_there_is_no_clock() -> void:
	var w := timed(0)
	w.tick(9999.0)
	eq(w.time_left(), -1.0, "no clock")
	eq(w.state.turn, 0, "nobody is hurried")
	close(w)

func test_a_threatened_king_does_not_stop_the_clock() -> void:
	var w := timed(30)
	var s := duel()
	s.add_piece(1, "Rook", sq("a5"))
	set_up(w, s)
	w.tick(31.0)
	eq(w.state.turn, 1, "the turn ended without asking again")
	close(w)

func test_the_line_wears_the_look_of_whoever_plays() -> void:
	var w := open([ELD, AET])
	eq(w.ui.timeline.faction, ELD, "White")
	w.end_turn()
	w.ui.close_curtain()
	eq(w.ui.timeline.faction, AET, "Black")
	close(w)

# --- The beam ------------------------------------------------------------

func test_the_light_turns_from_yellow_to_orange_to_red() -> void:
	eq(Timeline.stage(1.0), "calm", "at the start")
	eq(Timeline.stage(0.51), "calm", "more than half")
	eq(Timeline.stage(0.5), "warning", "half")
	eq(Timeline.stage(0.1), "warning", "a tenth")
	eq(Timeline.stage(0.099), "danger", "less than a tenth")
	eq(Timeline.stage(0.0), "danger", "nothing")
	var c: Color = Timeline.LIGHT.calm
	yes(c.h > 0.11 and c.h < 0.17, "yellow: %.3f" % c.h)
	c = Timeline.LIGHT.warning
	yes(c.h > 0.05 and c.h < 0.10, "orange: %.3f" % c.h)
	c = Timeline.LIGHT.danger
	yes(c.h < 0.03 or c.h > 0.97, "red: %.3f" % c.h)

func test_the_beam_is_as_long_as_the_time_and_thins_outward() -> void:
	for f in GameData.FACTIONS:
		var w := open([f, DRG])
		Session.turn_time = 60
		w.load_state(w.state)
		var line: Timeline = w.ui.timeline
		var whole := line.beam_length()
		yes(whole > 500.0, "%s: it reaches past all ten points: %.0f" % [f, whole])
		w.tick(30.0)
		near(line.beam_length() / whole, 0.5, "%s: half the time, half the beam" % f)
		eq(line.stage_now(), "warning", f)
		w.tick(25.0)
		eq(line.stage_now(), "danger", f)
		var last := 99.0
		for i in 11:
			var wide := line.beam_width(i / 10.0)
			yes(wide < last, "%s: thinner at %d tenths" % [f, i])
			last = wide
		near(last, 0.0, "%s: it ends in a point" % f)
		close(w)

func test_the_beam_runs_behind_the_middle_of_all_moves() -> void:
	var w := open([IRON, DRG])
	var line: Timeline = w.ui.timeline
	for i in 11:
		near(line.place_of(i).y, Timeline.MID, "point %d sits on the beam" % i)
	var ray: ColorRect = line.find_children("*", "ColorRect", true, false)[0]
	near(ray.position.y + ray.size.y / 2.0, Timeline.MID, "the middle of the light")
	yes(ray.show_behind_parent, "it is drawn behind the points")
	close(w)

func test_the_light_does_not_shine_through_a_move() -> void:
	var w := open([IRON, DRG])
	var line: Timeline = w.ui.timeline
	move(w, "b1", "c3")
	var beads := line.beads()
	eq(beads.size(), 10, "one for each point")
	near(beads[9].x, line.place_of(9).x, "where the newest move is")
	yes(beads[9].y > line.radius_of(9) * 0.8, "it hides the light: %.1f" % beads[9].y)
	yes(beads[8].y < line.radius_of(8) * 0.5, "an empty place hides little: %.1f" % beads[8].y)
	close(w)

func test_the_beam_rests_while_no_clock_runs() -> void:
	var w := timed(0)
	eq(w.ui.timeline.stage_now(), "calm", "no limit")
	near(w.ui.timeline.beam_length() / w.ui.timeline.whole_length(), 1.0, "whole")
	close(w)
