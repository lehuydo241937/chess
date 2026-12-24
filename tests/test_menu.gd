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

func test_big_heroes_have_room_in_the_menu_scene() -> void:
	var m := open_menu()
	var taken := {}
	var big := 0
	for p: ChessPiece in m.get_node("Pieces").get_children():
		var u: UnitState = p.info
		eq(u.offsets.size(), GameData.shape(u.faction, u.base, u.role, u.side).size(), u.title() + " has its full size")
		big += int(u.offsets.size() > 1)
		for o in u.offsets:
			var c := Board.cell_at(p.global_transform * (Board.world(o) - Board.world(Vector2i.ZERO)))
			no(taken.has(c), "%s and %s share %s" % [u.title(), taken.get(c, ""), c])
			yes(c.x >= 0 and c.x < 8 and c.y >= 0 and c.y < 8, "%s stands on the board at %s" % [u.title(), c])
			taken[c] = u.title()
	eq(big, 9, "every faction shows some")
	close(m)
