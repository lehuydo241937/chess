## Which sounds and which music are asked for. Nothing can be heard here.
extends ViewCase

const LAYERS := ["menu", "iron_calm", "iron_battle", "eldritch_calm", "eldritch_battle", "dragon_calm", "dragon_battle", "aether_calm", "aether_battle", "danger"]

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

func test_all_music_is_as_long() -> void:
	eq(Sound.LAYERS, LAYERS, "the menu, two layers for each faction, and danger")
	for n in LAYERS:
		var s: AudioStreamOggVorbis = load(Sound.music_file(n))
		near(s.get_length(), 96.0, n + ": 32 bars, or one would run away from the other")

# --- Buttons ---------------------------------------------------------------

func test_buttons_sound_like_what_they_do() -> void:
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	Session.instant = true
	tree().root.add_child(m)
	eq(Sound.matter, "wood", "a chess set")
	press(m, "Settings")
	eq(Sound.pressed, "tap", "a button")
	press(m, "Back")
	eq(Sound.pressed, "back", "leaving is softer")
	m.open_setup()
	m.setup().config.time.drag_to(0.0)
	m.setup().config.time.drag_to(0.5)
	eq(Sound.pressed, "notch", "a stop on a line")
	eq([Look.way_of("Start"), Look.way_of("Find match"), Look.way_of("End turn")], ["heavy", "heavy", "heavy"], "what begins or ends something has weight")
	m.free()

func test_the_same_sound_does_not_come_twice() -> void:
	var last := -1
	for i in 30:
		var now := Sound.another("tap")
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
	eq(Sound.matter, "dragon", "buttons too")
	eq(Sound.wanted.get("dragon_calm"), 1.0, "Black plays, so the Dragons are heard")
	no(Sound.wanted.has("iron_calm"), "and not the enemy")
	close(w)

func test_two_people_hear_whoever_plays() -> void:
	var w := open([IRON, ELD])
	eq(Sound.wanted.get("iron_calm"), 1.0, "White")
	w.end_turn()
	eq([Sound.wanted.get("eldritch_calm"), Sound.matter], [1.0, "eldritch"], "Black")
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
