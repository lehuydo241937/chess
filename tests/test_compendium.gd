## The compendium, the rules and the choice of time in the menu.
extends ViewCase

func open_menu() -> MainMenu:
	Session.instant = true
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	return m

func words(n: Node) -> String:
	var out := ""
	for l in n.find_children("*", "Label", true, false):
		out += l.text + "\n"
	for l in n.find_children("*", "RichTextLabel", true, false):
		out += l.get_parsed_text() + "\n"
	return out

func test_the_menu_leads_to_the_compendium_and_back() -> void:
	var m := open_menu()
	var names := m.find_children("*", "Button", true, false).map(func(b): return b.text)
	yes("Compendium" in names, "a button: %s" % [names])
	m.open_compendium()
	var c: Compendium = m.find_children("*", "Compendium", true, false)[0]
	c.closed.emit()
	yes("Compendium" in m.find_children("*", "Button", true, false).filter(func(b): return not b.is_queued_for_deletion()).map(func(b): return b.text), "back at the title")
	close(m)

func test_every_faction_is_introduced() -> void:
	var c := Compendium.new()
	tree().root.add_child(c)
	for f in GameData.FACTIONS:
		c.open(f, "Introduction")
		var text := words(c)
		yes(f in text, f)
		yes(text.length() > 500, "%s has a story and a plan: %d letters" % [f, text.length()])
		for style in GameData.styles(f):
			yes(style in text, "the deck " + style)
	c.free()

func test_every_card_of_a_faction_can_be_read() -> void:
	var c := Compendium.new()
	tree().root.add_child(c)
	var seen := {}
	for f in [""] + GameData.FACTIONS:
		c.open(f, "Cards")
		for card in c.cards_shown():
			seen[card] = true
			if f != "":
				yes(GameData.cards[card].faction == f or GameData.cards[card].get("texts", {}).has(f), "%s belongs here" % card)
	eq(seen.size(), GameData.cards.size(), "all cards are somewhere")
	c.open(ELD, "Cards")
	yes("rite_archer" in c.cards_shown(), "a rite that differs for a faction stands with it")
	c.free()

func test_a_card_about_squares_shows_a_map() -> void:
	var c := Compendium.new()
	tree().root.add_child(c)
	c.open("", "Cards")
	c.pick("war_banner")
	eq(c.find_children("*", "AreaMap", true, false).size(), 1, "a map of who is helped")
	c.pick("insight")
	eq(c.find_children("*", "AreaMap", true, false).filter(func(m): return not m.is_queued_for_deletion()).size(), 0, "none where there is nothing to show")
	c.free()

## A hero in the book belongs to the reader: its attacks hit enemies.
func test_the_book_tells_of_your_own_heroes() -> void:
	var c := Compendium.new()
	tree().root.add_child(c)
	c.open("Eldritch Pact", "Models")
	c.pick("Rook Fighter")
	var said := Array(words(c).split("\n")).map(func(l): return l.strip_edges())
	yes("enemies" in said and not "your pieces" in said and not "its own side" in said, "Devour hits enemies: %s" % [said])
	c.open("Iron Sovereignty", "Models")
	c.pick("Rook Tanker")
	said = Array(words(c).split("\n")).map(func(l): return l.strip_edges())
	yes("your pieces" in said and not "its own side" in said, "Fortify helps your pieces: %s" % [said])
	c.free()

func test_every_hero_and_every_strange_thing_has_a_page() -> void:
	var c := Compendium.new()
	tree().root.add_child(c)
	for f in GameData.FACTIONS:
		c.open(f, "Models")
		var keys: Array = c.models_shown()
		yes(keys.size() >= 24, "%s: %d models" % [f, keys.size()])
		for k in keys:
			c.pick(k)
			yes(c.piece_shown() != null, "%s: %s stands there" % [f, k])
			yes(words(c).contains(c.piece_shown().info.title()), "%s: %s has a name" % [f, k])
	c.open("", "Models")
	eq(c.models_shown().size(), 6, "the six chess pieces")
	c.free()

func test_a_model_can_be_made_to_move() -> void:
	var c := Compendium.new()
	tree().root.add_child(c)
	c.open(DRG, "Models")
	c.pick(c.models_shown()[0])
	for move in ["attack", "skill", "idle"]:
		c.play(move)
		eq(String(Models.players(c.piece_shown())[0].current_animation), move, move)
	c.free()

func test_only_pieces_with_an_ability_can_show_one() -> void:
	var c := Compendium.new()
	tree().root.add_child(c)
	var offered := func(): return c.find_children("*", "Button", true, false).filter(func(b): return b.text == "Ability" and b.visible and not b.is_queued_for_deletion()).size()
	c.open("", "Models")
	eq(offered.call(), 0, "a plain Pawn has none")
	c.open(DRG, "Models")
	eq(offered.call(), 1, "a hero has one")
	c.pick("egg")
	eq(offered.call(), 0, "an egg has none")
	c.free()

func test_how_to_play_is_about_everyone() -> void:
	var p := HelpPanel.new()
	tree().root.add_child(p)
	var all := ""
	for i in HelpPanel.PAGES.size():
		p.show_page(i)
		all += words(p)
	for f in GameData.FACTIONS:
		no(f in all, "nothing about " + f)
	for word in ["Scholar", "Virus", "MegaMech", "Helling", "egg"]:
		no(word in all, "nothing about " + word)
	for word in ["3 actions", "Mana", "Supporter", "Archer", "Fighter", "Tanker", "Trap", "time"]:
		yes(word in all, "something about " + word)
	p.free()

func test_the_time_for_a_turn_is_chosen_before_the_match() -> void:
	var m := open_menu()
	var before: int = Session.turn_time
	m.open_setup()
	m.choose_time(60)
	m.store_choices()
	eq(Session.turn_time, 60, "one minute")
	m.choose_time(0)
	m.store_choices()
	eq(Session.turn_time, 0, "no clock")
	Session.turn_time = before
	close(m)
