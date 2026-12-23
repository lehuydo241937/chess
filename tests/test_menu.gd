extends ViewCase

func open_menu() -> MainMenu:
	Session.instant = true
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	return m

func test_the_choices_reach_the_match() -> void:
	var m := open_menu()
	m.open_setup(true)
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

func test_two_players_means_no_computer() -> void:
	var m := open_menu()
	m.open_setup(false)
	m.store_choices()
	eq(Session.computer, [false, false], "nobody is a computer")
	close(m)

func test_changing_faction_offers_that_factions_decks() -> void:
	var m := open_menu()
	m.open_setup(false)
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
