## More than one move for a piece in a turn: Haste, Overdrive Stim and Stim Pack.
extends ViewCase

func rook(s: GameState) -> UnitState:
	var r := s.add_piece(0, "Rook", sq("d2"))
	r.has_moved = true
	return r

func test_haste_needs_an_action_for_the_move_it_gives() -> void:
	var s := duel()
	rook(s)
	s.players[0].ap = 2
	go(s, "d2", "d3")
	no(play(s, "haste", sq("d3")), "with the last action")
	eq([s.players[0].ap, s.players[0].mana], [1, 20], "nothing is paid")
	eq(CardRules.why_not(s, "haste"), "Needs 2 actions: 1 for the card, 1 to move", "it says why")
	eq(CardRules.why_not_on(s, "haste", s.unit_at(sq("d3"))), "Needs 2 actions: 1 for the card, 1 to move", "on the piece too")
	s.players[0].ap = 2
	yes(play(s, "haste", sq("d3")), "with two actions")
	eq(s.players[0].ap, 1, "the card itself costs one")
	yes(go(s, "d3", "d4"), "and the piece moves again")

func test_haste_still_says_first_that_nobody_has_moved() -> void:
	var s := duel()
	rook(s)
	s.players[0].ap = 1
	eq(CardRules.why_not(s, "haste"), "No piece has moved yet", "nobody to play it on")

func test_a_stim_with_the_last_action_warns_that_the_move_is_lost() -> void:
	for how in ["stim", "overdrive"]:
		var s := duel()
		var h := s.add_hero(0, "Pawn", "Fighter", sq("d2"))
		s.players[0].hand = ["overdrive"]
		var a := {"t": "skill", "id": h.id, "skill": "stim", "to": h.pos} if how == "stim" else {"t": "card", "card": "overdrive", "to": h.pos, "section": ""}
		for ap in [1, 2]:
			s.players[0].ap = ap
			eq("No action left for the extra move." in Chronicle.preview(s, a, Chronicle.foresee(s, a)), ap == 1, "%s with %d actions" % [how, ap])

func test_what_is_not_used_is_gone_when_the_turn_ends() -> void:
	var s := duel()
	var h := s.add_hero(0, "Pawn", "Fighter", sq("d2"))
	use(s, h, "stim")
	eq(h.extra, 1, "has one more")
	pass_turns(s, 1)
	eq(h.extra, 0, "gone in the turn of the enemy")
	eq(entry(s, h, "One more move").text, "", "and the panel does not promise it")
	eq(h.next_bonus, 2, "the stronger attack stays")

func test_the_panel_counts_the_moves_that_are_left() -> void:
	var s := duel()
	var h := s.add_hero(0, "Queen", "Fighter", sq("d2"))
	s.players[0].ap = 9
	use(s, h, "stim")
	eq(entry(s, h, "One more move").text, "It can move or attack twice this turn, for 1 action each.", "one more")
	play(s, "overdrive", h.pos)
	eq(entry(s, h, "2 more moves").text, "It can move or attack 3 times this turn, for 1 action each.", "two more")
	s.players[0].ap = 0
	eq(entry(s, h, "2 more moves").text, "", "not without actions")
	s.players[0].ap = 9
	h.stunned = 1
	eq(entry(s, h, "2 more moves").text, "", "not while it is stunned")

func test_who_has_just_arrived_waits_whatever_it_is_given() -> void:
	var s := duel()
	s.players[0].ap = 9
	play(s, "conscription", sq("d3"))
	play(s, "rite_fighter", sq("d3"))
	var h := s.unit_at(sq("d3"))
	no(use(s, h, "stim"), "Stim Pack")
	eq(SkillRules.why_not(s, h, "stim"), "Can act next turn", "it says why")
	no(play(s, "overdrive", sq("d3")), "Overdrive Stim")
	eq(CardRules.why_not_on(s, "overdrive", h), "It can act from the next turn on", "it says why")
	no(s.can_act(h), "it waits")
	pass_turns(s, 2)
	yes(use(s, h, "stim"), "a turn later")

func test_a_flock_with_a_new_member_waits_like_the_new_one() -> void:
	var s := duel(ELD)
	s.players[0].ap = 9
	var a := helling(s, 0, sq("d3"))
	a.fresh = false
	s.spawn_helling(0, sq("d4"))
	use(s, a, "join")
	no(play(s, "haste", a.pos), "Haste")
	eq(entry(s, a, "Just arrived").text, "Can act from the next turn on.", "the panel says so")
	# Members that have all been there before may be hurried.
	s = duel(ELD)
	s.players[0].ap = 9
	a = helling(s, 0, sq("d3"))
	var b := helling(s, 0, sq("d5"))
	a.fresh = false
	b.fresh = false
	go(s, "d5", "d4")
	use(s, a, "join")
	yes(play(s, "haste", a.pos), "Haste on an old flock")

func test_a_step_onto_the_square_a_pawn_has_skipped_is_no_attack() -> void:
	for side in 2:
		var s := duel()
		s.players[0].ap = 9
		s.add_piece(0, "Pawn", sq("e2"))
		var n := s.add_piece(side, "Knight", sq("f5" if side == 1 else "g2"))
		go(s, "e2", "e4")
		if side == 1:
			pass_turns(s, 1)
		var a := {"t": "move", "id": n.id, "to": sq("e3")}
		var e := Chronicle.entry(s, a)
		eq([e.kind, e.text], ["move", "Knight from %s to e3" % ("f5" if side == 1 else "g2")], "side %d" % side)
		no("damage" in "\n".join(Chronicle.preview(s, a, Chronicle.foresee(s, a))), "nobody is hurt")
	# Nor is that of a new pawn that comes up behind it.
	var s := duel()
	s.players[0].ap = 9
	s.add_piece(0, "Pawn", sq("e2"))
	go(s, "e2", "e4")
	var second := s.add_piece(0, "Pawn", sq("e2"))
	eq(Chronicle.entry(s, {"t": "move", "id": second.id, "to": sq("e3")}).kind, "move", "the next pawn")
	# Nor is that of an enemy pawn, if the one that skipped the square has gone on.
	s = duel()
	s.players[0].ap = 9
	s.add_piece(0, "Pawn", sq("e2"))
	go(s, "e2", "e4")
	play(s, "recall", sq("e4"))
	var foe := s.add_piece(1, "Pawn", sq("e4"))
	pass_turns(s, 1)
	eq(Chronicle.entry(s, {"t": "move", "id": foe.id, "to": sq("e3")}).kind, "move", "straight on")
	# A pawn beside it does attack there.
	s = duel()
	s.add_piece(0, "Pawn", sq("e2"))
	var p := s.add_piece(1, "Pawn", sq("d4"))
	go(s, "e2", "e4")
	pass_turns(s, 1)
	eq(Chronicle.entry(s, {"t": "move", "id": p.id, "to": sq("e3")}).kind, "attack", "en passant")

func test_a_long_shooter_that_rolls_one_square_does_not_attack_itself() -> void:
	var s := duel()
	var c := s.add_hero(0, "Rook", "Archer", sq("d3"))
	eq(c.offsets.size(), 2, "it covers two squares")
	var a := {"t": "move", "id": c.id, "to": sq("d2")}
	eq(Chronicle.entry(s, a).text, "Rook Archer from d3 to d2", "in the history")
	eq(Chronicle.preview(s, a, Chronicle.foresee(s, a)), [], "at the pointer")

func test_winged_boots_do_not_spoil_en_passant() -> void:
	var s := duel()
	s.add_piece(0, "Pawn", sq("e2"))
	var p := s.add_piece(1, "Pawn", sq("d4"))
	p.items = ["winged_boots"]
	go(s, "e2", "e4")
	pass_turns(s, 1)
	no("e3" in moves(s, "d4"), "not a step")
	yes("e3" in hits(s, "d4"), "but an attack")
	go(s, "d4", "e3")
	eq(s.unit_at(sq("e4")), null, "the pawn is taken")

func test_the_piece_with_another_move_is_ready_to_click() -> void:
	for how in ["haste", "overdrive", "stim"]:
		var w := open([IRON, DRG])
		var s := duel()
		var h := s.add_hero(0, "Queen", "Fighter", sq("d2"))
		s.players[0].hand = [how] if how != "stim" else []
		s.players[0].ap = 3
		set_up(w, s)
		w.click_cell(sq("d2"))
		w.click_cell(sq("d3"))
		if how == "stim":
			w.click_cell(sq("d3"))
			w.pick_skill("stim")
		else:
			w.pick_card(how)
		w.click_cell(sq("d3"))
		eq(w.selected, h.id, how + ": still selected")
		yes("d4" in marks(w, "move"), how + ": its squares glow")
		w.click_cell(sq("d4"))
		eq([h.pos, s.players[0].ap], [sq("d4"), 0], how + ": it has moved twice")
		no(s.can_act(h), how + ": and that is all")
		close(w)

func test_nobody_moves_more_often_than_allowed_in_random_matches() -> void:
	var gifts := 0
	for m in 8:
		var fs := [GameData.FACTIONS[m % 4], GameData.FACTIONS[m / 2]]
		var s := GameState.new_match(fs, [GameData.styles(fs[0])[m % 2], GameData.styles(fs[1])[0]], m * 77 + 5)
		var dice := RandomNumberGenerator.new()
		dice.seed = m
		var moved := {}
		var allowed := {}
		for i in 220:
			if s.winner != -1:
				break
			var p := s.players[s.turn]
			p.mana = 12
			if i % 9 == 0:
				p.hand = p.hand.slice(-6) + ["haste", "overdrive" if p.faction == IRON else "haste"]
			var list := s.actions()
			var gives := list.filter(func(a): return a.get("card", a.get("skill", "")) in ["haste", "overdrive", "stim", "join"])
			if not gives.is_empty() and dice.randf() < 0.5:
				list = gives
			var a: Dictionary = list[dice.randi() % list.size()] if not list.is_empty() and dice.randf() > 0.05 else {"t": "end"}
			var what: String = a.get("card", a.get("skill", ""))
			var u: UnitState = s.unit_at(a.to) if what in ["haste", "overdrive"] else s.units.get(a.get("id", 0))
			if a.t == "move" and not a.has("hit"):
				eq(Chronicle.entry(s, a).kind, "move", "match %d step %d: told as what it is" % [m, i])
			s.apply(a)
			if a.t == "end":
				moved = {}
				allowed = {}
				eq(s.units.values().filter(func(x): return x.extra > 0).size(), 0, "match %d step %d: moves left over" % [m, i])
			elif what in ["haste", "overdrive", "stim"]:
				gifts += 1
				allowed[u.id] = allowed.get(u.id, 1) + 1
				yes(s.can_act(u) and not u.fresh, "match %d step %d: %s can be used" % [m, i, what])
				yes(what != "haste" or p.ap > 0, "match %d step %d: an action is left" % [m, i])
			elif a.t == "move" or what in ["research", "synthesize"]:
				moved[a.id] = moved.get(a.id, 0) + 1
				yes(moved[a.id] <= allowed.get(a.id, 1), "match %d step %d: moved too often" % [m, i])
	yes(gifts > 100, "%d extra moves tried" % gifts)
