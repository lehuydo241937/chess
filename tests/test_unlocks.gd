## Factions are earned one after the other, and their covers with them.
extends ViewCase

func fresh(open_ones := [IRON]) -> void:
	Session.unlocked = open_ones.duplicate()

func open_menu() -> MainMenu:
	Session.instant = true
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	return m

## Plays the last move of a match: the side `winner` takes the King.
func finish(factions: Array, computer: Array, winner := 0) -> MatchMonitor:
	var w := open(factions, computer)
	var s := duel(factions[0], factions[1])
	var from := sq("h1") if winner == 0 else sq("a8")
	var rook := s.add_piece(winner, "Rook", from)
	s.turn = winner
	set_up(w, s)
	w.do({"t": "move", "id": rook.id, "to": s.king_of(1 - winner).pos})
	return w

# --- What a finished match opens -----------------------------------------

func test_each_faction_opens_the_next() -> void:
	fresh()
	eq(Session.finish_match([IRON]), [ELD], "Iron opens Eldritch")
	eq(Session.finish_match([IRON]), [], "only once")
	eq(Session.finish_match([ELD]), [DRG], "Eldritch opens Dragon")
	eq(Session.finish_match([DRG]), [AET], "Dragon opens Aether")
	eq(Session.finish_match([AET]), [], "nothing comes after Aether")
	eq(Session.unlocked, [IRON, ELD, DRG, AET], "all of them")

func test_two_people_open_one_step_at_a_time() -> void:
	fresh([IRON, ELD])
	eq(Session.finish_match([ELD, IRON]), [DRG], "Eldritch was open already")
	fresh()
	eq(Session.finish_match([IRON, IRON]), [ELD], "the same one twice counts once")

func test_a_match_that_was_won_counts() -> void:
	fresh()
	var w := finish([IRON, DRG], [false, true])
	eq(w.state.winner, 0, "White has won")
	eq(w.opened, [ELD], "opened by it")
	yes(Session.is_unlocked(ELD), "Eldritch can be played")
	no(Session.is_unlocked(AET), "what the computer plays opens nothing")
	close(w)

func test_a_match_that_was_lost_counts_too() -> void:
	fresh()
	var w := finish([DRG, IRON], [true, false])
	eq(w.state.winner, 0, "the computer has won")
	eq(w.opened, [ELD], "opened all the same")
	close(w)

func test_a_match_that_was_left_does_not_count() -> void:
	fresh()
	var w := open([IRON, DRG], [false, true])
	w.click_cell(sq("b1"))
	w.click_cell(sq("c3"))
	close(w)
	eq(Session.unlocked, [IRON], "still only Iron")

func test_what_is_unlocked_is_remembered() -> void:
	var file := "user://test_unlocks.cfg"
	fresh([IRON, ELD])
	Session.write(file)
	fresh()
	Session.read(file)
	eq(Session.unlocked, [IRON, ELD], "read again")
	var old := ConfigFile.new()  # from before there was anything to unlock, or spoilt
	old.set_value("settings", "speed", 1.0)
	old.save(file)
	fresh([IRON, ELD, DRG])
	Session.read(file)
	eq(Session.unlocked, [IRON], "Iron is always there")
	old.set_value("progress", "unlocked", ["Nonsense", DRG])
	old.save(file)
	Session.read(file)
	eq(Session.unlocked, [IRON, DRG], "and nothing that does not exist")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(file))

func test_the_end_of_the_match_shows_what_is_new() -> void:
	var v := UnlockView.new(ELD)
	var drawn := v.find_children("*", "TextureRect", true, false).map(func(t): return t.texture.resource_path)
	yes(Cover.path("eldritch") in drawn, "its cover: %s" % [drawn])
	yes(Dress.path(Dress.NONE, "unlock") in drawn, "an open padlock")
	var said := v.find_children("*", "Label", true, false).map(func(l): return l.text)
	yes(ELD in said, "its name: %s" % [said])
	v.free()

func test_tests_never_write_the_save_of_the_player() -> void:
	eq(Session.file, "", "detached by the runner before any test")
	var before := FileAccess.get_modified_time(Session.FILE) if FileAccess.file_exists(Session.FILE) else 0
	var text := FileAccess.get_file_as_string(Session.FILE)
	fresh()
	Session.instant = false  # as in the tests of the animations
	Session.finish_match([IRON])
	Session.save()
	Session.instant = true
	eq(FileAccess.get_file_as_string(Session.FILE), text, "the file is as it was")
	eq(FileAccess.get_modified_time(Session.FILE) if FileAccess.file_exists(Session.FILE) else 0, before, "and was not written again")

func test_another_match_in_the_same_scene_counts_again() -> void:
	fresh()
	var w := finish([IRON, DRG], [false, true])
	eq(w.opened, [ELD], "the first match")
	var s := duel(ELD, DRG)
	var rook := s.add_piece(0, "Rook", sq("h1"))
	set_up(w, s)
	eq(w.opened, [], "a new one has opened nothing yet")
	w.do({"t": "move", "id": rook.id, "to": sq("h8")})
	eq(w.opened, [DRG], "the second match")
	close(w)

# --- The setup -----------------------------------------------------------

func test_a_person_cannot_pick_a_locked_faction() -> void:
	fresh()
	Session.computer = [false, true]
	Session.factions = [IRON, DRG]
	var m := open_menu()
	m.open_setup()
	m.choose(0, ELD, "")
	eq(m.faction_of(0), IRON, "Eldritch is closed")
	m.choose(1, AET, "")
	eq(m.faction_of(1), AET, "the computer may play everything")
	yes("Iron Sovereignty" in m.lock_text(ELD), "how to open it: " + m.lock_text(ELD))
	yes("Eldritch Pact" in m.lock_text(DRG), "how to open it: " + m.lock_text(DRG))
	fresh([IRON, ELD])
	m.choose(0, ELD, "")
	eq(m.faction_of(0), ELD, "open")
	close(m)

func test_a_second_player_is_a_person_too() -> void:
	fresh([IRON, ELD])
	Session.computer = [false, true]
	Session.factions = [IRON, DRG]
	var m := open_menu()
	m.open_setup()
	m.choose_mode(MainMenu.LOCAL)
	yes(Session.is_unlocked(m.faction_of(1)), "gets one that is open: " + m.faction_of(1))
	yes(m.style_of(1) in GameData.styles(m.faction_of(1)), "with a deck of it")
	m.choose(1, AET, "")
	no(m.faction_of(1) == AET, "and cannot pick a closed one")
	close(m)

func test_changing_sides_takes_the_faction_along() -> void:
	fresh([IRON, ELD])
	Session.computer = [false, true]
	Session.factions = [ELD, DRG]
	Session.styles = ["The Virus", "Wings and Claws"]
	var m := open_menu()
	m.open_setup()
	m.set_human_side(1)
	eq([m.faction_of(0), m.faction_of(1)], [DRG, ELD], "the person keeps theirs")
	eq([m.style_of(0), m.style_of(1)], ["Wings and Claws", "The Virus"], "and the deck")
	m.set_human_side(1)
	eq(m.faction_of(1), ELD, "pressing it again changes nothing")
	close(m)

func test_choices_from_before_are_checked() -> void:
	fresh()
	Session.computer = [false, true]
	Session.factions = [AET, DRG]
	Session.styles = ["Scrap Evolution", "Wings and Claws"]
	var m := open_menu()
	m.open_setup()
	eq(m.faction_of(0), IRON, "the person starts with what is open")
	close(m)

# --- The covers ----------------------------------------------------------

func test_covers_come_with_their_factions() -> void:
	eq(Cover.choices([IRON]), ["iron"], "at first")
	eq(Cover.choices([IRON, ELD]), ["iron", "eldritch"], "one more")
	eq(Cover.choices([IRON, ELD, DRG, AET]), ["iron", "eldritch", "dragon", "aether", "war"], "the war of all four at the end")

func test_one_cover_stays_until_the_title_opens_again() -> void:
	fresh([IRON, ELD, DRG, AET])
	Session.computer = [false, true]
	var m := open_menu()
	var first := m.cover().shown()
	yes(first in Cover.choices(Session.unlocked), "one of them: " + first)
	m.open_setup()
	for f in GameData.FACTIONS:
		m.choose(0, f, "")
		eq(m.cover().shown(), first, "the setup leaves it alone")
	m.open_compendium()
	eq(m.cover().shown(), first, "so does the compendium")
	eq(m.find_children("*", "Cover", true, false).size(), 1, "one cover")
	close(m)

func test_every_return_to_the_title_draws_a_cover() -> void:
	fresh([IRON, ELD, DRG, AET])
	seed(7)
	var m := open_menu()
	var seen := {}
	var again := false
	for i in 60:
		var before := m.cover().shown()
		m.open_title()
		seen[m.cover().shown()] = true
		again = again or m.cover().shown() == before
	eq(seen.size(), 5, "all of them turn up: %s" % [seen.keys()])
	yes(again, "the same one may come twice in a row")
	fresh()
	for i in 10:
		m.open_title()
		eq(m.cover().shown(), "iron", "nothing that is still locked")
	close(m)
