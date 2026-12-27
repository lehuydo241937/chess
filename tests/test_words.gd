## The texts of the game: they use one word for one thing, and what they say is what happens.
extends ViewCase

## Words the test players stumbled over, and what is said instead.
const BANNED := {
	"AP": "action", "action point": "action", "Bolts": "mana", "Slime eggs": "mana", "Spark bulbs": "mana", "adjacent": "next to", "beside it": "next to",
	"Lasting": "", "aura": "", "tier": "research", "Tier": "research", "capture": "kill", "Capturing": "kill", "ranks": "", "your plate": "your tag",
	"structure": "building", "(s)": "", "recharge": "ready", "gear": "items", "buff": "",
}

## Everything a player can read outside of a match: [where, text]
func all_texts() -> Array:
	var out: Array = []
	for f in [""] + GameData.FACTIONS:
		for c in GameData.cards:
			if GameData.cards[c].faction in ["", f]:
				out.append(["card %s %s" % [c, f], GameData.card_text(c, f)])
	for id in GameData.skills:
		for part in ["text", "text_many"]:
			out.append(["ability " + id, GameData.skills[id].get(part, "")])
	for f in GameData.decks:
		for style in GameData.decks[f]:
			out.append(["deck " + style, GameData.decks[f][style].text])
	for page in HelpPanel.PAGES:
		out.append(["help " + page[0], page[1]])
	for w in Glossary.WORDS:
		out.append(["word " + w.name, w.text])
	for t in HeroType.TYPES.values():
		out.append(["type " + t.name, t.text])
	for d in Compendium.TEXT.values() + [Compendium.COMMON]:
		for part in d.plan:
			out.append(["compendium " + part[0], part[1]])
		for key in ["land", "tip"]:
			out.append(["compendium " + key, d.get(key, "")])
	for f in Look.FACTIONS:
		out.append(["faction " + f, Look.FACTIONS[f].line])
	return out

func test_one_word_for_one_thing() -> void:
	var texts := all_texts()
	yes(texts.size() > 150, "all texts are looked at: %d" % texts.size())
	for t in texts:
		for word in BANNED:
			var r := RegEx.create_from_string(("\\b%s\\b" % word) if word != "(s)" else "\\(s\\)")
			no(r.search(t[1]) != null, "%s says \"%s\": %s" % [t[0], word, t[1]])

func test_every_card_has_a_text_for_every_faction_that_plays_it() -> void:
	for f in GameData.FACTIONS:
		for style in GameData.styles(f):
			for c in GameData.decks[f][style].cards:
				yes(GameData.card_text(c, f).length() > 5, "%s for %s" % [c, f])
	no(GameData.card_text("rite_supporter", ELD) == GameData.card_text("rite_supporter", IRON), "a rite tells what it makes here")
	yes("never moves" in GameData.card_text("rite_supporter", ELD), "an Eldritch Supporter takes root")
	yes("research" in GameData.card_text("dimension", IRON), "land tells what it is good for")

func test_words_are_explained_where_they_are_used() -> void:
	var found := Glossary.of_text(GameData.card_text("spore_sac", ELD)).map(func(w): return w.name)
	yes("Infection" in found, "infected: %s" % [found])
	yes("When attacked" in found, "and when a trap goes off")
	eq(Glossary.of_text("Draw 2 cards."), [], "nothing to explain")

# --- Numbers in the texts are the numbers in the rules -------------------

func test_words_say_what_the_rules_do() -> void:
	var s := duel(ELD, IRON)
	var one := helling(s, 0, sq("d4"))
	for n in [[1, 1], [2, 2], [3, 2], [4, 3], [5, 3], [6, 4]]:
		one.offsets = range(n[0]).map(func(i): return Vector2i(i, 0))
		eq(s.damage_of(one), n[1], "a flock of %d" % n[0])
	var text: String = Glossary.find("Flock").text
	for part in ["2 damage from 2", "3 from 4", "4 with 6"]:
		yes(part in text, part)
	eq([s.infection_limit(s.add_piece(1, "Pawn", sq("a7"))), s.infection_limit(s.add_hero(1, "Pawn", "Archer", sq("b7")))], [3, 5], "infection")
	yes("at 3" in Glossary.find("Infection").text and "at 5" in Glossary.find("Infection").text, "in words")
	eq(GameState.TIER_AT, [3, 7, 12], "research")
	yes("3, 7 and 12" in Glossary.find("Research").text, "in words")

func test_abilities_tell_when_they_are_ready_again() -> void:
	var s := duel(IRON, IRON)
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	eq(entry(s, u, "Fortify").skill.every, 2, "every 2 turns")
	eq(entry(s, s.add_hero(0, "Bishop", "Tanker", sq("f4")), "Fortify").skill.every, 1, "a Bishop is faster")

func test_scholars_read_their_own_numbers() -> void:
	var s := duel(IRON, IRON)
	yes("+3 research" in entry(s, s.add_hero(0, "Bishop", "Supporter", sq("c3")), "Research").text, "Medicine")
	yes("+2 research" in entry(s, s.add_hero(0, "Bishop", "Archer", sq("d3")), "Research").text, "Ballistics")
	yes("2 random" in entry(s, s.add_hero(0, "Bishop", "Fighter", sq("e3")), "Synthesize").text, "Warfare makes two")

func titles(s: GameState, u: UnitState) -> Array:
	var out: Array = []
	for part in Dossier.of(s, u, 0).sections:
		out.append_array(part.entries.map(func(e): return e.title))
	return out

func test_the_panel_starts_with_what_counts_now() -> void:
	var s := duel(IRON, IRON)
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	u.shield = 2
	eq(Dossier.of(s, u, 0).sections[0].name, "Right now", "first")

func test_new_pieces_say_that_they_have_to_wait() -> void:
	var s := duel(ELD, IRON)
	var h := s.spawn_helling(0, sq("d4"))
	yes("Just arrived" in titles(s, h), "a new Helling: %s" % [titles(s, h)])
	pass_turns(s, 2)
	no("Just arrived" in titles(s, h), "one turn later")
	go(s, "d4", "d5")
	yes("Its move is used" in titles(s, h), "now it has moved: %s" % [titles(s, h)])
	var p := s.add_piece(1, "Pawn", sq("a7"))
	s.infect(p, 3, 0)
	yes("Just arrived" in titles(s, p), "a new Thrall")

func test_castling_is_only_told_while_it_can_happen() -> void:
	var s := duel(IRON, IRON)
	var k := s.king_of(0)
	yes("castle" in entry(s, k, "Moves").text, "it may")
	k.has_moved = true
	no("castle" in entry(s, k, "Moves").text, "it has moved")

# --- What has just happened ----------------------------------------------

func last(w: MatchMonitor) -> Dictionary:
	return w.history[-1]

## The lines of the newest move as the player at the screen reads them.
func told(w: MatchMonitor) -> Array:
	w.ui.timeline.names = ["You", "Enemy"]
	w.ui.timeline.point_at(Vector2(-99, -99))
	w.ui.timeline.point_at(w.ui.timeline.place_of(9))
	return Array(w.ui.timeline.note().split("\n")).slice(0, -1)

func test_a_move_of_the_enemy_says_what_happened_to_your_pieces() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("d1"))
	s.add_piece(1, "Rook", sq("d6"))
	s.turn = 1
	set_up(w, s)
	w.do({"t": "move", "id": s.unit_at(sq("d6")).id, "to": sq("d1")})
	eq(told(w), ["Enemy: Rook attacks your Rook", "Your Rook dies"], "against the computer")
	w.ui.refresh()
	yes("Black: Rook attacks White Rook\nWhite Rook dies" in w.ui.timeline.note(), "between two people: " + w.ui.timeline.note())
	close(w)

func test_the_top_line_tells_who_died_and_who_was_hurt() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_hero(0, "Rook", "Archer", sq("d1"))
	s.add_hero(1, "Pawn", "Fighter", sq("d5"))
	s.add_piece(1, "Queen", sq("d6"))
	set_up(w, s)
	w.click_cell(sq("d1"))
	w.pick_skill("railgun")
	w.click_cell(sq("d5"))
	eq(last(w).text, "Rook Archer uses Railgun", "what was done")
	eq(told(w), ["You: Rook Archer uses Railgun", "Enemy Pawn Fighter -2 HP", "Enemy Queen dies"], "and what came of it")
	close(w)

func test_the_top_line_tells_who_took_the_hit() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("d1"))
	s.add_piece(1, "Queen", sq("d6"))
	s.add_hero(1, "Pawn", "Tanker", sq("e6"))
	set_up(w, s)
	w.click_cell(sq("d1"))
	w.click_cell(sq("d6"))
	eq(told(w), ["You: Rook attacks enemy Queen", "Enemy Pawn Tanker takes the hit", "Enemy Pawn Tanker -1 HP"], "the guard steps in")
	close(w)

func test_the_top_line_tells_when_a_trap_goes_off_and_a_piece_changes_sides() -> void:
	var w := open([IRON, ELD])
	var s := duel(IRON, ELD)
	s.add_piece(0, "Rook", sq("d1")).infection = 1
	s.add_hero(1, "Pawn", "Tanker", sq("d6")).slots = ["spore_sac"]
	set_up(w, s)
	w.click_cell(sq("d1"))
	w.click_cell(sq("d6"))
	eq(last(w).more, ["Trap: Spore Sac", "Rook changes sides, now 1 HP"], "both")
	close(w)

func test_the_top_line_tells_what_a_card_did() -> void:
	var w := open([DRG, IRON])
	var s := duel(DRG, IRON)
	s.add_piece(1, "Queen", sq("d6"))
	s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	s.players[0].hand = ["wyrmfire", "rite_tanker"]
	s.add_piece(0, "Pawn", sq("b2"))
	set_up(w, s)
	w.pick_card("wyrmfire")
	w.click_cell(sq("d6"))
	eq(told(w), ["You: Wyrmfire on enemy Queen", "Enemy Queen dies"], "a spell")
	w.pick_card("rite_tanker")
	w.click_cell(sq("b2"))
	eq(last(w).more, ["Pawn becomes Pawn Tanker"], "a rite")
	close(w)

func test_moves_of_the_computer_are_the_enemys() -> void:
	var w := open([IRON, DRG], [false, true])
	eq([w.ui.who(0), w.ui.who(1)], ["You", "Enemy"], "against the computer")
	close(w)
	w = open([IRON, DRG])
	eq([w.ui.who(0), w.ui.who(1)], ["White", "Black"], "two people")
	close(w)

func test_a_move_of_the_enemy_is_read_out_without_asking() -> void:
	var t := Timeline.new()
	tree().root.add_child(t)
	var e := {"side": 1, "turn": 2, "faction": DRG, "kind": "card", "art": "", "text": "Wyrmfire on Queen", "more": ["Queen dies"], "cells": []}
	t.reader = 0
	t.show_moves([e], true)
	yes("Queen dies" in t.note(), "it appears: " + t.note())
	t.pass_time(10.0)
	eq(t.note(), "", "and goes away")
	var mine := e.duplicate()
	mine.side = 0
	t.show_moves([e, mine], true)
	eq(t.note(), "", "one's own moves need no telling")
	t.free()

# --- Before the click ----------------------------------------------------

func test_the_mouse_tells_that_a_guard_will_step_in() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("d1"))
	s.add_piece(1, "Queen", sq("d6"))
	s.add_hero(1, "Pawn", "Tanker", sq("e6"))
	s.add_hero(1, "Pawn", "Fighter", sq("d8"))
	set_up(w, s)
	w.click_cell(sq("d1"))
	w.point_at_square(sq("d6"))
	eq(w.ui.hint_text(), "1 damage, Pawn Tanker takes the hit", "guarded")
	s.unit_at(sq("e6")).guard_ready = false
	w.point_at_square(sq("d5"))
	w.point_at_square(sq("d6"))
	eq(w.ui.hint_text(), "1 damage, dies", "not guarded any more")
	close(w)

func test_the_mouse_tells_what_is_left() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("d1"))
	s.add_hero(1, "Pawn", "Fighter", sq("d8"))
	set_up(w, s)
	w.click_cell(sq("d1"))
	w.point_at_square(sq("d8"))
	eq(w.ui.hint_text(), "1 damage, 3 HP left", "it lives")
	close(w)

func test_the_warning_names_who_threatens_the_king() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(1, "Bishop", sq("e5"))
	set_up(w, s)
	eq(w.ui.warning_text(), "The Bishop can kill your King!", "who")
	eq(marks(w, "threat"), "e5", "and where")
	eq(w.board.squares[sq("e5")].mark, "threat", "seen at once")
	s.add_piece(1, "Rook", sq("a5"))
	w.load_state(s)
	eq(w.ui.warning_text(), "2 pieces can kill your King!", "more than one")
	close(w)

func test_the_red_square_is_there_after_the_move_of_the_enemy() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var r := s.add_piece(1, "Rook", sq("a7"))
	s.turn = 1
	set_up(w, s)
	await w.do({"t": "move", "id": r.id, "to": sq("a5")})
	await w.do({"t": "end"})
	w.ui.close_curtain()
	eq(w.ui.warning_text(), "The Rook can kill your King!", "the warning")
	eq(marks(w, "threat"), "a5", "and the square")
	eq(w.board.squares[sq("a5")].mark, "threat", "nothing hides it")
	w.click_cell(sq("e1"))
	eq(marks(w, "threat"), "a5", "it stays while the board is read")
	close(w)

func test_a_long_message_stays_in_the_middle_and_above_the_cards() -> void:
	var w := open([IRON, DRG])
	w.ui.toast("Short.")
	w.ui.toast("Research: all your heroes now have +1 HP (not a King).")
	await tree().process_frame
	await tree().process_frame
	var box: Rect2 = w.ui._toast_box.get_global_rect()
	var screen: Rect2 = w.ui._root.get_global_rect()
	near(box.get_center().x, screen.get_center().x, "in the middle")
	yes(box.end.y <= screen.end.y - CardView.SIZE.y - 20.0, "over a raised card: %s of %s" % [box.end.y, screen.end.y])
	close(w)

func test_a_card_says_why_it_cannot_be_played() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.players[0].mana = 2
	s.add_piece(0, "Pawn", sq("d2"))
	s.add_piece(0, "Knight", sq("b1"))
	s.add_hero(0, "Pawn", "Fighter", sq("f4"))
	s.players[0].hand = ["war_cry", "haste", "mend", "rite_fighter", "spike_trap"]
	set_up(w, s)
	eq(w.card_problem("war_cry"), "Needs 3 mana, you have 2", "mana")
	s.players[0].mana = 3
	eq(w.card_problem("haste"), "No piece has moved yet", "haste")
	s.players[0].mana = 2
	eq(w.card_problem("mend"), "No piece is hurt", "mend")
	w.pick_card("rite_fighter")
	w.click_cell(sq("b1"))
	eq(w.ui._toast.text, "A Knight needs 3 mana, you have 2", "a dearer piece")
	eq(w.tool.get("card", ""), "rite_fighter", "and the card stays in the hand of the player")
	w.click_cell(sq("f4"))
	eq(w.ui._toast.text, "This piece is a hero already", "a hero")
	close(w)

func test_the_first_land_asks_nothing() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.players[0].hand = ["dimension", "dimension"]
	set_up(w, s)
	w.pick_card("dimension")
	eq(w.ui.section_choices(), [], "no window for a single choice")
	w.pick_card("dimension")
	eq(s.players[0].sections.size(), 1, "the second click plays it")
	w.pick_card("dimension")
	eq(w.ui.section_choices().size(), 3, "now there is a choice")
	yes("research" in w.ui.section_text("left"), "with what it brings: " + w.ui.section_text("left"))
	close(w)

func test_a_piece_that_can_act_again_stays_chosen() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	set_up(w, s)
	w.click_cell(sq("d4"))
	w.pick_skill("stim")
	eq(w.selected, u.id, "after its stim")
	close(w)

func test_a_chosen_ability_shows_only_real_targets() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_hero(0, "Rook", "Archer", sq("d1"))
	s.add_piece(0, "Pawn", sq("d3"))
	s.add_piece(1, "Queen", sq("d5"))
	set_up(w, s)
	w.click_cell(sq("d1"))
	w.ui.panel.point_at("Railgun")
	no("d3" in marks(w, "foe"), "never one's own pieces")
	w.pick_skill("railgun")
	w.ui.panel.point_at("Railgun")
	eq(marks(w, "foe"), "", "the range is gone")
	eq(marks(w, "skill"), "d5", "only what can be hit")
	close(w)

# --- The tags ------------------------------------------------------------

func test_mana_is_one_number_and_tells_the_next_turn() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.players[0].mana = 9
	s.players[0].max_mana = 6
	s.players[0].momentum = 2
	set_up(w, s)
	eq(w.ui.plate(0).mana_tip(), "Mana: 9\nPays for cards. Next turn: 9. That is 7 and 2 for lost pieces.\nWhat you do not use is lost.", "6 + 1 + 2")
	s.players[0].max_mana = 10
	s.players[0].momentum = 5
	w.ui.refresh()
	yes("Next turn: 12. You cannot hold more.\n" in w.ui.plate(0).mana_tip(), "never more than 12: " + w.ui.plate(0).mana_tip())
	close(w)

func test_every_sign_on_a_tag_has_its_own_words() -> void:
	for f in GameData.FACTIONS:
		var s := duel(f, f)
		var d := Standing.of(s, 0, true)
		for i in d.items:
			yes(i.get("tip", "") != "", "%s: %s" % [f, i])
	var s := duel(DRG, DRG)
	yes("your King" in Standing.of(s, 0, true).items[0].tip, "mine")
	yes("enemy King" in Standing.of(s, 1, false).items[0].tip, "not mine")
	var iron: Array = Standing.of(duel(IRON, IRON), 0, true).items.filter(func(i): return i.kind == "sign")
	no(iron[0].tip == iron[1].tip, "one goal, one text")

# --- The end -------------------------------------------------------------

func test_the_result_speaks_to_the_player() -> void:
	for won in [true, false]:
		var w := open([IRON, DRG], [false, true])
		var s := duel(IRON, DRG)
		s.winner = 0 if won else 1
		set_up(w, s)
		w.ui.show_result()
		eq(w.ui.result_text(), "Victory" if won else "Defeat", "against the computer")
		close(w)

# --- The board and the pause menu ----------------------------------------

func test_the_board_has_letters_and_numbers_for_its_reader() -> void:
	var w := open([IRON, DRG])
	eq(w.board.names_shown().size(), 16, "a to h and 1 to 8")
	eq(w.board.name_at(sq("c1")), "c", "White reads the letters on the first row")
	w.end_turn()
	w.ui.close_curtain()
	eq(w.board.name_at(sq("c8")), "c", "Black on the eighth")
	eq(w.board.name_at(sq("c1")), "", "and not on the first any more")
	close(w)

func test_the_compendium_can_be_opened_during_a_match() -> void:
	var w := open([IRON, DRG])
	w.ui.open_pause()
	yes("Compendium" in w.ui.dialog_choices(), "%s" % [w.ui.dialog_choices()])
	w.ui.press_choice("Compendium")
	yes(w.ui.is_blocking(), "it is open")
	close(w)

func test_a_rite_shows_a_price_for_every_piece() -> void:
	var v := CardView.new("rite_fighter", IRON)
	eq(v.prices(), {"Pawn": 2, "Knight": 3, "Bishop": 3, "Rook": 4, "Queen": 5, "King": 9}, "as the rules have it")
	v.free()

# --- Warnings and reasons that are true ----------------------------------

func test_the_king_warning_only_comes_when_he_could_really_die() -> void:
	var s := duel(DRG, IRON)
	var k := s.king_of(0)
	s.add_piece(1, "Rook", sq("a5"))
	eq(s.king_danger(0).size(), 1, "a bare King")
	k.shield = 1
	eq(s.king_danger(0), [], "his shield takes it")
	k.shield = 0
	k.form = "dragon"
	k.armor = 4
	eq(s.king_danger(0), [], "so do his scales")
	k.form = "normal"
	k.armor = 0
	var guard := s.add_hero(0, "Pawn", "Tanker", sq("b1"))
	eq(s.king_danger(0), [], "or his guard")
	s.add_piece(1, "Bishop", sq("e5"))
	eq(s.king_danger(0).size(), 2, "the guard only steps in once")
	guard.guard_ready = false
	eq(s.king_danger(0).size(), 2, "and not when he is spent")
	s.units.erase(guard.id)
	k.slots = ["counter_sigil"]
	s.units.erase(s.unit_at(sq("e5")).id)
	s.rebuild_grid()
	eq(s.king_danger(0), [], "a trap that stops the attack")

func test_a_megamech_is_not_in_danger_from_one_piece() -> void:
	var s := duel(AET, IRON)
	for role in ["Supporter", "Archer", "Tanker"]:
		s.add_hero(0, "Pawn", role, Vector2i(GameData.ROLES.find(role) + 2, 1))
	var k := s.king_of(0)
	yes(use(s, k, "assemble"), "it is built")
	s.add_piece(1, "Rook", sq("a5"))
	eq(s.king_danger(0), [], "nine HP against one damage")
	eq([Dossier.of(s, k, 0).hp, Dossier.of(s, k, 0).max_hp], [9, 9], "and the panel counts the parts")

func test_salvage_takes_only_what_it_pays_for() -> void:
	var s := duel(AET, IRON)
	var u := s.add_hero(0, "Pawn", "Supporter", sq("d4"))
	for c in ["c5", "d5", "e5", "c3", "d3"]:
		s.scrap[sq(c)] = 1
	s.players[0].mana = 4
	yes(use(s, u, "salvage"), "used")
	eq([s.players[0].mana, s.scrap.size()], [7, 2], "3 Scrap for 3 mana, the rest stays")
	pass_turns(s, 2)
	s.players[0].mana = 12
	no(use(s, u, "salvage"), "not with full mana")
	eq(entry(s, u, "Salvage").skill.why_not, "You cannot hold more than 12 mana", "the reason")

func test_the_megamech_says_what_is_missing() -> void:
	var s := duel(AET, IRON)
	var k := s.king_of(0)
	s.add_hero(0, "Pawn", "Archer", sq("d2"))
	eq(entry(s, k, "Assemble MegaMech").skill.why_not, "2 more classes of heroes needed", "one class")
	s.add_hero(0, "Pawn", "Fighter", sq("e2"))
	eq(entry(s, k, "Assemble MegaMech").skill.why_not, "1 more class of heroes needed", "two")
	s.add_hero(0, "Pawn", "Tanker", sq("f2"))
	s.add_piece(0, "Pawn", sq("b2"))
	eq(entry(s, k, "Assemble MegaMech").skill.why_not, "Other pieces are in the way: it needs 2x2 squares", "no room")

func test_pointing_at_missiles_shows_who_will_be_hit() -> void:
	var w := open([AET, IRON])
	var s := duel(AET, IRON)
	s.add_hero(0, "Pawn", "Archer", sq("d4"))
	for c in ["d5", "e5", "c6", "d8"]:
		s.add_piece(1, "Pawn", sq(c))
	set_up(w, s)
	w.click_cell(sq("d4"))
	w.ui.panel.point_at("Missile Pod")
	eq(marks(w, "foe"), "c6 d5 e5", "the three nearest")
	close(w)

func test_a_dash_does_not_promise_to_move_the_megamech() -> void:
	var s := duel(AET, IRON)
	yes("Fly" in entry(s, s.add_hero(0, "Pawn", "Fighter", sq("c2")), "Rocket Dash").text, "a hero flies")
	s.add_hero(0, "Pawn", "Archer", sq("d2"))
	s.add_hero(0, "Pawn", "Tanker", sq("e2"))
	use(s, s.king_of(0), "assemble")
	no("Fly" in entry(s, s.king_of(0), "Rocket Dash").text, "the MegaMech stays")

func test_the_wheel_over_the_panel_does_not_move_the_camera() -> void:
	var w := open([IRON, DRG])
	w.click_cell(sq("d1"))
	await tree().process_frame
	await tree().process_frame
	var before: float = w.camera._goal_zoom
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_WHEEL_DOWN
	e.pressed = true
	e.position = w.ui.panel.get_global_rect().get_center()
	e.global_position = e.position
	tree().root.push_input(e, true)
	near(w.camera._goal_zoom, before, "the camera stays")
	close(w)

func test_a_hatched_king_is_announced() -> void:
	for kind in [["wings", "Elder Dragon"], ["eye", "all your heroes +1 HP"]]:
		var w := open([DRG, IRON])
		var s := duel(DRG, IRON)
		var k := s.king_of(0)
		k.form = "egg"
		k.egg_kind = kind[0]
		k.timer = 1
		s.turn = 1
		set_up(w, s)
		await w.do({"t": "end"})
		yes(kind[1] in w.ui._toast.text, "%s: %s" % [kind[0], w.ui._toast.text])
		close(w)

func test_the_words_of_a_card_stand_beside_it() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.players[0].hand = ["aegis", "insight", "minefield", "mend", "war_banner", "insight", "insight", "minefield"]
	set_up(w, s)
	for i in [0, 2, 7]:
		w.ui.point_at_card(i)
		for k in 3:
			await tree().process_frame
		var box: Rect2 = w.ui.card_words_rect()
		var card := Rect2(w.ui.card_spot(i) - CardView.SIZE / 2.0, CardView.SIZE)
		no(box.intersects(card), "card %d is free: %s and %s" % [i, box, card])
		yes(w.ui._root.get_global_rect().encloses(box), "on the screen: %s" % box)
	yes("The 8 squares around" in w.ui.card_words(), "what is explained: " + w.ui.card_words())
	w.ui.point_at_card(1)
	eq(w.ui.card_words(), "", "a card without such words has no box")
	close(w)
