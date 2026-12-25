## Which sounds and which music are asked for. Nothing can be heard here.
extends ViewCase

const LAYERS := ["menu", "iron_calm", "iron_battle", "eldritch_calm", "eldritch_battle", "dragon_calm", "dragon_battle", "aether_calm", "aether_battle", "danger"]

## What was heard while `what` happened.
func heard_in(what: Callable) -> Array:
	var out := []
	var note := func(sound: String): out.append(sound)
	Sound.heard.connect(note)
	what.call()
	Sound.heard.disconnect(note)
	return out

## The mouse comes to this place.
func point(at: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	tree().root.push_input(e, true)

func menu() -> MainMenu:
	Session.instant = true
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	return m

func all_of(c: Node, kind: String) -> Array:
	return c.find_children("*", kind, true, false).filter(func(b): return b.is_visible_in_tree())

func press(c: Node, text: String) -> void:
	for b: Button in c.find_children("*", "Button", true, false):
		if b.text == text and b.is_visible_in_tree():
			b.pressed.emit()
			return
	yes(false, "there is no button " + text)

# --- Files ----------------------------------------------------------------

func test_every_sound_exists() -> void:
	for n in Sound.NAMES:
		yes(ResourceLoader.exists("res://scr/audio/%s.wav" % n), n)
	for matter in Sound.MATTERS:
		for way in Sound.WAYS:
			for i in Sound.WAYS[way]:
				var s: AudioStream = load(Sound.press_file(matter, way, i))
				yes(s != null and s.get_length() < 0.6, "%s %s %d is short" % [matter, way, i])

func test_every_piece_and_ability_has_its_sounds() -> void:
	for who in ["chess", "iron", "eldritch", "dragon", "aether"]:
		for what in Sound.ACTS:
			if who + what != "chessshot":  # they only strike what they reach
				for i in Sound.ACTS[what]:
					yes(ResourceLoader.exists(Sound.act_file(who, what, i)), "%s %s %d" % [who, what, i])
	for skill in GameData.skills.keys() + Sound.OTHER:
		yes(ResourceLoader.exists(Sound.cast_file(skill)), skill)

func test_all_music_is_as_long() -> void:
	eq(Sound.LAYERS, LAYERS, "the menu, two layers for each faction, and danger")
	for n in LAYERS:
		var s: AudioStreamOggVorbis = load(Sound.music_file(n))
		near(s.get_length(), 96.0, n + ": 32 bars, or one would run away from the other")

# --- Buttons ---------------------------------------------------------------

func test_buttons_sound_like_what_they_do() -> void:
	var m := menu()
	eq(heard_in(press.bind(m, "Settings")), ["wood_tap"], "a button")
	eq(heard_in(press.bind(m, "Back")), ["wood_back"], "leaving is softer")
	m.open_setup()
	m.setup().config.time.drag_to(0.0)
	eq(heard_in(m.setup().config.time.drag_to.bind(0.5)), ["wood_notch"], "a stop on a line")
	eq([Look.way_of("Start"), Look.way_of("Find match"), Look.way_of("End turn")], ["heavy", "heavy", "heavy"], "what begins or ends something has weight")
	m.free()

func test_settings_can_be_heard() -> void:
	var m := menu()
	m._open_panel("settings")
	var b: CheckButton = all_of(m, "CheckButton")[1]
	eq(heard_in(func(): b.button_pressed = not b.button_pressed), ["wood_notch"], "a switch")
	b.button_pressed = not b.button_pressed
	var s: HSlider = all_of(m, "HSlider")[1]
	var was := s.value
	eq(heard_in(func(): s.value = 0.5), ["wood_notch"], "a line")
	s.value = was
	m.free()

func test_a_button_sounds_like_it_looks() -> void:
	for f in GameData.FACTIONS:
		var w := open([f, f])
		var key: String = Dress.SETS[f].key
		w.ui.open_pause()
		eq(heard_in(press.bind(w, "Settings"))[0], key + "_tap", "the pause of " + f)
		for page in ["settings", "help", "compendium"]:
			w.ui._open_page(page)
			var panel: PanelContainer = all_of(w.ui, "PanelContainer").filter(func(p): return p is SettingsPanel or p is HelpPanel or p is Compendium)[0]
			eq(panel.get_theme_stylebox("panel").texture, Dress.picture(f, "frame"), "%s: the frame of %s" % [f, page])
			var back: Button = all_of(panel, "Button").filter(func(b): return b.text == "Back")[0]
			eq(back.get_theme_stylebox("normal").texture, Dress.picture(f, "button"), "%s: the buttons of %s" % [f, page])
			eq(heard_in(func(): back.pressed.emit())[0], key + "_back", "%s: their sound" % f)
		close(w)

func test_the_page_of_a_faction_sounds_like_it() -> void:
	var m := menu()
	m.open_compendium()
	var book: Compendium = all_of(m, "PanelContainer").filter(func(p): return p is Compendium)[0]
	eq(heard_in(press.bind(m, "Cards")), ["wood_tap"], "for everyone")
	var steel: Button = all_of(book, "Button").filter(func(b): return Dress.of(b) == IRON)[0]
	eq(heard_in(func(): steel.pressed.emit()), ["iron_tap"], "the plate of steel at the side")
	eq(heard_in(press.bind(m, "Models")), ["iron_tap"], "its page")
	m.free()

# --- The mouse comes in -----------------------------------------------------

func test_the_mouse_is_heard_when_it_comes_in() -> void:
	var m := menu()
	await tree().process_frame
	var b: Array = all_of(m, "Button")
	point(Vector2(5, 5))
	eq(heard_in(func(): point(b[0].get_global_rect().get_center())), ["wood_touch"], "a button")
	eq(heard_in(func(): point(b[0].get_global_rect().get_center() + Vector2(4, 0))), [], "still the same one")
	eq(heard_in(func(): point(b[1].get_global_rect().get_center())), ["wood_touch"], "the next one")
	eq(heard_in(func(): b[2].mouse_entered.emit()), [], "a page that opens under a resting mouse")
	b[2].disabled = true
	eq(heard_in(func(): point(b[2].get_global_rect().get_center())), [], "one that does nothing")
	m.free()

func test_the_same_sound_does_not_come_twice() -> void:
	var last := -1
	for i in 30:
		var now := Sound.another("tap", 4)
		no(now == last, "another one than before")
		last = now

# --- Music -----------------------------------------------------------------

func test_the_menu_has_its_own_music() -> void:
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	eq(Sound.wanted, {"menu": 1.0}, "only that")
	m.free()

func test_a_match_sounds_like_the_players_faction() -> void:
	var w := open([IRON, DRG], [true, false])
	eq(Sound.wanted.get("dragon_calm"), 1.0, "Black plays, so the Dragons are heard")
	no(Sound.wanted.has("iron_calm"), "and not the enemy")
	close(w)

func test_two_people_hear_whoever_plays() -> void:
	var w := open([IRON, ELD])
	eq(Sound.wanted.get("iron_calm"), 1.0, "White")
	w.end_turn()
	eq(Sound.wanted.get("eldritch_calm"), 1.0, "Black")
	no(Sound.wanted.has("iron_calm"), "White is not heard any more")
	close(w)

func test_drums_come_with_the_fight_and_go() -> void:
	var w := open([IRON, IRON])
	eq(Sound.wanted.iron_battle, 0.0, "a quiet board")
	var s := duel()
	var a := s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(1, "Rook", sq("d7"))
	set_up(w, s)
	w.do({"t": "move", "id": a.id, "to": sq("d7")})
	yes(Sound.wanted.iron_battle > 0.3, "a blow: %s" % Sound.wanted.iron_battle)
	for i in 8:
		w.do({"t": "end"})
	yes(Sound.wanted.iron_battle < 0.2, "nobody fights any more: %s" % Sound.wanted.iron_battle)
	set_up(w, duel())
	eq(Sound.wanted.iron_battle, 0.0, "a new match begins quietly")
	close(w)

func test_a_king_in_danger_is_heard() -> void:
	var w := open([IRON, IRON])
	set_up(w, duel())
	eq(Sound.wanted.danger, 0.0, "safe")
	var s := duel()
	s.add_piece(1, "Rook", sq("a7"))
	set_up(w, s)
	eq(Sound.wanted.danger, 1.0, "a rook on his file")
	w.do({"t": "end"})
	eq(Sound.wanted.danger, 0.0, "Black sits there now, and his King is safe")
	close(w)

func test_the_music_steps_back_when_it_is_over() -> void:
	var w := open([IRON, IRON])
	var s := duel()
	s.add_piece(1, "Rook", sq("a7"))
	s.winner = 1
	set_up(w, s)
	eq(Sound.wanted, {"iron_calm": 0.35}, "so that the end is heard")
	close(w)

func test_heat_grows_with_blows_and_losses() -> void:
	var m := Mood.new()
	eq(m.battle(), 0.0, "nothing has happened")
	m.hear({"e": "move"})
	eq(m.battle(), 0.0, "a step is no fight")
	m.hear({"e": "damage"})
	var once := m.battle()
	m.hear({"e": "death"})
	yes(m.battle() > once and once > 0.0, "more and more")
	for i in 20:
		m.hear({"e": "damage"})
	eq(m.battle(), 1.0, "it cannot be more than all")
	for i in 20:
		m.hear({"e": "turn"})
	yes(m.battle() > 0.0 and m.battle() < 0.2, "losses are not forgotten: %s" % m.battle())

# --- Pieces ----------------------------------------------------------------

func test_a_chess_piece_is_heard() -> void:
	var w := open([IRON, ELD])
	var s := duel(IRON, ELD)
	var a := s.add_piece(0, "Rook", sq("d4"))
	s.add_piece(1, "Rook", sq("d7"))
	set_up(w, s)
	eq(heard_in(w.select.bind(a)), ["chess_select"], "it is picked")
	eq(heard_in(w.do.bind({"t": "move", "id": a.id, "to": sq("d5")})), ["chess_go", "chess_step"], "it goes")
	w.do({"t": "end"})
	w.do({"t": "end"})
	eq(heard_in(w.do.bind({"t": "move", "id": a.id, "to": sq("d7")})).slice(0, 3), ["chess_swing", "chess_hurt", "chess_death"], "it strikes a plain piece")
	close(w)

func test_heroes_sound_like_their_faction() -> void:
	for f in [IRON, ELD, DRG, AET]:
		var key: String = Dress.SETS[f].key
		var w := open([f, f])
		var s := duel(f, f)
		var gun := s.add_hero(0, "Rook", "Archer", sq("d4"))
		var foe := s.add_hero(1, "Rook", "Tanker", sq("d7"))
		foe.hp = 9
		set_up(w, s)
		eq(heard_in(w.select.bind(gun)), [key + "_select"], f + ": it is picked")
		var got := heard_in(w.do.bind({"t": "move", "id": gun.id, "to": sq("d7")}))
		eq(got.slice(0, 2), [key + "_shot", key + "_hurt"], f + ": it shoots, and the other is hit")
		close(w)

func test_creatures_can_be_heard_too() -> void:
	var w := open([ELD, IRON])
	var s := duel(ELD, IRON)
	var mother := s.add_hero(0, "Bishop", "Supporter", sq("d4"))
	set_up(w, s)
	var id: String = SkillRules.ids(mother)[0]
	var got := heard_in(w.do.bind({"t": "skill", "id": mother.id, "skill": id, "to": SkillRules.targets(s, mother, id)[0]}))
	eq(got.slice(0, 2), ["skill_" + id, "eldritch_appear"], "a Helling is born")
	close(w)

func test_an_ability_has_its_own_sound() -> void:
	var w := open([IRON, IRON])
	var s := duel()
	var u := s.add_hero(0, "Bishop", "Tanker", sq("d4"))
	set_up(w, s)
	eq(heard_in(w.do.bind({"t": "skill", "id": u.id, "skill": "fortify", "to": u.pos}))[0], "skill_fortify", "fortify")
	close(w)

func test_the_compendium_lets_them_be_heard() -> void:
	var m := menu()
	m.open_compendium()
	var book: Compendium = all_of(m, "PanelContainer").filter(func(p): return p is Compendium)[0]
	book.open(DRG, "Models")
	book.pick("Rook Archer")
	eq(heard_in(book.play.bind("attack")), ["dragon_shot"], "its attack")
	eq(heard_in(book.play.bind("skill")), ["skill_flame_line"], "its ability")
	eq(heard_in(book.play.bind("idle")), [], "it stands there")
	m.free()
