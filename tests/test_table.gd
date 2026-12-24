## What lies around the board: the tags of both players, hand, deck, pause.
extends ViewCase

func frames(n := 3) -> void:
	for i in n:
		await tree().process_frame

func items(s: GameState, side := 0) -> Array:
	return Standing.of(s, side).items

func signs(s: GameState, side := 0) -> Array:
	return items(s, side).filter(func(i): return i.kind == "sign")

func pips(s: GameState, side := 0) -> Array:
	return items(s, side).filter(func(i): return i.kind == "pip")

func lit(list: Array) -> int:
	return list.filter(func(i): return i.lit).size()

# --- What a faction is working on, in pictures ----------------------------

func test_iron_shows_research_as_a_way_to_three_rewards() -> void:
	var s := duel(IRON, DRG)
	eq(signs(s).size(), 3, "three tiers")
	eq(pips(s).size(), 12, "one pip for every point up to the last tier")
	eq(lit(items(s)), 0, "nothing yet")
	s.add_research(0, 5)
	eq(lit(signs(s)), 1, "the first tier is in")
	eq(lit(pips(s)), 5, "five points")
	s.add_research(0, 20)
	eq(lit(items(s)), 15, "all of it")

func test_eldritch_counts_its_brood_its_victims_and_its_returning_hosts() -> void:
	var s := duel(ELD, IRON)
	eq(signs(s).map(func(i): return i.count), [0, 0, 0], "nothing yet")
	eq(lit(signs(s)), 0, "all dim")
	s.spawn_helling(0, sq("c3"))
	s.spawn_helling(0, sq("f3"))
	s.add_piece(1, "Rook", sq("a7")).infection = 2
	s.players[0].respawns = [{"base": "Pawn", "role": "Fighter", "lives": 0, "turns": 2}]
	eq(signs(s).map(func(i): return i.count), [2, 1, 1], "brood, infected enemies, hosts on their way")
	eq(lit(signs(s)), 3, "all lit")

func test_dragon_shows_the_egg_growing_into_what_will_hatch() -> void:
	var s := duel(DRG, IRON)
	eq(lit(items(s)), 0, "no egg")
	var k := s.king_of(0)
	k.form = "egg"
	k.egg_kind = "wings"
	k.timer = 4
	eq(pips(s).size(), 6, "six turns")
	eq(lit(pips(s)), 2, "two are over")
	eq([signs(s)[0].lit, signs(s)[-1].lit], [true, false], "the egg is there, the dragon is not")
	yes("dragon.png" in signs(s)[-1].art, "what will hatch: " + signs(s)[-1].art)
	k.egg_kind = "eye"
	k.timer = 3
	eq(pips(s).size(), 3, "the eye is quicker")
	yes("dragoneye" in signs(s)[-1].art, "what will hatch: " + signs(s)[-1].art)
	k.egg_kind = "wings"
	s.hatch(k)
	yes(signs(s)[-1].lit, "it has hatched")
	eq(lit(pips(s)), 4, "now its scales are counted")
	k.armor = 1
	eq([lit(pips(s)), pips(s).size()], [1, 4], "one scale of four is left")

func test_aether_shows_which_crew_is_ready_for_the_megamech() -> void:
	var s := duel(AET, IRON)
	eq(signs(s).size(), 5, "four roles and the MegaMech")
	s.add_hero(0, "Pawn", "Tanker", sq("c3"))
	s.add_hero(0, "Pawn", "Archer", sq("f3"))
	eq(lit(signs(s)), 2, "two roles")
	no(signs(s)[-1].lit, "not enough for the MegaMech")
	s.add_hero(0, "Pawn", "Fighter", sq("b3"))
	yes(signs(s)[-1].lit, "three are enough")

func test_every_standing_can_be_read_in_words_too() -> void:
	for f in GameData.FACTIONS:
		var d: Dictionary = Standing.of(duel(f, IRON), 0)
		for i in d.items:
			yes(i.tip.length() > 20, "%s: %s" % [f, i.tip])
			if i.has("art"):
				yes(ResourceLoader.exists(i.art), i.art)

# --- The tag of a player --------------------------------------------------

func test_the_tag_has_no_words() -> void:
	var w := open([IRON, DRG], [false, true])
	for side in 2:
		for l: Label in w.ui.plate(side).find_children("*", "Label", true, false):
			eq(l.text, "", "side %d" % side)
	yes("Iron Sovereignty" in w.ui.plate(0).emblem_tip(), "the emblem tells who it is: " + w.ui.plate(0).emblem_tip())
	close(w)

func test_mana_lies_on_the_rim_from_the_first_moment() -> void:
	for f in GameData.FACTIONS:
		var w := open([f, IRON])
		for n in 4:
			await frames(1)
			for side in 2:
				var plate: SidePlate = w.ui.plate(side)
				var box := plate.get_global_rect()
				var edge: float = box.position.y if plate.near else box.end.y
				yes(absf(plate.rim_middle().y - edge) <= 8.0, "%s, side %d, frame %d: %s on %s" % [f, side, n, plate.rim_middle(), box])
				yes(absf(plate.rim_middle().x - box.get_center().x) <= 2.0, "%s, side %d: in the middle" % [f, side])
		close(w)

func test_whoever_waits_is_dimmed() -> void:
	var w := open([IRON, DRG])
	yes(w.ui.plate(0).modulate.v > w.ui.plate(1).modulate.v + 0.2, "White is playing")
	yes(w.ui.deck(0).modulate.v > w.ui.deck(1).modulate.v + 0.2, "and White's deck")
	yes(w.ui.plate(0).current and not w.ui.plate(1).current, "marked")
	w.end_turn()
	w.ui.close_curtain()
	yes(w.ui.plate(1).modulate.v > w.ui.plate(0).modulate.v + 0.2, "Black is playing")
	close(w)

func test_the_hand_is_dim_while_the_computer_plays() -> void:
	var w := open([IRON, DRG], [false, true])
	var lit_up: float = w.ui.hand_light()
	w.state.turn = 1
	w.ui.refresh()
	yes(w.ui.hand_light() < lit_up - 0.2, "%s, then %s" % [lit_up, w.ui.hand_light()])
	close(w)

# --- The hand leaves the board alone --------------------------------------

func test_the_hand_does_not_cover_the_players_own_pieces() -> void:
	var w := open([IRON, DRG])
	var root := tree().root
	var before := root.size
	for shape in [Vector2i(1920, 1080), Vector2i(1600, 1000), Vector2i(2560, 1080)]:
		root.size = shape
		await frames(2)
		for area in [Rect2(0, 0, 16, 16), Rect2(0, 0, 32, 16), Rect2(0, 0, 16, 32), Rect2(0, 0, 32, 32)]:
			for side in 2:
				w.camera.frame(area)
				w.camera.look_from(side, true)
				var near_edge: float = area.position.y if side == 0 else area.end.y
				var lowest := 0.0
				for x in [area.position.x, area.get_center().x, area.end.x]:
					lowest = maxf(lowest, w.camera.camera.unproject_position(Vector3(x, 2, near_edge)).y)
				var top: float = w.ui.hand_top()
				yes(lowest <= top, "%s, land %s, side %d: the front row ends at %d, the cards begin at %d" % [shape, area.size, side, lowest, top])
	root.size = before
	await frames(2)
	close(w)

# --- The deck -------------------------------------------------------------

func test_a_click_on_the_deck_shows_what_is_left_in_it() -> void:
	var w := open([IRON, DRG])
	w.ui.deck(0).press()
	yes(w.ui.deck_is_open(), "open")
	var want := {}
	for card in w.state.players[0].deck:
		want[card] = want.get(card, 0) + 1
	eq(w.ui.deck_shown(), want, "every card with its number")
	var types: Array = w.ui.deck_shown().keys().map(func(c): return Look.TYPE_NAME.keys().find(GameData.cards[c].type))
	var sorted := types.duplicate()
	sorted.sort()
	eq(types, sorted, "by type")
	yes(w.ui.deck_hint().contains("not the order") and w.ui.deck_hint().contains("type"), "a hint: " + w.ui.deck_hint())
	w.ui.close_dialog()
	no(w.ui.deck_is_open(), "closed")
	close(w)

func test_a_full_deck_fits_into_its_window() -> void:
	for f in GameData.FACTIONS:
		for style in GameData.styles(f):
			var cards: Array = GameData.deck_list(f, style)
			var v := DeckView.new(cards, f)
			tree().root.add_child(v)
			await frames(2)
			yes(v.size.x < 1500 and v.size.y < 1040, "%s, %s: %s" % [f, style, v.size])
			v.free()

func test_nobody_looks_into_the_other_deck() -> void:
	var w := open([IRON, DRG])
	w.ui.deck(1).press()
	no(w.ui.deck_is_open(), "stays closed")
	w.ui.deck(0).press()
	w.ui.raise_curtain(1)
	no(w.ui.deck_is_open(), "and is put away before the other player looks")
	close(w)

func test_the_clock_runs_on_while_the_deck_is_read() -> void:
	var w := open([IRON, DRG])
	Session.turn_time = 60
	w.load_state(w.state)
	w.ui.deck(0).press()
	w.tick(6.0)
	yes(w.time_left() < 0.95, "no free time: %s" % w.time_left())
	w.ui.close_dialog()
	w.ui.open_pause()
	var then: float = w.time_left()
	w.tick(6.0)
	eq(w.time_left(), then, "a real pause stops it")
	Session.turn_time = 0
	close(w)

# --- Pause ----------------------------------------------------------------

func test_only_the_pause_sign_is_left_in_the_corner() -> void:
	var w := open([IRON, DRG])
	var texts := w.ui.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree()).map(func(b): return b.text)
	no("Log" in texts or "Menu" in texts, "buttons: %s" % [texts])
	w.ui.pause_button().pressed.emit()
	yes(w.ui.is_blocking(), "paused")
	close(w)

func test_a_pause_lies_over_the_hand() -> void:
	var w := open([IRON, DRG])
	w.ui.point_at_card(1)
	w.ui.open_pause()
	yes(w.ui.dialog_height() > w.ui.hand_height(), "shade %d, cards %d" % [w.ui.dialog_height(), w.ui.hand_height()])
	w.ui.close_dialog()
	w.ui.raise_curtain(1)
	yes(w.ui.curtain_height() > w.ui.hand_height(), "so does the curtain")
	close(w)
