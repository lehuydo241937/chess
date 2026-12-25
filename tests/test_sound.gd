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

func test_every_button_has_its_sounds() -> void:
	for matter in Sound.MATTERS:
		for way in Sound.WAYS:
			var all: Array = Sound.versions("%s_%s" % [matter, way])
			yes(all.size() >= 3, "%s %s: %d versions" % [matter, way, all.size()])
			for file in all:
				var s: AudioStream = load(file)
				yes(s != null and s.get_length() < 0.6, file + " is short")

func test_every_piece_and_ability_has_its_sounds() -> void:
	for who in ["chess", "iron", "eldritch", "dragon", "aether"]:
		for what in Sound.ACTS:
			if who + what != "chessshot":  # they only strike what they reach
				yes(Sound.versions("%s_%s" % [who, what]).size() >= 2, "%s %s: more than one, it comes often" % [who, what])
	for skill in GameData.skills.keys() + Sound.OTHER:
		eq(Sound.versions("skill_" + skill).size(), 1, skill)

func test_every_side_has_its_sounds() -> void:
	for f in GameData.FACTIONS:
		for what in ["turn", "land", "win", "lose"]:
			eq(Sound.versions("%s_%s" % [Dress.SETS[f].key, what]).size(), 1, f + " " + what)

func test_nothing_is_left_of_the_computed_sounds() -> void:
	eq(Array(ResourceLoader.list_directory("res://scr/audio")).filter(func(n): return n.ends_with(".wav")), [], "all of them are in action and ui")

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

# --- What happens to them -----------------------------------------------------

## Everything that was heard has a file.
func all_exist(sounds: Array, why: String) -> void:
	for sound in sounds:
		yes(not Sound.versions(sound).is_empty(), "%s: %s" % [why, sound])

func test_what_happens_to_a_piece_sounds_like_the_piece() -> void:
	for f in [IRON, ELD, DRG, AET]:
		var key: String = Dress.SETS[f].key
		var w := open([f, f])
		var s := duel(f, f)
		var hero := s.add_hero(0, "Rook", "Tanker", sq("d4"))
		var plain := s.add_piece(0, "Rook", sq("f4"))
		set_up(w, s)
		for e in {"heal": "heal", "shield": "shield", "blocked": "block", "buff": "buff", "equip": "buff", "guard": "shield"}:
			var sound: String = {"heal": "heal", "shield": "shield", "blocked": "block", "buff": "buff", "equip": "buff", "guard": "shield"}[e]
			eq(heard_in(w._show_event.bind({"e": e, "id": hero.id, "n": 1})), [key + "_" + sound], f + " " + e)
			eq(heard_in(w._show_event.bind({"e": e, "id": plain.id, "n": 1})), ["chess_" + sound], "a plain piece: " + e)
		close(w)

func test_other_events_have_a_sound_of_their_own() -> void:
	var w := open([ELD, IRON])
	var s := duel(ELD, IRON)
	var u := s.add_hero(0, "Rook", "Tanker", sq("d4"))
	set_up(w, s)
	eq(heard_in(w._show_event.bind({"e": "infect", "id": u.id, "n": 1})), ["skill_infect"], "infected")
	eq(heard_in(w._show_event.bind({"e": "convert", "id": u.id, "side": 0})), ["skill_convert"], "it changes sides")
	eq(heard_in(w._show_event.bind({"e": "scrap_taken", "id": u.id, "n": 1})), ["skill_scrap_taken"], "Scrap is picked up")
	eq(heard_in(w._show_event.bind({"e": "part_lost", "id": u.id, "role": "Tanker"})), ["skill_part_lost"], "a part falls off")
	eq(heard_in(w._show_event.bind({"e": "tier", "side": 0, "tier": 1})), ["skill_tier"], "research")
	eq(heard_in(w._show_event.bind({"e": "evolve", "id": u.id})), ["eldritch_change"], "something new")
	eq(heard_in(w._show_event.bind({"e": "land", "side": 1, "section": "A", "cells": [sq("a1")], "level": 1})), ["iron_land"], "the land of the enemy")
	close(w)

func test_the_turn_is_called_by_whose_it_is() -> void:
	var w := open([IRON, DRG])
	set_up(w, duel(IRON, DRG))
	yes(heard_in(w.do.bind({"t": "end"})).has("dragon_turn"), "Black")
	yes(heard_in(w.do.bind({"t": "end"})).has("iron_turn"), "White")
	close(w)

func test_the_end_is_played_by_the_side_it_is_about() -> void:
	var w := open([IRON, DRG], [false, true])
	set_up(w, duel(IRON, DRG))
	Session.instant = false
	w.state.winner = 0
	eq(heard_in(w.ui.show_result), ["iron_win"], "you win")
	w.ui.close_dialog()
	w.state.winner = 1
	eq(heard_in(w.ui.show_result), ["iron_lose"], "you lose")
	w.ui.close_dialog()
	Session.instant = true
	close(w)

func test_a_transformation_is_played_by_the_faction() -> void:
	Session.scenes = true
	for who in [[IRON, "Pawn"], [ELD, "Pawn"], [ELD, "King"], [DRG, "Pawn"], [DRG, "Knight"], [DRG, "Rook"], [AET, "Pawn"]]:
		var key: String = Dress.SETS[who[0]].key
		var w := open([who[0], who[0]])
		for role in ["Supporter", "Archer", "Fighter", "Tanker"]:
			var s := duel(who[0], who[0])
			var u := s.add_piece(0, who[1], sq("d4"))
			var next := u.copy()
			next.form = "hero"
			next.role = role
			set_up(w, s)
			Session.instant = false
			Session.speed = 40.0
			for full in [true, false]:
				var got := []
				var note := func(sound: String): got.append(sound)
				Sound.heard.connect(note)
				await w.entrance.play(w.pieces[u.id], next, Color.WHITE)
				Sound.heard.disconnect(note)
				var name := "%s %s %s %s" % [who[0], who[1], role, "full" if full else "short"]
				all_exist(got, name)
				if full:
					yes(got.size() >= 5, "%s: %s" % [name, got])
					eq(got[-1], "%s_%s" % [key, role.to_lower()], name + ": in the end its class")
					eq(got.filter(func(n): return not n.begins_with(key + "_") and n != "skill_roar"), [], name + ": nobody else plays")
				else:
					eq(got, [key + "_change"], name)
			Session.instant = true
			Session.speed = 1.0
		close(w)

func test_parts_do_not_land_on_top_of_each_other() -> void:
	for f in [IRON, DRG, AET]:
		var w := open([f, f])
		var s := duel(f, f)
		var u := s.add_piece(0, "Rook", sq("d4"))
		var next := u.copy()
		next.form = "hero"
		next.role = "Tanker"
		set_up(w, s)
		Session.instant = false
		w.entrance.play(w.pieces[u.id], next, Color.WHITE)
		var strokes: Array = w.entrance.strokes()
		yes(strokes.size() >= 3, "%s: %s" % [f, strokes])
		for i in range(1, strokes.size()):
			yes(strokes[i] - strokes[i - 1] >= Entrance.APART, "%s: one can be told from the next: %s" % [f, strokes])
		w.entrance.skip()
		await tree().process_frame
		Session.instant = true
		close(w)

func test_the_table_has_its_sounds() -> void:
	for what in {"card": 3, "draw": 2, "warn": 1, "tick": 2}:
		eq(Sound.versions(what).size(), {"card": 3, "draw": 2, "warn": 1, "tick": 2}[what], what)

## All names of sounds in the code, wherever they are asked for.
func test_no_script_asks_for_a_sound_that_is_missing() -> void:
	var ask := RegEx.create_from_string("Sound\\.(play|cast|act|side|press)\\b(.*)")
	var name := RegEx.create_from_string("\"([a-z_]+)\"")
	var found := 0
	for dir in ["res://scripts/", "res://scripts/ui/", "res://scripts/view/"]:
		for f in DirAccess.get_files_at(dir):
			if not f.ends_with(".gd") or f == "sound.gd":
				continue
			for call in ask.search_all(FileAccess.get_file_as_string(dir + f)):
				for n in name.search_all(call.get_string(2)):
					var what := n.get_string(1)
					var there: bool = {"play": not Sound.versions(what).is_empty(), "cast": not Sound.versions("skill_" + what).is_empty(),
						"act": what in Sound.ACTS, "press": what in Sound.WAYS,
						"side": GameData.FACTIONS.all(func(k): return not Sound.versions("%s_%s" % [Dress.SETS[k].key, what]).is_empty())}[call.get_string(1)]
					yes(there, "%s asks for %s" % [f, what])
					found += 1
	yes(found > 40, "they were found: %d" % found)
