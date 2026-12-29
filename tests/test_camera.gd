extends ViewCase

const SHAPES := [Rect2(0, 0, 16, 16), Rect2(0, 0, 32, 16), Rect2(0, 0, 16, 32), Rect2(0, 0, 32, 32)]

func screen_of(w: MatchMonitor, at: Vector3) -> Vector2:
	return w.camera.camera.unproject_position(at)

func middle(w: MatchMonitor) -> Vector2:
	return screen_of(w, w.camera.home)

func button(w: MatchMonitor, index: int, pressed: bool, at: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = index
	e.pressed = pressed
	e.position = at
	e.global_position = at
	tree().root.push_input(e, true)

func slide(way: Vector2, at: Vector2, shift := false) -> void:
	var e := InputEventMouseMotion.new()
	e.relative = way
	e.position = at
	e.global_position = at
	e.shift_pressed = shift
	tree().root.push_input(e, true)

func drag(w: MatchMonitor, index: int, way: Vector2, shift := false) -> void:
	var at := Vector2(500, 420)
	button(w, index, true, at)
	slide(way, at + way, shift)
	button(w, index, false, at + way)
	await frames(1)

func frames(n: int) -> void:
	for i in n:
		await tree().process_frame

func press(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		tree().root.push_input(e, true)
	await frames(1)

func hold(action: String, n := 12) -> void:
	Input.action_press(action)
	await frames(n)
	Input.action_release(action)
	await frames(1)

func test_the_right_button_turns_and_tilts() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	yes(w.camera.is_home(), "the match starts at home")
	await drag(w, MOUSE_BUTTON_RIGHT, Vector2(120, 60))
	yes(absf(w.camera.view().turn) > 10.0, "turned by %s" % w.camera.view().turn)
	yes(w.camera.view().tilt > CameraPivot.REST_PITCH + 5.0, "tilted to %s" % w.camera.view().tilt)
	no(w.camera.is_home(), "not at home any more")
	close(w)

func test_the_board_stays_in_its_place_while_the_view_turns() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	var before := middle(w)
	for i in 8:
		w.camera.turn(Vector2(180, 0))
		await frames(1)
		yes(middle(w).distance_to(before) < 2.0, "after %d turns the middle of the board is at %s, was at %s" % [i + 1, middle(w), before])
	close(w)

func test_the_middle_button_moves_the_view() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	for way in [[MOUSE_BUTTON_MIDDLE, false], [MOUSE_BUTTON_RIGHT, true]]:
		w.camera.go_home(true)
		var before := middle(w)
		await drag(w, way[0], Vector2(-90, 0), way[1])
		yes(middle(w).x < before.x - 40.0, "the board follows the mouse: from %s to %s" % [before, middle(w)])
		near(w.camera.view().turn, 0.0, "it does not turn")
	close(w)

func test_the_view_cannot_leave_the_board() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	for way in [Vector2(9000, 0), Vector2(-9000, 0), Vector2(0, 9000), Vector2(0, -9000)]:
		w.camera.go_home(true)
		w.camera.move(way)
		await frames(1)
		var at: Vector3 = w.camera.home + w.camera.view().move
		yes(w.board.bounds().grow(0.01).has_point(Vector2(at.x, at.z)), "after %s it looks at %s" % [way, at])
	close(w)

func test_keys_move_turn_and_tilt() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	await hold("camera_ahead")
	yes(w.camera.view().move.z > 0.0, "ahead is towards the enemy: %s" % w.camera.view().move)
	w.camera.look_from(1, true)
	await hold("camera_ahead")
	yes(w.camera.view().move.z < 0.0, "for Black too: %s" % w.camera.view().move)
	await hold("camera_right")
	yes(w.camera.view().turn != 0.0, "turned")
	await hold("camera_up")
	yes(w.camera.view().tilt > CameraPivot.REST_PITCH, "higher")
	await press("camera_reset")
	yes(w.camera.is_home(), "Space leads back")
	close(w)

func test_the_keys_rest_while_a_question_is_open() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	w.ui.open_pause()
	await frames(1)
	await hold("camera_ahead")
	await hold("camera_right")
	await drag(w, MOUSE_BUTTON_RIGHT, Vector2(120, 60))
	yes(w.camera.is_home(), "nothing moved behind the menu")
	close(w)

func test_a_drag_that_ends_over_the_cards_ends() -> void:
	var w := open([IRON, DRG])
	await frames(2)
	var card: Control = w.ui.end_button()
	button(w, MOUSE_BUTTON_RIGHT, true, Vector2(500, 420))
	slide(Vector2(40, 0), Vector2(540, 420))
	button(w, MOUSE_BUTTON_RIGHT, false, card.get_global_rect().get_center())
	await frames(1)
	var before: float = w.camera.view().turn
	slide(Vector2(200, 0), Vector2(500, 420))
	await frames(1)
	near(w.camera.view().turn, before, "the view stays when the button is up")
	close(w)

func test_no_piece_is_explained_while_the_view_turns() -> void:
	var w := open([IRON, DRG])
	await frames(2)
	var over := screen_of(w, Board.world(sq("d2")) + Vector3(0, 0.3, 0))
	button(w, MOUSE_BUTTON_RIGHT, true, Vector2(500, 420))
	slide(over - Vector2(500, 420), over)
	await frames(2)
	eq(w.pointed_cell(), v(999, 999), "nothing is pointed at")
	button(w, MOUSE_BUTTON_RIGHT, false, over)
	await frames(2)
	yes(w.board.squares.has(w.pointed_cell()), "afterwards the square under the mouse is")
	close(w)

func test_the_left_button_turns_the_view_beside_the_board_only() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	var beside := Vector2(250, 420)
	eq(w.board.squares.has(w.cell_under(beside)), false, "nothing is there")
	button(w, MOUSE_BUTTON_LEFT, true, beside)
	slide(Vector2(80, 0), beside + Vector2(80, 0))
	button(w, MOUSE_BUTTON_LEFT, false, beside + Vector2(80, 0))
	await frames(1)
	yes(w.camera.view().turn != 0.0, "beside the board it turns")
	w.camera.go_home(true)
	var on := screen_of(w, Board.world(sq("d4")))
	button(w, MOUSE_BUTTON_LEFT, true, on)
	slide(Vector2(80, 0), on + Vector2(80, 0))
	button(w, MOUSE_BUTTON_LEFT, false, on + Vector2(80, 0))
	await frames(1)
	yes(w.camera.is_home(), "on the board it does not")
	close(w)

func test_a_right_click_still_cancels_and_a_drag_does_not() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	w.click_cell(sq("d2"))
	await drag(w, MOUSE_BUTTON_RIGHT, Vector2(60, 0))
	yes(w.selected != 0, "still chosen after a drag")
	await drag(w, MOUSE_BUTTON_RIGHT, Vector2.ZERO)
	eq(w.selected, 0, "a click cancels")
	close(w)

func test_three_angles_by_key_and_by_button() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	var tilts := {}
	for i in 3:
		await press("camera_angle")
		tilts[w.camera.view().tilt] = true
	eq(tilts.size(), 3, "three angles")
	yes(w.camera.is_home(), "and the first one again")
	w.ui.camera_button().pressed.emit()
	yes(w.camera.view().tilt > 40.0, "the button does the same: from above")
	close(w)

func test_from_above_the_whole_board_lies_between_the_moves_and_the_cards() -> void:
	var w := open([IRON, DRG])
	var before := tree().root.size
	tree().root.size = Vector2i(1600, 900)
	await frames(2)
	var screen := tree().root.get_visible_rect().size
	for area in SHAPES:
		for side in 2:
			w.camera.frame(area)
			w.camera.look_from(side, true)
			w.camera.go_home(true)
			w.camera.next_angle()
			for c in [area.position, area.end, Vector2(area.position.x, area.end.y), Vector2(area.end.x, area.position.y)]:
				var at := screen_of(w, Vector3(c.x, 2, c.y))
				yes(at.x > 0.0 and at.x < screen.x and at.y > screen.y * 0.06 and at.y < w.ui.hand_top() + 4.0, "land %s, side %d: corner %s is at %s" % [area.size, side, c, at])
	tree().root.size = before
	close(w)

func test_every_square_can_be_clicked_from_every_angle() -> void:
	var w := open([IRON, DRG])
	set_up(w, GameState.blank([IRON, DRG]))
	await frames(1)
	var wrong: Array[String] = []
	for angle in 3:
		for turned in 6:
			for c in w.board.squares:
				if w.cell_under(screen_of(w, Board.world(c))) != c:
					wrong.append("angle %d, turned %d: %s" % [angle, turned, c])
			w.camera.turn(Vector2(240, 0))
			await frames(1)
		await press("camera_angle")
	eq(wrong, [] as Array[String], "every square")
	close(w)

func test_each_player_keeps_their_own_view() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	await drag(w, MOUSE_BUTTON_RIGHT, Vector2(120, 60))
	var mine: Dictionary = w.camera.view().duplicate()
	w.end_turn()
	w.ui.close_curtain()
	await frames(2)
	eq(w.viewer, 1, "Black plays")
	yes(w.camera.is_home(), "Black has not touched the camera")
	await drag(w, MOUSE_BUTTON_RIGHT, Vector2(-50, 0))
	w.end_turn()
	w.ui.close_curtain()
	await frames(2)
	eq(w.viewer, 0, "White again")
	eq(w.camera.view(), mine, "White finds the own view again")
	close(w)

func test_new_land_keeps_the_angle_the_player_chose() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	await drag(w, MOUSE_BUTTON_RIGHT, Vector2(120, 60))
	var before: Dictionary = w.camera.view().duplicate()
	w.camera.frame(Rect2(0, 0, 32, 16))
	near(w.camera.view().turn, before.turn, "same side")
	near(w.camera.view().tilt, before.tilt, "same height")
	near(middle(w).x, tree().root.get_visible_rect().size.x / 2.0, "the new board is in the middle")
	close(w)

func test_a_new_match_starts_at_home() -> void:
	var w := open([IRON, DRG])
	await frames(1)
	await drag(w, MOUSE_BUTTON_RIGHT, Vector2(120, 60))
	set_up(w, duel())
	yes(w.camera.is_home(), "at home")
	close(w)

func test_the_controls_page_and_the_button_tell_how_it_works() -> void:
	var w := open([IRON, DRG])
	var page: String = HelpPanel.PAGES.filter(func(p): return p[0] == "Controls")[0][1]
	for word in ["W", "Q", "R", "V", "Space", "middle button", "Wheel"]:
		yes("[b]%s" % word in page or word in page, "%s is explained" % word)
	yes("(V)" in w.ui.camera_button().tooltip_text, "the button names its key")
	close(w)
