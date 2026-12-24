extends ViewCase

func open_menu() -> MainMenu:
	Session.instant = true
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	return m

func test_the_choices_reach_the_match() -> void:
	var m := open_menu()
	m.open_setup()
	m.choose_opponent(true)
	m.set_human_side(1)
	m.choose(1, ELD, "The Virus")
	m.choose(0, AET, "Scrap Evolution")
	m.choose_level(2)
	m.store_choices()
	eq(Session.factions, [AET, ELD], "factions")
	eq(Session.styles, ["Scrap Evolution", "The Virus"], "decks")
	eq(Session.computer, [true, false], "the computer plays White")
	eq(Session.level, 2, "level")
	close(m)

func test_one_button_leads_to_both_kinds_of_match() -> void:
	var m := open_menu()
	var names := m.find_children("*", "Button", true, false).map(func(b): return b.text)
	eq(names, ["Play", "Compendium", "How to play", "Settings", "Quit"], "the title")
	m.open_setup()
	names = m.find_children("*", "Button", true, false).filter(func(b): return not b.is_queued_for_deletion()).map(func(b): return b.text)
	yes("Computer" in names and "Second player" in names, "who to play against: %s" % [names])
	close(m)

func test_the_last_opponent_is_offered_again() -> void:
	Session.computer = [false, false]
	var m := open_menu()
	m.open_setup()
	m.store_choices()
	eq(Session.computer, [false, false], "a second player again")
	close(m)
	Session.computer = [true, false]
	m = open_menu()
	m.open_setup()
	m.store_choices()
	eq(Session.computer, [true, false], "the computer again, and as White")
	close(m)

func test_two_players_means_no_computer() -> void:
	var m := open_menu()
	m.open_setup()
	m.choose_opponent(false)
	m.store_choices()
	eq(Session.computer, [false, false], "nobody is a computer")
	close(m)

func test_changing_faction_offers_that_factions_decks() -> void:
	var m := open_menu()
	m.open_setup()
	m.choose_opponent(false)
	m.choose(0, DRG, "")
	yes(m.style_of(0) in GameData.styles(DRG), "a dragon deck: " + m.style_of(0))
	close(m)

func test_every_picture_and_model_the_game_asks_for_exists() -> void:
	var missing: Array[String] = []
	for faction in GameData.FACTIONS:
		for card in GameData.cards:
			if not ResourceLoader.exists(Look.card_art(card, faction)):
				missing.append(card)
		for base in GameData.pieces[faction]:
			for role in GameData.pieces[faction][base]:
				var h: Dictionary = GameData.pieces[faction][base][role]
				if not ResourceLoader.exists(h.model):
					missing.append(h.model)
				if not ResourceLoader.exists(Look.hero_art(faction, base, role)):
					missing.append("portrait " + h.name)
	for n in Sound.NAMES:
		if not ResourceLoader.exists("res://scr/audio/%s.wav" % n):
			missing.append("sound " + n)
	eq(missing, [] as Array[String], "nothing missing")

func test_the_title_stands_before_a_drawn_cover() -> void:
	var m := open_menu()
	eq(m.cover().shown(), "war", "all four factions first")
	eq(m.find_children("*", "Node3D", true, false).size(), 0, "nothing three-dimensional is loaded for it")
	var seen := [m.cover().shown()]
	for i in Cover.TITLE.size() - 1:
		m.cover().pass_time(Cover.HOLD + 0.1)
		seen.append(m.cover().shown())
	eq(seen, Cover.TITLE, "one after the other")
	m.cover().pass_time(Cover.HOLD + 0.1)
	eq(m.cover().shown(), "war", "and again from the start")
	close(m)

func test_the_setup_shows_the_cover_of_the_chosen_faction() -> void:
	Session.computer = [false, true]
	var m := open_menu()
	m.open_setup()
	for f in GameData.FACTIONS:
		m.choose(0, f, "")
		eq(m.cover().shown(), Cover.OF[f], f)
		m.cover().pass_time(Cover.HOLD * 3)
		eq(m.cover().shown(), Cover.OF[f], "and it stays")
	m.open_title()
	m.cover().pass_time(Cover.HOLD + 0.1)
	yes(m.cover().shown() in Cover.TITLE, "the title goes on")
	close(m)

func test_every_cover_fills_a_large_screen() -> void:
	for n in Cover.TITLE + Cover.OF.values():
		var t: Texture2D = load(Cover.path(n))
		yes(t != null and t.get_width() >= 2560 and absf(t.get_size().aspect() - 16.0 / 9.0) < 0.01, "%s: %s" % [n, t.get_size() if t != null else "missing"])

func test_the_name_on_the_title_is_drawn_too() -> void:
	var m := open_menu()
	var drawn := m.find_children("*", "TextureRect", true, false).filter(func(t): return t.texture != null and t.texture.resource_path == MainMenu.LOGO)
	eq(drawn.size(), 1, "the drawn name")
	if drawn.size() == 1:
		var room: Vector2 = drawn[0].get_combined_minimum_size()
		yes(room.x > 500.0 and absf(room.aspect() - drawn[0].texture.get_size().aspect()) < 0.02, "in its own shape: %s" % room)
	close(m)
