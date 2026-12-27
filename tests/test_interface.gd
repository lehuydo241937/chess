## What is written and drawn around the board.
extends ViewCase

const NEAR := ["next to", "adjacent", "beside", "within", "next to", "in a line", "straight line", "any direction", "like a knight", "touching"]

func entries_of(d: Dictionary) -> Array:
	var out: Array = []
	for part in d.sections:
		out.append_array(part.entries)
	return out

func entry_named(d: Dictionary, title: String) -> Dictionary:
	for e in entries_of(d):
		if e.title == title:
			return e
	return {}

func section_names(d: Dictionary) -> Array:
	return d.sections.map(func(p): return p.name)

# --- What is known about a piece -----------------------------------------

func test_a_hero_is_described_in_parts() -> void:
	var s := duel()
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	u.items = ["war_banner"]
	u.shield = 2
	var d: Dictionary = Dossier.of(s, u, 0)
	eq(section_names(d), ["Right now", "Moves", "Ability", "Always on", "Carries"], "parts")
	eq(entry_named(d, "Fortify").skill.id, "fortify", "its ability can be used from here")
	yes("Bodyguard" in entries_of(d).map(func(e): return e.title), "its perk")
	yes("War Banner" in entries_of(d).map(func(e): return e.title), "its gear")
	eq(d.damage, s.damage_of(u), "damage")

func test_whatever_speaks_of_squares_comes_with_a_map() -> void:
	for faction in GameData.FACTIONS:
		var s := duel(faction, IRON)
		for base in GameData.pieces[faction]:
			for role in GameData.ROLES:
				var u := s.add_hero(0, base, role, sq("d4")) if base != "King" else s.king_of(0)
				if base == "King":
					u.form = "hero"
					u.role = role
				u.items = ["winged_boots", "war_banner"]
				for e in entries_of(Dossier.of(s, u, 0)):
					if NEAR.any(func(w): return w in e.text.to_lower()):
						no(e.map.is_empty(), "%s, %s: %s" % [u.title(), e.title, e.text])
				if base != "King":
					s.remove(u)

func test_every_piece_that_moves_has_a_map_of_its_moves() -> void:
	var s := duel()
	for base in ["Pawn", "Knight", "Bishop", "Rook", "Queen"]:
		var u := s.add_piece(0, base, sq("d4"))
		var e: Dictionary = Dossier.of(s, u, 0).sections[0].entries[0]
		no(e.map.cells.is_empty(), base)
		yes(e.text != "", base + " in words")
		s.remove(u)

func test_a_plain_piece_shows_which_heroes_it_can_become() -> void:
	var s := duel()
	var d: Dictionary = Dossier.of(s, s.add_piece(0, "Knight", sq("d4")), 0)
	eq(d.heroes.size(), 4, "one for each rite")
	yes(d.heroes.any(func(h): return h.role == "Fighter" and h.size == "2 squares"), "with the squares it will cover")
	eq(Dossier.of(s, s.add_hero(0, "Pawn", "Archer", sq("f4")), 0).heroes, [], "a hero is one already")

# --- What kind of hero it is ---------------------------------------------

func test_there_are_four_medals_one_for_each_class() -> void:
	var medals := GameData.ROLES.map(func(role): return HeroType.art(role))
	eq(medals.map(func(m): return m.get_file().get_basename()), ["support", "range", "melee", "tank"], "what they mean")
	for m in medals:
		yes(ResourceLoader.exists(m), m)
	eq(Array(DirAccess.get_files_at("res://scr/ui/skin/type")).filter(func(f): return f.ends_with(".png")).size(), 4, "and no others")

func test_every_hero_has_a_type_with_a_name() -> void:
	var seen := {}
	for f in GameData.FACTIONS:
		for base in GameData.rite_cost:
			for role in GameData.ROLES:
				var types := HeroType.of(f, base, role)
				yes(types.size() == (2 if f == IRON and base == "Bishop" else 1), "%s %s %s: %s" % [f, base, role, types])
				for t in types:
					seen[t] = true
					yes(HeroType.TYPES[t].name != "" and HeroType.TYPES[t].text != "", t)
	eq(seen.size(), HeroType.TYPES.size(), "every type is used")
	var names := HeroType.TYPES.values().map(func(t): return t.name)
	eq(names.filter(func(n): return names.count(n) > 1), [], "no name twice")

func test_the_class_says_how_a_hero_fights() -> void:
	var s := duel()
	var u := s.king_of(0)
	for f in GameData.FACTIONS:
		s.players[0].faction = f
		for base in GameData.rite_cost:
			for role in GameData.ROLES:
				u.base = base
				u.faction = f
				u.form = "hero"
				u.role = role
				var type: String = HeroType.of(f, base, role)[0]
				var what := "%s %s %s is a %s" % [f, base, role, type]
				eq(type in ["tower", "wall"], MoveFunctions.is_rooted(u), what)
				eq(role == "Archer", MoveFunctions.is_ranged(u), what)

func test_a_plain_piece_shows_the_types_it_can_become() -> void:
	var s := duel()
	var d: Dictionary = Dossier.of(s, s.add_piece(0, "Rook", sq("d4")), 0)
	eq(d.heroes.map(func(h): return HeroType.names(h.types)), ["Healer", "Rail-gunner", "Melee striker", "Shield guard"], "in words")
	eq(d.types, [], "it has none itself")
	eq(section_names(d), ["Moves"], "and nothing is said twice")
	var archer: Dictionary = d.heroes[1]
	eq([archer.hp, archer.damage], [4, 1], "HP and damage it will have")
	var u := s.add_hero(0, "Rook", "Archer", sq("g4"))
	eq([u.max_hp, s.damage_of(u)], [4, 1], "and really has")
	eq(HeroType.names(Dossier.of(s, s.add_hero(0, "Bishop", "Archer", sq("b6")), 0).types), "Rail-gunner, Scholar", "a hero has its own")

func test_a_king_shows_what_he_would_do_for_his_army() -> void:
	var p := PiecePanel.new()
	tree().root.add_child(p)
	var s := duel()
	p.show_piece(Dossier.of(s, s.king_of(0), 0), IRON, 0, true, "")
	for role in GameData.ROLES:
		yes(Dossier.GIFT[role] in p.text(), role)
	p.show_piece(Dossier.of(s, s.add_piece(0, "Rook", sq("d4")), 0), IRON, 0, true, "")
	no(Dossier.GIFT.Fighter in p.text(), "other pieces do not have it")
	p.free()

func test_the_numbers_of_a_hero_to_be_are_true() -> void:
	for f in GameData.FACTIONS:
		for base in GameData.rite_cost:
			for i in 4:
				var s := duel(f)
				s.players[0].tier = 3
				var u := s.king_of(0) if base == "King" else s.add_piece(0, base, sq("d4"))
				var told: Dictionary = Dossier.of(s, u, 0).heroes[i]
				s.make_hero(u, GameData.ROLES[i])
				var now := Dossier.of(s, u, 0)
				eq([told.hp, told.damage, told.size, told.types], [now.max_hp, now.damage, now.size, now.types], "%s %s %s" % [f, base, GameData.ROLES[i]])

func pictures(p: Control) -> Array:
	return p.find_children("*", "TextureRect", true, false).map(func(t): return t.texture.resource_path.get_file().get_basename())

func test_the_heroes_a_piece_can_become_are_told_in_signs() -> void:
	var p := PiecePanel.new()
	tree().root.add_child(p)
	var s := duel()
	p.show_piece(Dossier.of(s, s.add_piece(0, "Rook", sq("d4")), 0), IRON, 0, true, "")
	yes("Transformation" in p.text(), "the heading")
	for word in GameData.ROLES + ["Hero rite", "HP", "damage", "square"]:
		no(word in p.text(), "no word for it: " + word)
	yes("Rail-gunner\n4\n/\n1" in p.text(), "HP / damage: " + p.text())
	eq(pictures(p).filter(func(n): return n in ["hp", "damage", "1x1", "1x2", "2x1", "2x2"]), ["hp", "damage", "1x1", "hp", "damage", "1x2", "hp", "damage", "1x2", "hp", "damage", "2x2", "hp", "damage", "2x2"], "signs of the Rook and his four heroes")
	eq(pictures(p).filter(func(n): return n in ["support", "range", "melee", "tank"]), ["support", "range", "melee", "tank"], "medals")
	p.show_piece(Dossier.of(s, s.add_hero(0, "Rook", "Tanker", sq("g4")), 0), IRON, 0, true, "")
	eq(pictures(p).filter(func(n): return n in ["hp", "damage", "tank", "2x2"]), ["tank", "hp", "damage", "2x2"], "a hero has the same signs")
	p.free()

func test_whoever_cannot_attack_does_no_damage() -> void:
	var p := PiecePanel.new()
	tree().root.add_child(p)
	var s := duel(ELD)
	p.show_piece(Dossier.of(s, s.add_piece(0, "Pawn", sq("d4")), 0), ELD, 0, true, "")
	yes("Spawning tower\n3\n/\n0" in p.text(), p.text())
	p.free()

func test_every_size_has_a_sign() -> void:
	eq([[[0, 0]], [[0, 0], [0, 1]], [[0, 0], [0, -1]], [[0, 0], [1, 0]], [[0, 0], [1, 0], [0, -1], [1, -1]]].map(func(o): return GameData.size_name(o.map(func(c): return Vector2i(c[0], c[1])))),
		["1x1", "1x2", "1x2", "2x1", "2x2"], "squares wide x squares deep")
	eq(GameData.size_name([Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1)]), "", "a crooked flock has none")
	for f in GameData.FACTIONS:
		for base in GameData.rite_cost:
			for role in GameData.ROLES:
				yes(ResourceLoader.exists(Dress.path(Dress.NONE, GameData.size_name(GameData.shape(f, base, role, 0)))), "%s %s %s" % [f, base, role])
	var p := PiecePanel.new()
	tree().root.add_child(p)
	var s := duel(ELD)
	var u := helling(s, 0, sq("d4"))
	u.offsets = [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1)]
	p.show_piece(Dossier.of(s, u, 0), ELD, 0, true, "")
	yes("\n3\n" in p.text() and "1x1" in pictures(p), "it says 3 squares: " + p.text())
	p.free()

func test_the_medal_stands_left_of_the_name_of_the_type() -> void:
	var p := PiecePanel.new()
	p.theme = Dress.theme(IRON)
	tree().root.add_child(p)
	var s := duel()
	for u in [s.add_piece(0, "Bishop", sq("d4")), s.add_hero(0, "Pawn", "Archer", sq("f4"))]:
		p.show_piece(Dossier.of(s, u, 0), IRON, 0, true, "")
		for i in 3:
			await tree().process_frame
		var medals := p.find_children("*", "TextureRect", true, false).filter(func(t): return t.texture.resource_path == HeroType.art("Archer"))
		var words := p.find_children("*", "Label", true, false).filter(func(l): return l.text.begins_with("Rail-gunner"))
		eq([medals.size(), words.size()], [1, 1], u.title())
		if medals.size() == 1 and words.size() == 1:
			var a: Rect2 = medals[0].get_global_rect()
			var b: Rect2 = words[0].get_global_rect()
			yes(a.end.x <= b.position.x and a.end.x > b.position.x - 44.0 and absf(a.get_center().y - b.get_center().y) < 4.0, "%s: medal %s, name %s" % [u.title(), a, b])
		yes(p.size.x <= PiecePanel.WIDE + 0.5, "not wider than before: %s" % p.size.x)
	p.free()

func test_a_rite_card_wears_the_same_medal() -> void:
	for f in GameData.FACTIONS:
		for role in GameData.ROLES:
			var c := CardView.new("rite_" + role.to_lower(), f)
			var seen := c.find_children("*", "TextureRect", true, false).map(func(t): return t.texture.resource_path)
			yes(HeroType.art(role) in seen, "%s %s" % [f, role])
			c.free()

func test_numbers_that_are_shown_anyway_are_not_repeated() -> void:
	var s := duel()
	for base in ["Rook", "Queen"]:
		for e in entries_of(Dossier.of(s, s.add_hero(0, base, "Fighter", sq("d4" if base == "Rook" else "g6")), 0)):
			no("extra HP" in e.text or "Hits hard" in e.text, e.text)

func test_enemy_traps_are_left_out() -> void:
	var s := duel()
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	u.slots = ["minefield"]
	no(entry_named(Dossier.of(s, u, 0), "Minefield").is_empty(), "the owner reads it")
	yes(entry_named(Dossier.of(s, u, 1), "Minefield").is_empty(), "the enemy does not")

# --- The panel -----------------------------------------------------------

func test_pointing_at_an_ability_shows_its_squares_on_the_board() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_hero(0, "Pawn", "Tanker", sq("a4"))
	set_up(w, s)
	w.click_cell(sq("a4"))
	w.ui.panel.point_at("Fortify")
	eq(marks(w, "friend"), "a3 a5 b3 b4 b5", "the squares beside it, not those off the board")
	w.ui.panel.point_at("")
	eq(marks(w, "friend"), "", "gone again")
	close(w)

func test_pointing_at_the_moves_of_an_enemy_shows_where_it_can_go() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(1, "Knight", sq("a5"))
	s.add_piece(0, "Pawn", sq("b3"))
	set_up(w, s)
	w.click_cell(sq("a5"))
	w.ui.panel.point_at("Moves")
	eq(marks(w, "reach"), "b7 c4 c6", "free squares")
	eq(marks(w, "foe"), "b3", "what it threatens")
	close(w)

func test_an_ability_is_used_from_the_panel() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	w.ui.panel.press("Fortify")
	eq(u.shield, 0, "the first click shows it")
	w.ui.panel.press("Fortify")
	eq(u.shield, 2, "shield up")
	close(w)

func test_an_equipped_hero_is_read_without_scrolling() -> void:
	var p := PiecePanel.new()
	p.theme = Dress.theme(AET)
	tree().root.add_child(p)
	p.room = 770.0
	var s := duel(AET, DRG)
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	u.items = ["war_banner"]
	u.slots = ["counter_sigil"]
	p.show_piece(Dossier.of(s, u, 0), AET, 0, true, "")
	for i in 12:
		await tree().process_frame
	yes(p.hidden_part() <= 0.0, "nothing is below the edge: %s" % p.hidden_part())
	yes(p.size.y <= 770.5, "within its room: %s" % p.size.y)
	p.free()

func test_the_panel_never_leaves_the_screen() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Bishop", "Tanker", sq("d4"))
	u.items = ["war_banner", "winged_boots"]
	u.slots = ["minefield", "royal_switch"]
	u.shield = 1
	u.infection = 1
	set_up(w, s)
	w.click_cell(sq("d4"))
	await tree().process_frame
	await tree().process_frame
	var box: Rect2 = w.ui.panel.get_global_rect()
	yes(tree().root.get_visible_rect().encloses(box), "all of it can be seen: %s" % box)
	no(box.intersects(w.ui.end_button().get_global_rect()), "it leaves the End turn button free")
	close(w)

# --- Mana, decks and frames ----------------------------------------------

func test_mana_sits_on_the_rim_in_the_shape_of_the_faction() -> void:
	var w := open([IRON, ELD])
	var s := duel(IRON, ELD)
	s.players[0].mana = 3
	s.players[0].max_mana = 5
	set_up(w, s)
	eq(w.ui.plate(0).mana_shown(), [3, 5], "three of five are full")
	yes("iron/mana" in w.ui.plate(0).mana_picture(), "bolts: " + w.ui.plate(0).mana_picture())
	yes("eldritch/mana" in w.ui.plate(1).mana_picture(), "eggs: " + w.ui.plate(1).mana_picture())
	close(w)

func test_every_deck_shows_its_back_and_shrinks() -> void:
	var w := open([IRON, ELD])
	var before: int = w.state.players[0].deck.size()
	eq(w.ui.deck(0).count, before, "cards left")
	yes("iron/back" in w.ui.deck(0).picture(), "back: " + w.ui.deck(0).picture())
	yes("eldritch/back" in w.ui.deck(1).picture(), "the enemy's back: " + w.ui.deck(1).picture())
	w.state.players[0].deck.resize(4)
	w.ui.refresh()
	eq(w.ui.deck(0).count, 4, "fewer")
	yes(w.ui.deck(0).layers() < 5, "a thin pile")
	w.state.players[0].deck.clear()
	w.ui.refresh()
	eq(w.ui.deck(0).layers(), 0, "an empty place")
	close(w)

func test_the_whole_interface_wears_the_faction_of_whoever_looks_at_it() -> void:
	var w := open([IRON, ELD])
	eq(w.ui.faction(), IRON, "White")
	eq(w.ui.near_plate().side, 0, "their own plate is close to them")
	w.end_turn()
	w.ui.close_curtain()
	eq(w.ui.faction(), ELD, "Black")
	eq(w.ui.near_plate().side, 1, "plates change places")
	close(w)

func test_cards_wear_their_faction() -> void:
	for f in GameData.FACTIONS:
		var v := CardView.new("insight", f)
		yes(Dress.path(f, "card") == v.frame_picture(), "a common card in the deck of %s" % f)
		v.free()

func test_there_is_no_phrase_at_the_top() -> void:
	var w := open([IRON, DRG])
	await tree().process_frame
	var shown := w.ui.find_children("*", "Label", true, false).filter(func(l): return l.is_visible_in_tree() and l.get_global_rect().position.y < 140 and l.modulate.a > 0)
	eq(shown.map(func(l): return l.text).filter(func(t): return "to move" in t or "thinking" in t), [], "nothing about whose turn it is")
	close(w)

func test_parts_of_the_interface_do_not_cover_each_other() -> void:
	var w := open([IRON, DRG])
	var root := tree().root
	var before := root.size
	for shape in [Vector2i(1920, 1080), Vector2i(1600, 1000), Vector2i(2560, 1080)]:
		root.size = shape
		await tree().process_frame
		await tree().process_frame
		var screen := root.get_visible_rect()
		var parts: Array = [w.ui.timeline, w.ui.plate(0), w.ui.plate(1), w.ui.deck(0), w.ui.deck(1), w.ui.end_button()]
		for i in parts.size():
			var a: Rect2 = parts[i].get_global_rect()
			yes(screen.grow(1).encloses(a), "%s: part %d is on screen: %s" % [shape, i, a])
			for k in range(i + 1, parts.size()):
				no(a.intersects(parts[k].get_global_rect()), "%s: parts %d and %d: %s %s" % [shape, i, k, a, parts[k].get_global_rect()])
	root.size = before
	await tree().process_frame
	await tree().process_frame
	close(w)

# --- Frames --------------------------------------------------------------

func test_a_side_is_covered_by_an_odd_number_of_pieces() -> void:
	var b := SkinBox.new()
	for l in [10.0, 100.0, 333.0, 720.0]:
		eq(b._times(l, 100.0) % 2, 1, "%d long" % l)
	eq(b._times(100.0, 100.0), 1, "one fits")
	eq(b._times(300.0, 100.0), 3, "three fit")

func test_the_curtain_wears_the_colours_of_who_comes_next() -> void:
	var w := open([IRON, DRG])
	set_up(w, duel(IRON, DRG))
	w.ui.raise_curtain(1)
	var go: Button = w.ui.find_children("*", "Button", true, false).filter(func(b): return b.text == "Show my hand")[0]
	yes(go.get_theme_stylebox("normal") == Dress.theme(DRG).get_stylebox("normal", "Button"), "a Dragon button for the Dragon player")
	close(w)

# --- The mouse on the piece panel ----------------------------------------

func mouse(at: Vector2, down := false, button := MOUSE_BUTTON_NONE) -> void:
	var e: InputEventMouse = InputEventMouseMotion.new() if button == MOUSE_BUTTON_NONE else InputEventMouseButton.new()
	if e is InputEventMouseButton:
		e.button_index = button
		e.pressed = down
	e.position = at
	e.global_position = at
	tree().root.push_input(e, true)

func test_an_ability_can_be_clicked_with_the_mouse() -> void:
	var w := open([ELD, DRG])
	var s := duel(ELD, DRG)
	var pod := s.add_hero(0, "Pawn", "Supporter", sq("d4"))
	set_up(w, s)
	w.select(w.state.units[pod.id])
	await tree().process_frame
	await tree().process_frame
	var at := w.ui.panel.row_spot("Spawn Helling")
	mouse(at)
	mouse(at, true, MOUSE_BUTTON_LEFT)
	eq(w.tool.get("skill", ""), "spawn_helling", "the press picks it")
	mouse(at, false, MOUSE_BUTTON_LEFT)
	eq(w.tool.get("skill", ""), "spawn_helling", "and it stays picked")
	eq(w.selected, pod.id, "the board behind the panel has not heard the click")
	close(w)
