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
	eq(w.ui.hint_text(), "Railgun, 2 actions\nBlack Pawn Fighter -2 HP, 2 left\nBlack Queen dies", "both")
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
	s.turn_number = 2
	set_up(w, s)
	w.point_at_square(sq("b6"))
	w.ui._process(2.0)
	eq(w.ui.hint_text(), "Eldritch land: every 2nd turn it infects your pieces on it by 1 and spawns a Helling.", "when the mouse rests on it")
	w.point_at_square(sq("b2"))
	w.ui._process(2.0)
	eq(w.ui.hint_text(), "", "nothing to say about the bare board")
	yes("On Eldritch land" in Dossier.of(s, p, 0).sections[0].entries.map(func(e): return e.title), "and in the panel of the piece")
	eq(entry(s, p, "On Eldritch land").text, "Infects it by 1 every 2nd turn, next on turn 2.", "with the turn")
	await w.do({"t": "end"})
	eq(w.ui._toast.text, "Eldritch land infects 1 of your pieces.", "and when it happens")
	close(w)

func test_a_rite_shows_the_hero_before_it_is_made() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.players[0].hand = ["rite_archer", "rite_tanker"]
	s.add_piece(0, "Pawn", sq("d2"))
	set_up(w, s)
	w.pick_card("rite_archer")
	w.point_at_square(sq("d2"))
	var text: String = w.ui.unit_text()
	yes("Pawn Archer" in text and "3/3" in text and "Railgun" in text, "the hero, not the pawn: " + text)
	eq(w.state.unit_at(sq("d2")).form, "normal", "it is still a pawn")
	w.point_at_square(sq("d3"))
	no("Pawn Archer" in w.ui.unit_text(), "gone with the pointer")
	w.pick_card("rite_tanker")
	w.point_at_square(sq("a1"))
	yes("1/1" in w.ui.unit_text(), "a King stays at 1 HP: " + w.ui.unit_text())
	yes("8 mana, 2 actions" in w.ui.hint_text(), "and costs more: " + w.ui.hint_text())
	close(w)

func test_a_rite_says_who_has_to_step_aside() -> void:
	var w := open([IRON, DRG])
	var s := GameState.new_match([IRON, DRG], [GameData.styles(IRON)[0], GameData.styles(DRG)[0]], 3)
	s.players[0].hand = ["rite_archer"]
	s.players[0].mana = 10
	set_up(w, s)
	w.pick_card("rite_archer")
	w.point_at_square(sq("a1"))
	yes("steps aside" in w.ui.hint_text(), w.ui.hint_text())
	close(w)

func test_an_ability_names_its_price_at_the_pointer() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.add_hero(0, "Pawn", "Archer", sq("d2"))
	s.add_piece(1, "Pawn", sq("d5"))
	set_up(w, s)
	w.click_cell(sq("d2"))
	w.pick_skill("railgun")
	w.point_at_square(sq("d5"))
	yes(w.ui.hint_text().begins_with("Railgun, 2 actions\n"), w.ui.hint_text())
	close(w)

func test_the_history_tells_all_of_an_infection() -> void:
	var s := duel(ELD, IRON)
	var t := s.add_hero(1, "Queen", "Archer", sq("d5"))
	var before := Chronicle.names(s, 0)
	var ill := func(n): return {"e": "infect", "id": t.id, "n": n}
	eq(Chronicle.results([ill.call(2), ill.call(4)], before, s), ["{other} Queen Archer infected 4 of 5"], "the last count")
	eq(Chronicle.results([{"e": "damage", "id": t.id, "n": 1, "at": t.pos}, ill.call(1)], before, s),
		["{other} Queen Archer -1 HP", "{other} Queen Archer infected 1 of 5"], "hurt and infected")
	eq(Chronicle.results([ill.call(5), {"e": "convert", "id": t.id, "side": 0}], before, s),
		["{other} Queen Archer changes sides, now 1 HP"], "a change of sides says it all")
	eq(Chronicle.results([ill.call(2), {"e": "death", "id": t.id}], before, s), ["{other} Queen Archer dies"], "and so does death")

func test_a_piece_that_changes_sides_is_announced() -> void:
	var w := open([ELD, IRON], [false, true])
	var s := duel(ELD, IRON)
	s.turn = 1
	for c in s.section_cells(0, "home"):
		s.tiles[c] = {"env": ELD, "owner": 0, "level": 1}
	s.players[0].sections = {"home": 1}
	var q := s.add_piece(1, "Queen", sq("d2"))
	q.infection = 2
	set_up(w, s)
	w.do({"t": "end"})
	eq(w.state.units[q.id].side, 0, "the land has turned her")
	eq(w.ui.toast_text(), "The enemy Queen is on your side now, as a Thrall with 1 HP.", "and you are told")
	close(w)

func test_every_square_of_a_big_enemy_can_be_clicked() -> void:
	var w := open([IRON, IRON])
	var s := duel(IRON, IRON)
	var big := s.add_hero(1, "Knight", "Fighter", sq("d5"))
	yes(big.offsets.size() > 1, "it is big")
	var r := s.add_piece(0, "Rook", sq("d1"))
	set_up(w, s)
	var far: Array = s.cells_of(big).filter(func(c): return not c in MoveFunctions.options(s, r).attacks)
	yes(not far.is_empty(), "one square cannot be reached")
	w.click_cell(sq("d1"))
	w.click_cell(far[0])
	yes(w.state.units[big.id].hp < big.max_hp, "it is attacked all the same")
	close(w)

func test_a_match_is_not_thrown_away_by_one_click() -> void:
	var w := open([IRON, DRG])
	set_up(w, duel(IRON, DRG))
	w.ui.open_pause()
	var done := [0]
	w.ui.ask_twice("Main menu", func(): done[0] += 1)
	eq(done[0], 0, "asked first")
	yes(w.ui.find_children("*", "Button", true, false).any(func(b): return b.text == "Click again to end this match"), "the button asks")
	w.ui.ask_twice("Restart match", func(): done[0] += 1)
	eq(done[0], 0, "another button asks for itself")
	yes(w.ui.find_children("*", "Button", true, false).any(func(b): return b.text == "Main menu"), "and the first has its name back")
	w.ui.ask_twice("Restart match", func(): done[0] += 1)
	eq(done[0], 1, "meant")
	close(w)

func test_a_new_piece_does_not_claim_to_have_moved() -> void:
	var s := duel(ELD, IRON)
	var h := s.spawn_helling(0, sq("d4"))
	s.spawn_helling(0, sq("d5"))
	h = s.unit_at(sq("d4"))
	yes(h.fresh and h.acted, "it has just arrived")
	eq(SkillRules.why_not(s, h, "join"), "Can act next turn", "why it cannot join")

func test_the_parasite_crown_infects_whoever_takes_the_hit() -> void:
	var s := duel(ELD, IRON)
	var r := s.add_piece(0, "Rook", sq("d1"))
	r.items = ["parasite_crown"]
	s.add_piece(1, "Pawn", sq("d5"))
	var guard := s.add_hero(1, "Pawn", "Tanker", sq("e6"))
	s.apply({"t": "move", "id": r.id, "to": sq("d5")})
	eq([guard.hp, guard.infection], [4, 1], "the guard")

func test_the_mana_tag_says_where_the_next_mana_comes_from() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	s.players[0].mana = 4
	s.players[0].max_mana = 4
	set_up(w, s)
	yes("Next turn: 5." in w.ui.plate(0).mana_tip(), w.ui.plate(0).mana_tip())
	s = w.state
	s.players[0].momentum = 2
	s.add_hero(0, "Pawn", "Supporter", sq("d2"))
	w.ui.refresh()
	yes("Next turn: 8. That is 5, 2 for lost pieces and 1 from a Supporter." in w.ui.plate(0).mana_tip(), w.ui.plate(0).mana_tip())
	close(w)

func test_a_big_attacker_tells_about_everyone_it_hits() -> void:
	var w := open([IRON, DRG], [false, true])
	var s := duel(IRON, DRG)
	var big := s.add_hero(0, "Knight", "Fighter", sq("c5"))
	yes(big.offsets.size() == 2, "it fills two squares")
	var cells: Array = big.offsets.map(func(o): return sq("d7") + o)
	var tanker := s.add_hero(1, "Pawn", "Tanker", cells[0])
	s.add_piece(1, "Pawn", cells[1])
	set_up(w, s)
	eq(aim(w, "c5", "d7"), "2 damage\nEnemy Pawn Tanker -4 HP, 1 left\nEnemy Pawn Tanker takes the hit", "the Tanker is hit twice")
	w.click_cell(sq("d7"))
	eq(w.state.units[tanker.id].hp, 1, "as promised")
	close(w)

func test_an_ability_without_target_is_shown_before_it_is_used() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var t := s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	set_up(w, s)
	w.click_cell(sq("d2"))
	w.pick_skill("fortify")
	eq([w.state.players[0].ap, w.state.units[t.id].shield], [s.players[0].ap, 0], "nothing is spent yet")
	eq(marks(w, "skill"), "d2", "its own square glows")
	yes("Click again to use it." in w.ui.unit_text(), "and the panel says how to go on")
	w.click_cell(sq("d2"))
	yes(w.state.units[t.id].shield > 0, "a click on it uses it")
	close(w)

func test_the_second_click_on_the_ability_uses_it() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var t := s.add_hero(0, "Pawn", "Tanker", sq("d2"))
	set_up(w, s)
	w.click_cell(sq("d2"))
	w.pick_skill("fortify")
	w.pick_skill("fortify")
	yes(w.state.units[t.id].shield > 0, "used")
	close(w)

func test_a_clicked_enemy_shows_where_it_can_go() -> void:
	var w := open([IRON, DRG], [false, true])
	var s := duel(IRON, DRG)
	s.add_piece(1, "Rook", sq("d5"))
	s.add_piece(0, "Pawn", sq("d3"))
	set_up(w, s)
	w.click_cell(sq("d5"))
	eq(marks(w, "foe"), "d3", "whom it can attack")
	yes("d4" in marks(w, "reach") and "a5" in marks(w, "reach"), "where it can go: " + marks(w, "reach"))
	eq(marks(w, "step"), "", "not in the blue of your own moves")
	eq(marks(w, "move"), "", "but nothing there can be clicked")
	w.click_cell(sq("d3"))
	eq(marks(w, "foe"), "", "gone with the next piece")
	close(w)

func test_a_used_ability_says_when_it_is_back() -> void:
	var w := open([IRON, DRG], [false, true])
	var s := duel(IRON, DRG)
	var u := s.add_hero(1, "Pawn", "Tanker", sq("d5"))
	set_up(w, s)
	w.point_at_square(sq("d5"))
	yes("every 2 turns" in w.ui.unit_text(), "ready")
	w.state.units[u.id].cooldowns = {SkillRules.ids(u)[0]: 1}
	w.point_at_square(sq("d5"))
	yes("ready in 1 turn" in w.ui.unit_text(), "not ready: " + w.ui.unit_text())
	close(w)

func test_pushed_pieces_are_outlined_before() -> void:
	var w := open([DRG, IRON])
	var s := duel(DRG, IRON)
	var k := s.king_of(0)
	k.form = "dragoneye"
	k.armor = 2
	s.add_hero(1, "Pawn", "Tanker", sq("b2"))
	set_up(w, s)
	w.click_cell(sq("a1"))
	w.pick_skill("dragon_fist")
	w.point_at_square(sq("b2"))
	eq(marks(w, "hover"), "c3", "where it will land")
	close(w)

func test_two_that_are_needed_together_are_called_that() -> void:
	var s := duel(IRON, DRG)
	s.king_of(0).pos = sq("a1")
	s.add_hero(0, "Pawn", "Tanker", sq("b1"))
	s.add_piece(1, "Rook", sq("a6"))
	s.add_piece(1, "Bishop", sq("e5"))
	eq(GameUI.danger_text(s, 0), "2 pieces together can kill your King!", "one is stopped by the Tanker")
	s.units.erase(s.unit_at(sq("b1")).id)
	s.rebuild_grid()
	eq(GameUI.danger_text(s, 0), "2 pieces can kill your King!", "each of them")

func test_names_read_well_after_your_and_enemy() -> void:
	var s := duel(DRG, IRON)
	s.king_of(0).form = "dragoneye"
	eq(Chronicle.names(s, 1)[s.king_of(0).id], "{other} Dragon-Eyed", "not: your The Dragon-Eyed")

func test_the_enemy_tag_counts_hidden_traps() -> void:
	var w := open([IRON, DRG], [false, true])
	var s := duel(IRON, DRG)
	s.add_hero(1, "Pawn", "Tanker", sq("d5")).slots = ["spike_trap"]
	set_up(w, s)
	yes("Hidden traps: 1" in w.ui.plate(1).emblem_tip(), w.ui.plate(1).emblem_tip())
	no("traps" in w.ui.plate(0).emblem_tip(), "your own you know")
	close(w)
