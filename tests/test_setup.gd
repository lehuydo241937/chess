## The screen between "Play" and the match: one half for each player, the settings between them.
extends ViewCase

func open_setup(unlocked := GameData.FACTIONS, computer := [false, true]) -> SetupView:
	Session.instant = true
	Session.unlocked = unlocked.duplicate()
	Session.computer = computer
	Session.factions = [IRON, DRG]
	Session.styles = ["Technology Advancing", "Wings and Claws"]
	Session.level = 0
	Session.turn_time = 120
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	m.open_setup()
	return m.setup()

func press(v: SetupView, key: Key) -> void:
	var e := InputEventKey.new()
	e.keycode = key
	e.physical_keycode = key
	e.pressed = true
	v.take_key(e)

func shut(v: SetupView) -> void:
	v.menu.free()

func texts(c: Control) -> Array:
	return c.find_children("*", "Label", true, false).filter(func(l): return l.is_visible_in_tree()).map(func(l): return l.text)

# --- The halves ----------------------------------------------------------

func test_the_screen_is_split_down_the_middle() -> void:
	var v := open_setup()
	var full := v.size
	eq(v.halves.size(), 2, "one half each")
	eq([v.halves[0].position.x, v.halves[0].size], [0.0, Vector2(full.x / 2, full.y)], "left")
	eq([v.halves[1].position.x, v.halves[1].size], [full.x / 2, Vector2(full.x / 2, full.y)], "right")
	shut(v)

func test_four_logos_become_two_decks() -> void:
	var v := open_setup()
	var left: DeckHalf = v.halves[0]
	eq(left.shown(), GameData.FACTIONS, "the four logos")
	left.pick(ELD)
	eq(left.shown(), GameData.styles(ELD), "the two decks of the one that was picked")
	eq(v.halves[1].shown(), GameData.FACTIONS, "the other half goes its own way")
	left.pick("The Virus")
	eq([v.menu.faction_of(0), v.menu.style_of(0)], [ELD, "The Virus"], "chosen")
	eq(left.shown(), GameData.styles(ELD), "it can still be changed")
	left.turn_back()
	eq(left.shown(), GameData.FACTIONS, "the logos again")
	eq(v.menu.style_of(0), "The Virus", "and the deck stays")
	left.pick(ELD)
	eq(v.menu.style_of(0), "The Virus", "also when the same faction is picked again")
	shut(v)

func test_both_halves_work_the_same_way() -> void:
	var v := open_setup()
	var right: DeckHalf = v.halves[1]
	right.pick(AET)
	eq(right.shown(), GameData.styles(AET), "its decks")
	right.pick("Scrap Evolution")
	eq([v.menu.faction_of(1), v.menu.style_of(1)], [AET, "Scrap Evolution"], "chosen for the other side")
	shut(v)

func test_the_picture_is_the_one_of_the_deck() -> void:
	var v := open_setup()
	var left: DeckHalf = v.halves[0]
	eq(left.picture().texture.resource_path, Look.splash(IRON, "Technology Advancing"), "of the deck from last time")
	left.pick(AET)
	eq(left.picture().texture.resource_path, Look.splash(AET, GameData.styles(AET)[0]), "of the first deck")
	left.pick("Scrap Evolution")
	eq(left.picture().texture.resource_path, Look.splash(AET, "Scrap Evolution"), "of the second")
	eq([left.picture().flip_h, v.halves[1].picture().flip_h], [false, true], "the two look at each other")
	shut(v)

func test_every_deck_has_a_picture_of_its_own() -> void:
	var seen := {}
	for f in GameData.FACTIONS:
		for style in GameData.styles(f):
			var file := Look.splash(f, style)
			yes(ResourceLoader.exists(file), "%s: %s" % [style, file])
			yes(ResourceLoader.exists(Look.deck_art(f, style)), "%s has a small one: %s" % [style, Look.deck_art(f, style)])
			seen[file] = true
			if ResourceLoader.exists(file):
				var t: Texture2D = load(file)
				yes(t.get_height() >= 1600 and absf(t.get_size().aspect() - 8.0 / 9.0) < 0.01, "%s: %s" % [style, t.get_size()])
	eq(seen.size(), 8, "eight different ones")

func test_locked_logos_cannot_be_picked() -> void:
	var v := open_setup([IRON, ELD])
	var left: DeckHalf = v.halves[0]
	left.pick(DRG)
	eq(left.shown(), GameData.FACTIONS, "nothing happens")
	eq(v.menu.faction_of(0), IRON, "still the old one")
	var logo := left.option(DRG)
	yes(logo.disabled, "it cannot be pressed")
	yes(ELD in logo.tooltip_text, "and says what opens it: " + logo.tooltip_text)
	no(v.halves[1].option(AET).disabled, "the computer plays everything")
	v.menu.choose_mode(MainMenu.LOCAL)
	yes(v.halves[1].option(AET).disabled, "a second player does not")
	shut(v)

func test_a_half_that_loses_its_faction_shows_the_logos() -> void:
	var v := open_setup([IRON])
	v.halves[1].pick(AET)
	v.menu.choose_mode(MainMenu.LOCAL)
	eq(v.halves[1].shown(), GameData.FACTIONS, "the decks of Aether are gone")
	eq(v.menu.faction_of(1), IRON, "with a faction that is open")
	shut(v)

# --- The keys ------------------------------------------------------------

func test_each_half_has_its_keys() -> void:
	var v := open_setup()
	press(v, KEY_D)
	eq(v.menu.faction_of(0), ELD, "D: the next logo")
	eq(v.halves[0].shown(), GameData.FACTIONS, "without picking it")
	press(v, KEY_A)
	press(v, KEY_A)
	eq(v.menu.faction_of(0), AET, "A: back, and round")
	press(v, KEY_W)
	eq(v.halves[0].shown(), GameData.styles(AET), "W: its decks")
	press(v, KEY_D)
	eq(v.menu.style_of(0), GameData.styles(AET)[1], "D: the other deck")
	press(v, KEY_S)
	eq(v.halves[0].shown(), GameData.FACTIONS, "S: the logos again")
	eq(v.menu.faction_of(1), DRG, "none of it was for the right half")
	press(v, KEY_RIGHT)
	eq(v.menu.faction_of(1), AET, "arrows are")
	press(v, KEY_UP)
	press(v, KEY_LEFT)
	eq(v.menu.style_of(1), GameData.styles(AET)[1], "the same way")
	press(v, KEY_DOWN)
	eq(v.halves[1].shown(), GameData.FACTIONS, "and back")
	shut(v)

func test_the_keys_pass_over_what_is_locked() -> void:
	var v := open_setup([IRON, DRG])
	press(v, KEY_D)
	eq(v.menu.faction_of(0), DRG, "over Eldritch")
	press(v, KEY_D)
	eq(v.menu.faction_of(0), IRON, "over Aether")
	shut(v)

func test_the_guide_names_the_keys_that_work_now() -> void:
	var v := open_setup()
	for i in 2:
		var half: DeckHalf = v.halves[i]
		var keys: Array = [["A", "D", "W", "S"], ["←", "→", "↑", "↓"]][i]
		eq(half.guide.keys(), [keys[0], keys[1], keys[2]], "nothing to go back to yet")
		half.pick(IRON)
		eq(half.guide.keys(), [keys[0], keys[1], keys[3]], "nothing more to open")
		half.guide.use(keys[3])
		eq(half.shown(), GameData.FACTIONS, "it can be clicked too")
	shut(v)

func test_escape_leaves() -> void:
	var v := open_setup()
	var m := v.menu
	press(v, KEY_ESCAPE)
	eq(m.setup(), null, "back at the title")
	m.free()

# --- The settings between them -------------------------------------------

func test_the_settings_stand_on_the_line() -> void:
	var v := open_setup()
	await tree().process_frame
	var box := v.config.get_global_rect()
	near(box.get_center().x, v.size.x / 2, "in the middle")
	var c := v.config
	near(c.mode.get_global_rect().get_center().x, v.size.x / 2, "the modes too")
	eq(c.level.line_length(), c.time.line_length(), "both lines are as long")
	var left := [c.side, c.level, c.time].map(func(x): return x.global_position.x)
	eq(left, [left[0], left[0], left[0]], "one below the other")
	eq(c.level.size, c.time.size, "both lines take the same room")
	shut(v)

func test_nothing_moves_when_the_mode_changes() -> void:
	var v := open_setup()
	var c := v.config
	var before := []
	for i in [MainMenu.PVE, MainMenu.LOCAL, MainMenu.ONLINE, MainMenu.PVE]:
		c.mode.pick(i)
		await tree().process_frame
		await tree().process_frame
		var now := [c, c.mode, c.side, c.level, c.time, v.start_button(), v.back_button()].map(func(x): return x.get_global_rect())
		if before.is_empty():
			before = now
		eq(now, before, "%s: everything stays where it is" % c.mode.text())
		yes(v.start_button().is_visible_in_tree() and v.back_button().is_visible_in_tree(), "and nothing is missing")
	shut(v)

func test_the_switches_say_what_is_on() -> void:
	var v := open_setup()
	var c := v.config
	eq([c.mode.text(), c.side.text()], ["PVE", "White"], "against the computer, as White")
	c.mode.pick(MainMenu.LOCAL)
	eq(c.mode.text(), "Local PVP", "switched")
	v.menu.store_choices()
	eq(Session.computer, [false, false], "two people")
	c.mode.pick(MainMenu.PVE)
	c.side.press()
	eq([c.mode.text(), c.side.text()], ["PVE", "Black"], "and back, as Black")
	v.menu.store_choices()
	eq(Session.computer, [true, false], "the computer has White")
	shut(v)

func test_the_left_half_is_always_the_player() -> void:
	var v := open_setup()
	v.halves[0].pick(ELD)
	v.config.side.press()
	eq(v.menu.faction_of(1), ELD, "Black plays what the left half shows")
	eq(v.halves[0].picture().texture.resource_path, Look.splash(ELD, v.menu.style_of(1)), "and it still shows it")
	yes("You" in texts(v.halves[0]) and "Computer" in texts(v.halves[1]), "who is who: %s %s" % [texts(v.halves[0]), texts(v.halves[1])])
	yes("Black" in texts(v.halves[0]) and "White" in texts(v.halves[1]), "and which side")
	v.config.mode.pick(MainMenu.LOCAL)
	yes("Player 1" in texts(v.halves[0]) and "Player 2" in texts(v.halves[1]), "two people")
	v.halves[1].pick(AET)
	v.menu.store_choices()
	eq(Session.factions, [AET, ELD], "White is on the right")
	shut(v)

func test_the_buttons_on_the_lines_can_be_dragged() -> void:
	var v := open_setup()
	var c := v.config
	eq([c.level.text(), c.time.text()], ["Easy", "Standard"], "as it was")
	c.level.drag_to(1.0)
	eq(c.level.text(), "Hard", "all the way to the right")
	c.level.drag_to(0.45)
	eq(c.level.text(), "Normal", "the nearest stop counts")
	c.time.drag_to(1.0)
	v.menu.store_choices()
	eq([Session.level, Session.turn_time], [1, 0], "no limit is the longest")
	eq(c.time.text(), "Endless", "what lies behind it is for playing online")
	c.time.drag_to(0.0)
	v.menu.store_choices()
	eq(Session.turn_time, 60, "the shortest")
	shut(v)

func test_two_people_need_no_difficulty() -> void:
	var v := open_setup()
	var c := v.config
	c.mode.pick(MainMenu.LOCAL)
	c.level.drag_to(1.0)
	eq(c.level.text(), "Easy", "it does not move")
	yes(c.level.off, "and looks like it")
	c.mode.pick(MainMenu.PVE)
	c.level.drag_to(1.0)
	eq(c.level.text(), "Hard", "it does again")
	shut(v)

func test_a_wide_screen_cuts_the_picture_at_the_foot() -> void:
	var v := open_setup()
	var half: DeckHalf = v.halves[0]
	half.set_anchors_preset(Control.PRESET_TOP_LEFT)
	half.size = Vector2(1280, 1080)
	eq(half.picture().get_global_rect(), Rect2(0, 0, 1280, 1440), "as wide as the half, from the top on")
	half.size = Vector2(960, 1200)
	eq(half.picture().get_global_rect(), Rect2(0, 0, 960, 1200), "a high one is filled as well")
	shut(v)

func test_the_logos_turn_over_one_after_the_other() -> void:
	var v := open_setup()
	Session.instant = false
	var left: DeckHalf = v.halves[0]
	left.pick(ELD)
	yes(left.turning(), "it can be seen")
	eq(left.shown(), GameData.styles(ELD), "but nobody has to wait for it")
	left.pick("The Virus")
	no(left.turning(), "picking a deck ends it")
	eq(v.menu.style_of(0), "The Virus", "and counts")
	left.turn_back()
	await tree().create_timer(0.8).timeout
	no(left.turning(), "it ends by itself")
	yes(left.option(DRG).visible and left.option(DRG).scale == Vector2.ONE, "with the logos up")
	Session.instant = true
	shut(v)
