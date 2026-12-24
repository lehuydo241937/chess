extends ViewCase

func test_a_new_match_puts_every_piece_on_its_square() -> void:
	var w := open([IRON, DRG])
	eq(w.pieces.size(), 32, "pieces")
	eq(mismatches(w), "", "view and rules agree")
	close(w)

func test_a_square_and_its_place_in_the_world_convert_both_ways() -> void:
	for c in [v(0, 0), v(7, 3), v(-8, 7), v(12, -5)]:
		eq(Board.cell_at(Board.world(c) + Vector3(0.7, 0, -0.7)), c, "square %s" % c)

func test_clicking_a_piece_shows_its_moves_and_clicking_one_moves_it() -> void:
	var w := open([IRON, DRG])
	w.click_cell(sq("b1"))
	eq(marks(w, "move"), "a3 c3", "knight moves")
	w.click_cell(sq("c3"))
	eq(w.state.unit_at(sq("c3")).base, "Knight", "moved")
	eq(marks(w, "move"), "", "marks cleared")
	eq(mismatches(w), "", "view and rules agree")
	close(w)

func test_clicking_elsewhere_or_cancelling_drops_the_selection() -> void:
	var w := open([IRON, DRG])
	w.click_cell(sq("b1"))
	w.click_cell(sq("e5"))
	eq(w.selected, 0, "clicked an empty square")
	w.click_cell(sq("b1"))
	w.cancel()
	eq(w.selected, 0, "cancelled")
	eq(marks(w, "move"), "", "no marks")
	close(w)

func test_attack_squares_are_marked_apart_and_capture() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	var victim := s.add_piece(1, "Pawn", sq("d6"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	eq(marks(w, "attack"), "d6", "red square")
	w.click_cell(sq("d6"))
	no(w.pieces.has(victim.id), "captured piece is gone")
	eq(mismatches(w), "", "view and rules agree")
	close(w)

func test_the_enemys_pieces_can_be_read_but_not_moved() -> void:
	var w := open([IRON, DRG])
	w.click_cell(sq("b8"))
	eq(w.ui.unit_title(), "Knight", "shown in the panel")
	w.click_cell(sq("c6"))
	eq(w.state.unit_at(sq("c6")), null, "did not move")
	close(w)

func test_an_ability_waits_for_a_target() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	var gun := s.add_hero(0, "Pawn", "Archer", sq("d2"))
	s.add_hero(1, "Pawn", "Tanker", sq("d6"))
	set_up(w, s)
	w.click_cell(sq("d2"))
	w.pick_skill("railgun")
	eq(marks(w, "skill"), "d6", "target")
	w.click_cell(sq("d6"))
	eq(s.unit_at(sq("d6")).hp, 3, "hit for 2")
	yes(gun.cooldowns.has("railgun"), "recharging")
	close(w)

func test_an_ability_on_itself_goes_off_at_once() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	set_up(w, s)
	w.click_cell(sq("d2"))
	w.pick_skill("fortify")
	eq(u.shield, 2, "shield up")
	close(w)

func test_a_card_marks_who_it_can_be_played_on() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.add_piece(0, "Pawn", sq("d2"))
	s.players[0].hand = ["rite_fighter", "insight"]
	set_up(w, s)
	w.pick_card("rite_fighter")
	eq(marks(w, "card"), "a1 d2", "own pieces")
	w.click_cell(sq("d2"))
	eq(s.unit_at(sq("d2")).form, "hero", "transformed")
	eq(mismatches(w), "", "view and rules agree")
	close(w)

func test_a_card_without_a_target_needs_a_second_click() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.players[0].hand = ["blueprints"]
	set_up(w, s)
	w.pick_card("blueprints")
	eq(s.players[0].research, 0, "first click only picks it")
	w.pick_card("blueprints")
	eq(s.players[0].research, 3, "second click plays it")
	close(w)

func test_a_dimension_card_asks_which_land() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.players[0].hand = ["dimension", "dimension"]
	set_up(w, s)
	w.pick_card("dimension")
	eq(w.ui.section_choices(), [], "only the own half at first, so there is nothing to ask")
	w.pick_card("dimension")
	w.pick_card("dimension")
	eq(w.ui.section_choices(), ["left", "right", "back"], "then new boards")
	w.pick_section("left")
	eq(w.board.squares.size(), 128, "a second board appeared")
	eq(mismatches(w), "", "view and rules agree")
	close(w)

func test_the_view_follows_the_rules_through_random_matches() -> void:
	for pair in [[IRON, ELD], [DRG, AET], [ELD, AET]]:
		var w := open(pair, [false, false], 11)
		for side in 2:
			w.state.players[side].hand = ["dimension", "rite_tanker", "rite_archer", "rite_supporter", "rite_fighter"]
		var salt := 3
		for i in 150:
			var list := w.state.actions()
			salt = (salt * 1103515245 + 12345) & 0x7fffffff
			var act: Dictionary = list[(salt >> 8) % list.size()] if not list.is_empty() and i % 7 != 6 else {"t": "end"}
			w.do(act)
			var wrong := mismatches(w)
			if wrong != "":
				eq(wrong, "", "%s step %d %s" % [pair, i, act])
				break
			if w.state.winner != -1:
				break
		yes(w.state.turn_number > 1, "played on")
		close(w)

func test_the_computer_takes_its_turn_and_hands_back() -> void:
	var w := open([IRON, DRG], [false, true])
	w.end_turn()
	eq(w.state.turn, 1, "computer to move")
	w.click_cell(sq("b8"))
	eq(marks(w, "move"), "", "its pieces cannot be moved by hand")
	for i in 60:
		if w.state.turn == 0:
			break
		await tree().process_frame
	eq(w.state.turn, 0, "back to White")
	eq(w.viewer, 0, "White's hand stays on screen")
	eq(mismatches(w), "", "view and rules agree")
	close(w)

func test_two_players_get_a_curtain_before_the_hand_is_shown() -> void:
	var w := open([IRON, DRG])
	eq(w.ui.hand_shown(), w.state.players[0].hand, "White's hand")
	w.end_turn()
	yes(w.ui.curtain_is_up(), "curtain")
	eq(w.ui.hand_shown(), [], "no hand yet")
	w.ui.close_curtain()
	eq(w.ui.hand_shown(), w.state.players[1].hand, "Black's hand")
	close(w)

func test_an_enemy_trap_stays_secret() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	s.players[0].hand = ["spike_trap"]
	set_up(w, s)
	w.pick_card("spike_trap")
	w.click_cell(sq("d2"))
	yes("spike_trap" in u.slots, "set")
	var told: String = Chronicle.seen_by(w.history[-1], 1).text
	no("Spike" in told, "the timeline keeps quiet: " + told)
	w.click_cell(sq("d2"))
	yes("Spike Trap" in w.ui.unit_text(), "the owner sees it")
	w.end_turn()
	w.ui.close_curtain()
	w.click_cell(sq("d2"))
	no("Spike Trap" in w.ui.unit_text(), "the enemy does not")
	close(w)

func test_a_threatened_king_is_announced() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	set_up(w, s)
	eq(w.ui.warning_text(), "", "calm")
	s.add_piece(1, "Rook", sq("a8"))
	set_up(w, s)
	yes("King" in w.ui.warning_text(), "warning")
	close(w)

func test_taking_the_king_ends_the_match_on_screen() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.add_piece(0, "Rook", sq("h1"))
	set_up(w, s)
	w.click_cell(sq("h1"))
	w.click_cell(sq("h8"))
	yes("White" in w.ui.result_text(), "winner: " + w.ui.result_text())
	close(w)

func test_clicking_a_visible_head_picks_that_piece() -> void:
	var w := open([IRON, DRG])
	await tree().process_frame
	var wrong: Array[String] = []
	for side in 2:
		w.camera.look_from(side, true)
		for p: ChessPiece in w.pieces.values():
			if p.info.side == side:
				var at := w.camera.camera.unproject_position(p.global_position + Vector3(0, p.height - 0.12, 0))
				if w.cell_under(at) != p.info.pos:
					wrong.append("%s %s gave %s" % [p.info.base, p.info.pos, w.cell_under(at)])
	eq(wrong, [] as Array[String], "every piece can be picked by its head")
	close(w)

func test_clicking_an_empty_square_picks_that_square() -> void:
	var w := open([IRON, DRG])
	await tree().process_frame
	for c in [v(0, 3), v(4, 4), v(7, 5)]:
		eq(w.cell_under(w.camera.camera.unproject_position(Board.world(c))), c, "square %s" % c)
	close(w)

func test_every_square_of_a_megamech_can_be_hit() -> void:
	var w := open([IRON, AET])
	await tree().process_frame
	var s := duel(IRON, AET)
	var k := s.unit_at(sq("h8"))
	k.form = "megamech"
	k.parts = GameState.PART_ORDER.map(func(r): return {"role": r, "hp": 3, "max": 3, "trap": ""})
	k.pos = sq("d5")
	k.offsets = [v(0, 0), v(1, 0), v(0, 1), v(1, 1)]
	s.rebuild_grid()
	set_up(w, s)
	await tree().process_frame
	var front := w.camera.camera.unproject_position(Board.world(sq("d5")) + Vector3(0, 0.3, 0))
	eq(w.cell_under(front), sq("d5"), "front left foot")
	front = w.camera.camera.unproject_position(Board.world(sq("e5")) + Vector3(0, 0.3, 0))
	eq(w.cell_under(front), sq("e5"), "front right foot")
	close(w)

func test_the_air_beside_a_king_is_not_the_king() -> void:
	var w := open([IRON, DRG])
	await tree().process_frame
	var king: ChessPiece = w.pieces[w.state.king_of(0).id]
	var beside := king.global_position + Vector3(0, king.height - 0.3, 0) + w.camera.camera.global_basis.x * 0.5
	yes(w.cell_under(w.camera.camera.unproject_position(beside)) != king.info.pos, "a click past his head reaches what is behind")
	close(w)

func test_a_picked_card_gets_out_of_the_way() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.add_piece(0, "Pawn", sq("d2"))
	s.players[0].hand = ["rite_fighter", "insight", "mend"]
	set_up(w, s)
	w.ui.point_at_card(0)
	var low := w.ui.card_top(1)
	yes(w.ui.card_top(0) < low - 60, "pointing at a card lifts it")
	w.pick_card("rite_fighter")
	yes(w.ui.card_top(0) > low - 45, "once picked it sinks back: %d, others %d" % [w.ui.card_top(0), low])
	w.ui.point_at_card(1)
	yes(w.ui.card_top(1) > low - 45, "and other cards stay down while choosing")
	close(w)

func test_a_card_you_cannot_afford_is_dim_until_you_read_it() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.players[0].mana = 0
	s.players[0].hand = ["blueprints", "conscription"]
	set_up(w, s)
	yes(w.ui.card_is_dim(0), "dim in the hand")
	w.ui.point_at_card(0)
	no(w.ui.card_is_dim(0), "clear while pointed at")
	w.ui.point_at_card(1)
	yes(w.ui.card_is_dim(0), "dim again")
	close(w)

func test_a_card_stays_up_when_pointed_at_from_the_edge_of_the_screen() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.players[0].hand = ["insight", "mend", "insight"]
	set_up(w, s)
	await tree().process_frame
	var edge := w.ui.card_spot(1)
	for up in [14.0, 8.0, 2.0]:
		var at := Vector2(edge.x, tree().root.get_visible_rect().size.y - up)
		var seen: Array[int] = []
		for i in 6:
			var e := InputEventMouseMotion.new()
			e.position = at + Vector2(i % 2, 0)
			e.global_position = e.position
			tree().root.push_input(e, true)
			await tree().process_frame
			seen.append(w.ui.card_pointed_at())
		eq(seen, [1, 1, 1, 1, 1, 1] as Array[int], "%d px above the edge" % up)
	close(w)

func test_enlarged_boards_fill_the_screen_without_leaving_it() -> void:
	var w := open([IRON, DRG])
	var before := tree().root.size
	tree().root.size = Vector2i(1600, 900)
	await tree().process_frame
	var screen := tree().root.get_visible_rect()
	yes(absf(screen.size.aspect() - 16.0 / 9.0) < 0.01, "a wide window: %s" % screen.size)
	# Name, area of land, least share of the screen's width it should take.
	for shape in [["one board", Rect2(0, 0, 16, 16), 0.45], ["two side by side", Rect2(0, 0, 32, 16), 0.72], ["one behind", Rect2(0, 0, 16, 32), 0.3], ["four", Rect2(0, 0, 32, 32), 0.5]]:
		for side in 2:
			w.camera.frame(shape[1])
			w.camera.look_from(side, true)
			var a: Rect2 = shape[1]
			var left := INF
			var right := -INF
			for c in [a.position, a.end, Vector2(a.position.x, a.end.y), Vector2(a.end.x, a.position.y)]:
				var p := w.camera.camera.unproject_position(Vector3(c.x, 2, c.y))
				yes(screen.has_point(p), "%s, side %d: corner %s is on screen at %s" % [shape[0], side, c, p])
				left = minf(left, p.x)
				right = maxf(right, p.x)
			var share := (right - left) / screen.size.x
			yes(share >= shape[2], "%s, side %d takes %.2f of the width, wanted %.2f" % [shape[0], side, share, shape[2]])
	tree().root.size = before
	close(w)

func test_a_big_hero_is_sent_to_any_square_it_would_cover() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.add_piece(1, "Pawn", sq("e7"))
	set_up(w, s)
	w.click_cell(sq("e3"))
	eq(w.selected, r.id, "any of its squares selects it")
	eq(marks(w, "select"), "d3 d4 e3 e4", "all of them light up")
	yes("f4" in marks(w, "move") and "f3" in marks(w, "move"), "the squares it can cover are shown: " + marks(w, "move"))
	no("d4" in marks(w, "move").split(" "), "not its own")
	eq(marks(w, "attack"), "e7", "the enemy is marked, not the empty square beside it")
	w.click_cell(sq("h3"))
	eq(names(w.state.cells_of(w.state.units[r.id])), "g3 g4 h3 h4", "moved so that it covers the clicked square")
	eq(mismatches(w), "", "screen matches the rules")
	close(w)

func test_pointing_shows_where_a_big_hero_would_land() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.add_piece(0, "Bishop", sq("b2"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	w.point_at_square(sq("d7"))
	eq(marks(w, "hover"), "d6 d7 e6 e7", "the whole landing place")
	w.point_at_square(sq("a8"))
	eq(marks(w, "hover"), "", "gone when pointing elsewhere")
	w.click_cell(sq("b2"))
	w.point_at_square(sq("c3"))
	eq(marks(w, "hover"), "", "small pieces do not need it")
	close(w)

func test_cards_can_be_dropped_on_any_square_of_a_big_hero() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var r := s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.players[0].hand = ["iron_sword"]
	set_up(w, s)
	w.pick_card("iron_sword")
	yes("e3" in marks(w, "card") and "d4" in marks(w, "card"), "the whole hero lights up: " + marks(w, "card"))
	w.click_cell(sq("e3"))
	eq(w.state.units[r.id].items, ["iron_sword"], "equipped")
	close(w)

func test_a_big_model_stands_in_the_middle_of_its_squares() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	for u in [s.add_hero(0, "Rook", "Fighter", sq("c3")), s.add_hero(1, "Rook", "Tanker", sq("f6")), s.add_hero(0, "Knight", "Archer", sq("f3")), s.add_hero(1, "Knight", "Archer", sq("a6"))]:
		set_up(w, s)
		var p: ChessPiece = w.pieces[u.id]
		var want := Vector3.ZERO
		for c in s.cells_of(u):
			want += Board.world(c) / u.offsets.size()
		var box := AABB()
		for mesh: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false):
			if not mesh.is_queued_for_deletion():
				var b: AABB = mesh.global_transform * mesh.get_aabb()
				box = b if box.size == Vector3.ZERO else box.merge(b)
		var mid := box.get_center()
		yes(Vector2(mid.x - want.x, mid.z - want.z).length() < 0.6, "%s: middle %s, squares %s" % [u.title(), mid, want])
		var wide := 2.0 * (1 if u.base == "Knight" else 2)
		yes(box.size.x > wide * 0.72 and box.size.x < wide * 1.25, "%s fills its width: %.2f of %.0f" % [u.title(), box.size.x, wide])
		yes(box.size.z > 2.9 and box.size.z < 5.0, "%s fills its length: %.2f of 4" % [u.title(), box.size.z])
	close(w)

func test_a_dragon_without_room_is_drawn_small() -> void:
	var w := open([DRG, IRON])
	var s := duel(DRG, IRON)
	var k := s.king_of(0)
	k.form = "dragon"
	k.armor = 5
	set_up(w, s)
	var small: float = w.pieces[k.id].height
	s.grow(k, GameData.dragon_shape(0))
	set_up(w, s)
	yes(w.pieces[k.id].height > small * 1.4, "%.1f, then %.1f" % [small, w.pieces[k.id].height])
	close(w)

func test_the_panel_says_how_big_a_piece_is() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_hero(0, "Rook", "Fighter", sq("d4"))
	s.add_piece(0, "Knight", sq("g4"))
	s.add_piece(0, "Bishop", sq("a2"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	eq(w.ui.panel.data.size, "4 squares", "a rook hero")
	w.click_cell(sq("g4"))
	yes("Fighter\nfills 2 squares" in w.ui.unit_text(), "what a knight will need: " + w.ui.unit_text())
	w.click_cell(sq("a2"))
	no("squares" in w.ui.unit_text(), "nothing to say about a bishop: " + w.ui.unit_text())
	close(w)

func test_a_rite_without_room_says_why() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(0, "Bishop", sq("a2"))
	for c in ["c5", "e5", "c3", "e3"]:
		s.add_piece(1, "Pawn", sq(c))
	s.players[0].hand = ["rite_fighter"]
	set_up(w, s)
	w.pick_card("rite_fighter")
	no("d4" in marks(w, "card"), "the rook does not glow")
	w.click_cell(sq("d4"))
	eq(w.ui._toast.text, "No room: a Rook Fighter covers 4 squares", "the reason")
	eq(w.tool.get("card", ""), "rite_fighter", "the card stays picked")
	close(w)

func test_pointing_with_a_rite_shows_the_hero_and_its_squares() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(1, "Pawn", sq("d3"))
	s.players[0].hand = ["rite_archer", "rite_tanker"]
	set_up(w, s)
	w.pick_card("rite_archer")
	w.point_at_square(sq("d4"))
	eq(marks(w, "hover"), "d4 d5", "a Siege Cannon would grow forward, the pawn is in the way behind")
	yes("Siege Cannon" in w.ui._hint.text and "2 squares" in w.ui._hint.text, "the hint: " + w.ui._hint.text)
	w.pick_card("rite_tanker")
	w.point_at_square(sq("d4"))
	eq(marks(w, "hover").split(" ").size(), 4, "a Bunker Crawler takes four")
	w.point_at_square(sq("h1"))
	eq(marks(w, "hover"), "", "gone when pointing elsewhere")
	close(w)

# --- What the test players found -----------------------------------------

func figures(w: MatchMonitor) -> int:
	return w._pieces_node.get_children().reduce(func(n, side): return n + side.get_children().filter(func(p): return not p.is_queued_for_deletion()).size(), 0)

func test_a_piece_that_hatches_at_the_start_of_a_turn_is_drawn_once() -> void:
	var w := open([ELD, DRG])
	var s := duel(ELD, DRG)
	s.shape_land(0, "home")
	s.shape_land(0, "home")
	set_up(w, s)
	w.do({"t": "end"})
	w.do({"t": "end"})
	eq(w.state.units.size(), 3, "two Kings and a Helling")
	eq(figures(w), 3, "and as many figures")
	close(w)

func test_a_spawning_piece_only_lights_up_free_squares() -> void:
	var w := open([ELD, DRG])
	var s := duel(ELD, DRG)
	s.add_hero(0, "Pawn", "Supporter", sq("d4"))
	s.add_piece(0, "Knight", sq("e3"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	w.ui.panel.point_at("Spawn Helling")
	no("e3" in marks(w, "new"), "a square that is taken")
	yes("e4" in marks(w, "new"), "a free one")
	close(w)

func test_pointing_at_the_board_with_the_mouse_tells_what_would_happen() -> void:
	var w := open([IRON, DRG])
	var s := duel()
	s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(1, "Pawn", sq("d6"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	await tree().process_frame
	var e := InputEventMouseMotion.new()
	e.position = w.camera.camera.unproject_position(Board.world(sq("d6")) + Vector3(0, 0.1, 0))
	e.global_position = e.position
	tree().root.push_input(e, true)
	await tree().process_frame
	await tree().process_frame
	eq(Look.square_name(w._hover_cell), "d6", "the square under the mouse")
	close(w)
