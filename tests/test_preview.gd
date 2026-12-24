## What the screen promises before a click has to be what happens after it.
extends ViewCase

func aim(w: MatchMonitor, from: String, to: String) -> String:
	w.click_cell(sq(from))
	w.point_at_square(sq(to))
	return w.ui.hint_text()

func test_scales_are_not_hp() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var k := s.king_of(1)
	k.form = "egg"
	k.egg_kind = "wings"
	k.timer = 5
	k.armor = 2
	var f := s.add_hero(0, "Pawn", "Fighter", sq("g7"))
	f.next_bonus = 2
	set_up(w, s)
	eq(aim(w, "g7", "h8"), "4 damage, breaks the scales, it lives", "the promise")
	await w.do({"t": "move", "id": f.id, "to": sq("h8")})
	eq([w.state.king_of(1).armor, w.state.king_of(1).hp], [0, 1], "it lives")
	eq(w.history[-1].more, [Chronicle.OTHER + " Dragon Egg -2 scales"], "and so says the top line")
	close(w)

func test_some_scales_are_left() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.king_of(1).form = "dragon"
	s.king_of(1).armor = 4
	s.add_piece(0, "Rook", sq("h4"))
	set_up(w, s)
	eq(aim(w, "h4", "h8"), "1 damage, 3 scales left", "3 of 4")
	close(w)

func test_a_part_of_a_megamech_tells_what_is_left() -> void:
	var w := open([IRON, AET])
	var s := duel(IRON, AET)
	var k := s.king_of(1)
	k.form = "megamech"
	k.pos = sq("g7")
	k.offsets = [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]
	k.parts = ["Supporter", "Archer", "Fighter", "Tanker"].map(func(r): return {"role": r, "hp": 3, "max": 3, "trap": ""})
	s.rebuild_grid()
	var f := s.add_piece(0, "Rook", sq("g3"))
	set_up(w, s)
	var hint := aim(w, "g3", "g7")
	yes(hint.begins_with("1 damage, ") and hint.ends_with(" part: 2 HP left"), hint)
	w.cancel()
	w.state.units[f.id].next_bonus = 2
	hint = aim(w, "g3", "g7")
	yes(hint.begins_with("3 damage, destroys the ") and hint.ends_with(" part"), hint)
	close(w)

func test_damage_beyond_the_hp_is_not_counted() -> void:
	var s := duel(IRON, DRG)
	var f := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	var p := s.add_piece(1, "Pawn", sq("d5"))
	s.recording = true
	s.apply({"t": "move", "id": f.id, "to": sq("d5")})
	eq(s.events.filter(func(e): return e.e == "damage").map(func(e): return [e.id, e.n]), [[p.id, 1]], "a pawn has only 1 HP to lose")

func test_an_ability_tells_who_it_will_hit() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_hero(0, "Rook", "Archer", sq("d1"))
	s.add_hero(1, "Pawn", "Fighter", sq("d4"))
	s.add_piece(1, "Queen", sq("d5"))
	set_up(w, s)
	w.click_cell(sq("d1"))
	w.pick_skill("railgun")
	w.point_at_square(sq("d4"))
	eq(w.ui.hint_text(), "Railgun\nBlack Pawn Fighter -2 HP\nBlack Queen dies", "both")
	close(w)

func test_a_spell_tells_what_it_will_do() -> void:
	var w := open([DRG, IRON], [false, true])
	var s := duel(DRG, IRON)
	s.add_piece(1, "Queen", sq("d6"))
	s.players[0].hand = ["wyrmfire"]
	set_up(w, s)
	w.pick_card("wyrmfire")
	w.point_at_square(sq("d6"))
	eq(w.ui.hint_text(), "3 mana\nEnemy Queen dies", "the price and the result")
	close(w)

func test_a_preview_changes_nothing_and_keeps_traps_secret() -> void:
	var w := open([IRON, AET])
	var s := duel(IRON, AET)
	s.add_piece(0, "Rook", sq("d1"))
	var t := s.add_hero(1, "Pawn", "Fighter", sq("d5"))
	t.slots = ["emp"]
	set_up(w, s)
	var dice := s.rng_state
	eq(aim(w, "d1", "d5"), "1 damage, 3 HP left", "no word of the trap")
	eq([s.rng_state, t.hp, t.slots, s.events.size()], [dice, 4, ["emp"], 0], "nothing has happened")
	close(w)

func test_a_move_that_exposes_the_king_says_so() -> void:
	var w := open([IRON, DRG], [false, true])
	var s := duel(IRON, DRG)
	s.add_piece(1, "Rook", sq("a6"))
	s.add_piece(0, "Rook", sq("a3"))
	set_up(w, s)
	eq(aim(w, "a3", "d3"), "The Rook can kill your King then!", "before it is too late")
	eq(aim(w, "a1", "b1"), "", "a safe move needs no words")
	s.units.erase(s.unit_at(sq("a3")).id)
	s.rebuild_grid()
	set_up(w, s)
	eq(aim(w, "a1", "b1"), "Your King is safe then.", "and a way out is shown")
	close(w)

func test_a_label_does_not_outlive_its_move() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("d1"))
	s.add_piece(1, "Pawn", sq("d5"))
	set_up(w, s)
	eq(aim(w, "d1", "d5"), "1 damage, dies", "before")
	w.click_cell(sq("d5"))
	eq(w.ui.hint_text(), "", "after")
	close(w)

func test_the_last_words_are_for_people() -> void:
	var w := open([IRON, DRG], [false, true])
	var s := duel(IRON, DRG)
	s.add_piece(0, "Rook", sq("h4"))
	set_up(w, s)
	w.click_cell(sq("h4"))
	w.click_cell(sq("h8"))
	eq(w.ui.ending_text(), "The enemy King died on turn 1.\nRook attacks enemy King.", "how it ended")
	close(w)

func test_the_panel_of_an_enemy_speaks_from_your_side() -> void:
	var s := duel(IRON, IRON)
	var foe := s.add_hero(1, "Pawn", "Tanker", sq("d4"))
	var own := s.add_hero(0, "Pawn", "Tanker", sq("g4"))
	var text := func(u: UnitState) -> String: return Dossier.of(s, u, 0).sections.filter(func(x): return x.name == "Ability")[0].entries[0].text
	yes("your pieces" in text.call(own), text.call(own))
	no("your" in text.call(foe), text.call(foe))
	eq(AreaMap.legend(Reach.of_skill(own, "fortify")).map(func(l): return l[1]), ["your pieces"], "own")
	eq(AreaMap.legend(Reach.of_skill(foe, "fortify"), false, true).map(func(l): return l[1]), ["its own side"], "enemy")
	var gun := s.add_hero(1, "Rook", "Archer", sq("d8"))
	eq(AreaMap.legend(Reach.of_skill(gun, "railgun"), false, true).map(func(l): return l[1]), ["your pieces"], "whom it hits")

func test_research_is_not_called_a_move() -> void:
	var s := duel(IRON, DRG)
	var b := s.add_hero(0, "Bishop", "Supporter", sq("d4"))
	yes(use(s, b, "research"), "done")
	var now: Array = Dossier.of(s, b, 0).sections[0].entries.map(func(e): return e.title)
	eq(now, ["Its move is used"], "in the panel")
	eq(entry(s, b, "Synthesize").skill.why_not, "Its move is used", "and as a reason")

func test_a_plain_piece_with_an_item_is_still_one() -> void:
	var s := duel(IRON, DRG)
	var p := s.add_piece(0, "Rook", sq("d4"))
	p.items = ["iron_sword"]
	eq(Dossier.of(s, p, 0).kind, "Plain piece", "one name")

func test_a_king_can_use_his_stim_pack() -> void:
	var s := duel(IRON, DRG)
	var k := s.king_of(0)
	k.form = "hero"
	k.role = "Fighter"
	s.refresh_hp(k)
	var e := entry(s, k, "Stim Pack")
	eq(e.skill.why_not, "", "with his 1 HP")
	no("Lose" in e.text, "it costs him none: " + e.text)
	yes(use(s, k, "stim"), "used")
	eq([k.hp, k.next_bonus], [1, 2], "alive and stronger")

func test_land_explains_itself() -> void:
	var w := open([IRON, ELD], [false, true])
	var s := duel(IRON, ELD)
	for c in s.section_cells(1, "home"):
		s.tiles[c] = {"env": ELD, "owner": 1, "level": 1}
	s.players[1].sections = {"home": 1}
	var p := s.add_hero(0, "Rook", "Tanker", sq("d6"))
	set_up(w, s)
	w.point_at_square(sq("b6"))
	w.ui._process(2.0)
	eq(w.ui.hint_text(), "Eldritch land: infects your pieces on it by 1 each turn.", "when the mouse rests on it")
	w.point_at_square(sq("b2"))
	w.ui._process(2.0)
	eq(w.ui.hint_text(), "", "nothing to say about the bare board")
	yes("On Eldritch land" in Dossier.of(s, p, 0).sections[0].entries.map(func(e): return e.title), "and in the panel of the piece")
	await w.do({"t": "end"})
	eq(w.ui._toast.text, "Eldritch land infects 1 of your pieces.", "and when it happens")
	close(w)
