## Part D of docs/TEST_PLAN_SKILLS.md: is it shown correctly?
extends EffectCase

const C := preload("res://tests/test_effects_c.gd")

# --- D1 The words at the pointer -----------------------------------------

func test_d1_the_pointer_tells_what_a_blow_does() -> void:
	for blow in C.BLOWS + [["attack", [IRON, "Archer"], 1], ["infest", "", 0], ["spore_burst", [ELD, "Archer"], 0]]:
		for state in STATES:
			var s := duel(ELD if blow[0] in ["infest", "spore_burst"] else DRG, IRON)
			var by: UnitState
			if blow[1] is Array:
				by = hero(s, 0, blow[1][0], "Pawn", blow[1][1], sq("d4"))
			elif blow[1] != "":
				by = put(s, 0, blow[1], sq("d4"))
				s.place(by, sq("d4"))
			else:
				by = hero(s, 0, DRG, "Pawn", "Tanker", sq("d4"))
			var t := put(s, 1, state, sq("d5"))
			var a := {"t": "skill", "id": by.id, "skill": blow[0], "to": sq("d5")}
			if blow[0] == "attack":
				a = {"t": "move", "id": by.id, "to": sq("d5")}
			elif blow[0] in ["wyrmfire", "infest"]:
				s.players[0].hand = [blow[0]]
				a = {"t": "card", "card": blow[0], "to": t.pos, "section": ""}
			elif GameData.skills[blow[0]].target.begins_with("self"):
				a.to = by.pos
			var told := foretold(s, a)
			var was := [t.hp, t.armor, parts_hp(t), t.infection, t.side]
			if not s.apply(a):
				eq(told, "", "%s on %s cannot be done" % [blow[0], state])
				continue
			var what := "%s on %s says \"%s\"" % [blow[0], state, told.replace("\n", " / ")]
			if s.winner == 0:
				yes("Kills the King" in told, what)
			elif not s.units.has(t.id):
				yes("dies" in told, what)
			elif t.side != was[4]:
				yes("changes sides" in told, what)
			else:
				if t.hp < was[0]:
					yes(("%d left" % t.hp) in told or ("%d HP left" % t.hp) in told, what + ", HP left: %d" % t.hp)
				if t.armor < was[1]:
					yes(("%d left" % t.armor) in told or ("%d scale" % t.armor) in told or (t.armor == 0 and "breaks the scales" in told), what + ", scales left: %d" % t.armor)
				if t.infection > was[3]:
					yes(("infected %d of %d" % [t.infection, s.infection_limit(t)]) in told, what)
				if parts_hp(t) < was[2]:
					yes("part" in told, what)

func test_d1_the_pointer_tells_about_who_does_it() -> void:
	# What a visible thing does to the attacker: Thorn Mail, a dying Virus host.
	var s := duel()
	var by := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	s.add_piece(1, "Rook", sq("d5")).items = ["thorn_mail"]
	var told := foretold(s, {"t": "move", "id": by.id, "to": sq("d5")})
	yes("Pawn Archer -1 HP" in told, "Thorn Mail: " + told)
	s = duel(IRON, ELD)
	by = s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	s.add_hero(1, "Pawn", "Fighter", sq("d5"))
	told = foretold(s, {"t": "move", "id": by.id, "to": sq("d5")})
	yes("infected 2 of 5" in told, "Virus host: " + told)

# --- D3 The warning about the King ---------------------------------------

## Can `side` kill the King with up to `left` attacks? Tries every order.
func can_kill(s: GameState, side: int, left: int) -> bool:
	if s.winner == side:
		return true
	if left == 0 or s.winner != -1:
		return false
	for u in s.units.values():
		if u.side != side or not s.can_act(u):
			continue
		for c in MoveFunctions.options(s, u).attacks:
			if not MoveFunctions.victims(s, u, c).any(func(t): return t.base == "King"):
				continue
			var t := s.clone()
			t.apply({"t": "move", "id": u.id, "to": c})
			if can_kill(t, side, left - 1):
				return true
	return false

func test_d3_the_king_warning_is_right() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var wrong := 0
	var alarms := 0
	for n in 700:
		var s := duel([IRON, ELD, DRG, AET][n % 4], [IRON, DRG][n / 4 % 2])
		var state: String = ["king", "king", "hero king", "egg", "bare egg", "dragon", "dragoneye", "megamech"][rng.randi() % 8]
		var k := put(s, 0, state, v(3, 3))
		k.shield = 0 if k.is_bare_king() else rng.randi() % 3
		if k.armor > 0:
			k.armor = 1 + rng.randi() % 2
		if not k.parts.is_empty():
			k.parts = k.parts.slice(0, 1 + rng.randi() % 2).map(func(p): return {"role": p.role, "hp": 1 + rng.randi() % 2, "max": 3, "trap": "emp" if rng.randi() % 6 == 0 else ""})
		var made: Array = [state]
		for i in 2 + rng.randi() % 5:
			var c := v(rng.randi() % 8, rng.randi() % 8)
			if not s.is_free(c) or s.unit_dist(k, c) > 3:
				continue
			var side := 1 if rng.randi() % 3 > 0 else 0
			var kind: String = ["Rook", "Knight", "Queen", "hero", "flock", "guard", "switch"][rng.randi() % 7]
			var u: UnitState
			match kind:
				"hero": u = hero(s, side, IRON, ["Pawn", "Bishop", "Knight"][rng.randi() % 3], GameData.ROLES[1 + rng.randi() % 2], c)
				"flock":
					u = helling(s, side, c)
				"guard", "switch":
					u = hero(s, 0, IRON, "Pawn", "Tanker" if kind == "guard" else "Fighter", c)
					u.slots = ["royal_switch"] if kind == "switch" else []
				_: u = s.add_piece(side, kind, c)
			if rng.randi() % 8 == 0:
				u.stunned = 1
			if rng.randi() % 8 == 0 and u.side == 1:
				u.items = ["iron_sword"]
			made.append("%s %d %s%s" % [kind, u.side, names(s.cells_of(u)), " stunned" if u.stunned > 0 else ""])
		s.rebuild_grid()
		var warned := not s.king_danger(0).is_empty()
		var t := s.clone()
		t.apply({"t": "end"})
		var real := can_kill(t, 1, 3)
		alarms += int(real)
		if warned != real:
			wrong += 1
			if wrong <= 6:
				eq(warned, real, "%s, shield %d, scales %d, parts %s" % [made, k.shield, k.armor, k.parts.map(func(p): return [p.hp, p.trap])])
	yes(alarms > 60, "enough dangerous positions: %d" % alarms)
	eq(wrong, 0, "wrong warnings of 700")

# --- D4 The panel --------------------------------------------------------

func test_d4_the_panel_tells_the_state() -> void:
	var s := duel()
	var r := s.add_piece(0, "Rook", sq("d4"))
	r.items = ["plate_armor"]
	s.refresh_hp(r)
	no("1 HP" in panel(s, r).replace("+1 HP", ""), "a Rook with 2 HP: " + panel(s, r).replace("\n", " / "))
	s = duel()
	var h := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	var fresh := panel(s, h)
	h.guard_ready = false
	no(panel(s, h) == fresh, "a Bodyguard that has already taken its hit looks different")
	s = duel(AET)
	h = s.add_hero(0, "Pawn", "Archer", sq("d4"))
	yes("heal" in panel(s, h).to_lower(), "Scrap also heals before it evolves")

func test_d4_kings_with_a_rite() -> void:
	for f in GameData.FACTIONS:
		for role in GameData.ROLES:
			var s := duel(f)
			var k := s.king_of(0)
			s.make_hero(k, role)
			yes(panel(s, k).contains(Dossier.GIFT[role]), "%s %s: his gift" % [f, role])
			var perk: bool = f == ELD and role in ["Archer", "Fighter"] and "Virus host" in panel(s, k)
			no(perk, "a King is no Virus host")
