## Part D2 of docs/TEST_PLAN_SKILLS.md: every ability and card in the real scene, with its animation.
extends ViewCase

func test_d2_every_ability_and_card_can_be_seen() -> void:
	var w := open([IRON, IRON])
	Session.instant = false
	Session.scenes = false
	Engine.time_scale = 30.0
	var played := 0
	for f in GameData.FACTIONS:
		var jobs: Array = []
		for role in GameData.ROLES:
			for base in ["Pawn", "Rook", "Bishop"]:
				jobs.append(["skill", base, role])
		jobs += [["skill", "King", "form"]] if f in [DRG, AET] else []
		jobs += [["skill", "Pawn", "join"]] if f == ELD else []
		for card in GameData.cards:
			if GameData.cards[card].faction in ["", f]:
				jobs.append(["card", card, ""])
		for job in jobs:
			var ids: Array = [""]
			if job[0] == "skill" and job[2] in GameData.ROLES:
				var u := UnitState.new()
				u.form = "hero"
				u.faction = f
				u.base = job[1]
				u.role = job[2]
				ids = SkillRules.ids(u)
			elif job[2] == "form":
				ids = ["fire_breath", "dragon_fist"] if f == DRG else ["assemble", "magnet", "rocket_dash", "missiles", "salvage", "reconnect"]
			elif job[2] == "join":
				ids = ["join"]
			for id in ids:
				var s := scene(f)
				var a := action(s, f, job, id)
				if a.is_empty():
					yes(false, "%s %s %s: no way to play it" % [f, job, id])
					continue
				set_up(w, s)
				var before := s.players[0].ap
				w.do(a)
				yes(s.players[0].ap < before, "%s %s %s is accepted" % [f, job, id])
				var frames := 0
				while w.busy and frames < 4000:
					await tree().process_frame
					frames += 1
				no(w.busy, "%s %s %s comes to an end" % [f, job, id])
				eq(mismatches(w), "", "%s %s %s: the board shows it" % [f, job, id])
				played += 1
				if w.busy:
					break
	yes(played > 120, "%d were played" % played)
	Engine.time_scale = 1.0
	Session.instant = true
	Session.scenes = true
	close(w)

func scene(f: String) -> GameState:
	var s := duel(f, IRON)
	s.players[0].ap = 9
	var t := s.add_hero(1, "Pawn", "Tanker", sq("d6"))
	t.hp = 5
	s.add_piece(1, "Rook", sq("f7"))
	s.add_piece(0, "Knight", sq("g2"))
	s.scrap = {sq("c3"): 2} if f == AET else {}
	return s

func action(s: GameState, f: String, job: Array, id: String) -> Dictionary:
	if job[0] == "card":
		var u := s.add_hero(0, "Rook" if job[1] != "royal_switch" else "Pawn", "Archer", sq("d4"))
		u.hp = 2
		u.acted = true
		u.cooldowns = {"x": 1}
		s.add_piece(0, "Bishop", sq("b4"))
		s.players[0].respawns = [{"base": "Pawn", "role": "Fighter", "lives": 0, "turns": 2}]
		s.players[0].hand = [job[1]]
		var ways := CardRules.options(s, job[1])
		return ways[-1] if not ways.is_empty() else {}
	var u: UnitState
	if job[2] == "join":
		u = helling(s, 0, sq("d4"))
		helling(s, 0, sq("d5"))
	elif job[2] == "form":
		u = s.king_of(0)
		if f == DRG:
			s.place(u, sq("d4"))
			u.egg_kind = "wings" if id == "fire_breath" else "eye"
			s.hatch(u)
			s.unit_at(sq("d6")).slots = []
			if id == "dragon_fist":
				s.place(s.unit_at(sq("d6")), sq("d5"))
		else:
			for i in 3:
				s.add_hero(0, "Pawn", GameData.ROLES[i + 1], v(i, 3))
			if id != "assemble":
				s.place(u, sq("d3"))
				SkillRules._assemble(s, u)
				s.add_hero(0, "Pawn", "Supporter", sq("c5"))
				if id == "salvage":
					u.parts = u.parts + [{"role": "Supporter", "hp": 3, "max": 3, "trap": ""}]
					s.players[0].mana = 0
	else:
		u = s.add_hero(0, job[1], job[2], sq("d4"))
		s.unit_at(sq("g2")).max_hp = 1
		s.players[0].mana = 5
		if id == "triage":
			u.hp = 1
		if id in ["devour", "claw_sweep"]:
			s.place(s.unit_at(sq("d6")), sq("d5"))
		if id == "blessing":
			s.place(s.unit_at(sq("g2")), sq("e3"))
	var to: Array = SkillRules.targets(s, u, id)
	return {"t": "skill", "id": u.id, "skill": id, "to": to[0]} if not to.is_empty() else {}

func test_d2_every_answer_to_an_attack_can_be_seen() -> void:
	var w := open([ELD, IRON])
	Session.instant = false
	Session.scenes = false
	Engine.time_scale = 30.0
	var maker := EffectCase.new()
	for trap in ["spike_trap", "minefield", "backdraft", "spore_sac", "counter_sigil", "emp", "royal_switch", "thorn_mail", "guard"]:
		for state in ["plain", "hero", "hurt", "infected", "big", "flock", "dragon", "megamech"]:
			var s := duel(ELD, IRON)
			var u := maker.put(s, 0, state, sq("d4") if state != "megamech" else sq("d3"))
			var at := sq("e5") if state == "plain" else sq("d5")
			if state == "plain":
				u.base = "Bishop"
			var t := s.add_piece(1, "Rook", at) if trap in ["guard", "thorn_mail"] else s.add_hero(1, "Pawn", "Fighter", at)
			if trap == "guard":
				s.add_hero(1, "Pawn", "Tanker", sq("f6") if state == "plain" else sq("c6"))
			elif trap == "thorn_mail":
				t.items = [trap]
			elif trap == "royal_switch":
				s.place(t, sq("f6"))
				t.slots = [trap]
				s.place(s.king_of(1), at)
			else:
				t.slots = [trap]
			var ways: Array = MoveFunctions.options(s, u).attacks
			yes(not ways.is_empty(), "%s can attack into %s" % [state, trap])
			if ways.is_empty():
				continue
			set_up(w, s)
			w.do({"t": "move", "id": u.id, "to": ways[0]})
			var frames := 0
			while w.busy and frames < 4000:
				await tree().process_frame
				frames += 1
			no(w.busy, "%s into %s comes to an end" % [state, trap])
			eq(mismatches(w), "", "%s into %s: the board shows it" % [state, trap])
	Engine.time_scale = 1.0
	Session.instant = true
	Session.scenes = true
	close(w)

func test_d2_growing_on_the_last_row_and_climbing_out() -> void:
	var w := open([ELD, IRON])
	Session.instant = false
	Session.scenes = false
	Engine.time_scale = 30.0
	for f in [ELD, DRG, "mech", "scaled king"]:
		var s := duel(f if f in [ELD, DRG] else IRON, {"scaled king": DRG, "mech": AET}.get(f, IRON))
		s.players[0].ap = 9
		var acts: Array = []
		var u: UnitState
		if f in [ELD, DRG]:
			s.place(s.king_of(1), sq("h5"))
			u = s.add_hero(0, "Pawn", "Fighter" if f == ELD else "Archer", sq("d7"))
			for c in ["c8", "e8", "c7", "e7"]:  # friends that have to step aside
				s.add_piece(0, "Knight", sq(c))
			acts = [{"t": "move", "id": u.id, "to": sq("d8")}]
		elif f == "mech":
			u = s.king_of(1)
			s.place(u, sq("d6"))
			u.items = ["winged_boots"]
			for i in 3:
				s.add_hero(1, "Pawn", GameData.ROLES[i], v(i, 7))
			SkillRules._assemble(s, u)
			for c in ["d3", "a6", "h6"]:  # each of them destroys a part
				var foe := s.add_hero(0, "Rook", "Archer", sq(c))
				foe.next_bonus = 9
				acts.append({"t": "move", "id": foe.id, "to": Vector2i.MAX})
		else:
			var h := s.add_hero(1, "Pawn", "Tanker", sq("e6"))
			h.slots = ["royal_switch"]
			s.place(s.king_of(1), sq("d6"))
			s.king_of(1).form = "dragoneye"
			s.king_of(1).armor = 2
			u = s.add_piece(0, "Rook", sq("d2"))
			acts = [{"t": "move", "id": u.id, "to": sq("d6")}]
		set_up(w, s)
		for a in acts:
			if a.t == "move" and a.to == Vector2i.MAX:
				var ways: Array = MoveFunctions.options(w.state, w.state.units[a.id]).attacks.filter(func(c): return w.state.unit_at(c) == w.state.king_of(1))
				yes(not ways.is_empty(), "the King is in reach")
				if ways.is_empty():
					continue
				a.to = ways[0]
			w.do(a)
			var frames := 0
			while w.busy and frames < 4000:
				await tree().process_frame
				frames += 1
			no(w.busy, "%s %s comes to an end" % [f, a])
			eq(mismatches(w), "", "%s %s: the board shows it" % [f, a])
		if f in [ELD, DRG]:
			eq(w.state.units[u.id].offsets.size(), 2, "it has grown: " + f)
		elif f == "mech":
			var k: UnitState = w.state.king_of(1)
			eq([k.form, k.items], ["normal", ["winged_boots"]], "the King has climbed out with his boots")
		elif f == "scaled king":
			eq(w.state.king_of(1).pos, sq("e6"), "they have changed places")
	Engine.time_scale = 1.0
	Session.instant = true
	Session.scenes = true
	close(w)
