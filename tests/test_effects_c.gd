## Part C of docs/TEST_PLAN_SKILLS.md: every effect on a piece in every state.
extends EffectCase

const KINGS := ["king", "hero king", "egg", "bare egg", "dragon", "dragoneye", "megamech"]
const NOT_INFECTED := ["helling", "flock", "husk", "thrall", "king", "hero king", "bare egg", "megamech"]
## Which states an own piece can be in, for each faction. Thralls only serve the Pact.
const ALLIES := {
	IRON: ["plain", "armed", "hero", "hurt", "shielded", "infected", "stunned", "big", "king", "hero king"],
	ELD: ["plain", "armed", "hero", "hurt", "shielded", "stunned", "building", "helling", "flock", "husk", "thrall", "host", "king", "hero king"],
	DRG: ["plain", "armed", "hero", "hurt", "shielded", "infected", "stunned", "big", "king", "hero king", "egg", "bare egg", "dragon", "dragoneye"],
	AET: ["plain", "armed", "hero", "hurt", "shielded", "infected", "stunned", "big", "king", "hero king", "megamech"],
}

## [ability or card, who uses it from d4 on d5: [faction, role] or a state, damage]
const BLOWS := [["railgun", [IRON, "Archer"], 2], ["devour", [ELD, "Fighter"], 1], ["flame_line", [DRG, "Archer"], 2], ["claw_sweep", [DRG, "Fighter"], 1], ["fire_breath", "dragon", 2],
	["dragon_fist", "dragoneye", 3], ["missiles", [AET, "Archer"], 1], ["rocket_dash", [AET, "Fighter"], 1], ["wyrmfire", "", 2]]

func board() -> GameState:
	var s := duel(DRG, IRON)
	s.players[0].ap = 9
	return s

func striker(s: GameState, who) -> UnitState:
	if who is Array:
		return hero(s, 0, who[0], "Pawn", who[1], sq("d4"))
	var u := put(s, 0, who, sq("d4"))
	if who == "dragon":  # so that it stands behind d4 and not beside it
		s.place(u, sq("d4"))
	return u

func test_c1_damage_by_abilities_and_spells() -> void:
	for blow in BLOWS:
		for state in STATES:
			var s := board()
			var by: UnitState = striker(s, blow[1]) if blow[1] is Array or blow[1] != "" else hero(s, 0, DRG, "Pawn", "Tanker", sq("d4"))
			var t := put(s, 1, state, sq("d5"))
			var foe_guard := hero(s, 1, IRON, "Pawn", "Tanker", sq("a5"))  # moved next to it below
			s.place(foe_guard, sq("d7") if t.offsets.size() == 1 else sq("d8"))
			if t.is_heroic() and state != "building":
				t.slots = ["spike_trap"]
			var trapped := not t.slots.is_empty()
			var want := life_after(t, state, blow[2])
			var hp := by.hp
			var can := play(s, "wyrmfire", t.pos) if blow[0] == "wyrmfire" else use(s, by, blow[0], by.pos if GameData.skills[blow[0]].target.begins_with("self") else sq("d5"))
			var what := "%s on %s" % [blow[0], state]
			if state in BARE or (blow[0] == "wyrmfire" and state in KINGS):
				if blow[0] == "missiles":  # the guard is a target
					eq(life(s, t), want, what + ": nothing happens to him")
					continue
				no(can, what + ": no target")
				continue
			yes(can, what + " is possible")
			if blow[0] == "devour" and state in ["egg", "dragon", "dragoneye"]:
				want = want.replace("scales %d" % maxi(0, _scales(state) - 1), "scales %d" % maxi(0, _scales(state) - 2))
			if blow[0] == "devour" and state == "infected":  # 4 + 1 is enough
				eq([t.side, t.form], [0, "thrall"], what)
				continue
			eq(life(s, t), want, what)
			if s.units.has(t.id):
				eq(not t.slots.is_empty(), trapped, what + " leaves the trap alone")
			no(s.events.any(func(e): return e.e == "guard" or e.e == "trap"), what + " is not taken by a guard and sets off no trap")
			if blow[0] != "devour" and state != "host":
				eq(by.hp, hp, what + " does not hurt who does it")

func _scales(state: String) -> int:
	return {"egg": 2, "dragon": 4, "dragoneye": 2}[state]

func test_c2_infection() -> void:
	for how in ["infest", "spore_burst", "devour", "parasite_crown", "spore_sac", "killed host", "land"]:
		for state in STATES:
			var s := duel(ELD, IRON)
			var n := 2 if how in ["spore_sac", "killed host"] else 1
			var t := put(s, 1, state, sq("d5"))
			var infected := t.infection
			var scales := t.armor
			var what := "%s on %s" % [how, state]
			var by: UnitState
			var can := true
			match how:
				"infest":
					s.add_hero(0, "Pawn", "Archer", sq("d4"))
					can = play(s, "infest", t.pos)
				"spore_burst":
					can = use(s, s.add_hero(0, "Pawn", "Archer", sq("d4")), "spore_burst", sq("d5"))
				"devour":
					can = use(s, s.add_hero(0, "Pawn", "Fighter", sq("d4")), "devour", sq("d5"))
				"parasite_crown":
					by = s.add_hero(0, "Pawn", "Archer", sq("d4"))
					by.items = ["parasite_crown"]
					if state in BARE:
						continue
					go(s, "d4", "d5")
				"spore_sac", "killed host":
					if state in ["building", "egg", "bare egg", "stunned"]:
						continue  # they do not attack
					by = s.add_hero(0, "Pawn", "Tanker" if how == "spore_sac" else "Fighter", sq("d4"))
					by.slots = ["spore_sac"] if how == "spore_sac" else []
					by.hp = 9 if how == "spore_sac" else 1
					s.turn = 1
					t.acted = false
					var ways: Array = MoveFunctions.options(s, t).attacks.filter(func(c): return by in MoveFunctions.victims(s, t, c))
					if ways.is_empty():
						continue
					s.apply({"t": "move", "id": t.id, "to": ways[0]})
				"land":
					for c in s.tiles:
						s.tiles[c] = {"env": ELD, "level": 1, "owner": 0}
					s.players[0].sections = {"home": 1}
					pass_turns(s, 2)
			if not s.units.has(t.id):
				continue  # it died from the damage that comes with it
			var expect: Array
			if state in NOT_INFECTED:
				expect = [1, 0, 0]
				if how in ["infest", "spore_burst"]:
					no(can, what + ": no target")
			elif scales > 0:
				expect = [1, 0, maxi(0, scales - n - (1 if how in ["devour", "parasite_crown"] else 0))]
			else:
				expect = [1, infected + n, 0]
				if infected + n >= (5 if t.form == "hero" or not state in ["plain", "armed"] else 3):
					expect = [0, 0, 0]
			if state in ["egg", "dragon", "dragoneye"] and how in ["infest", "spore_burst"]:
				yes(can, what + ": a target while it has scales")
			eq([t.side, t.infection, t.armor], expect, what + ": side, infection, scales")

func test_c3_push_and_pull() -> void:
	for how in ["roar", "dragon_fist", "magnet"]:
		for state in STATES:
			var s := duel(DRG, IRON)
			var by: UnitState = put(s, 0, "dragoneye", sq("d4")) if how == "dragon_fist" else hero(s, 0, DRG if how == "roar" else AET, "Pawn", "Tanker", sq("d4") if how == "roar" else sq("d2"))
			var t := put(s, 1, state, sq("d5"))
			if t.form != "helling" and not state in KINGS:
				t.hp = 9
				t.max_hp = 9
			var can := use(s, by, how, by.pos if how == "roar" else sq("d5"))
			var what := "%s on %s" % [how, state]
			if how == "magnet" and state in FIXED:
				no(can, what + ": no target")
				continue
			if not s.units.has(t.id):
				continue
			var want: Vector2i = sq("d5") if state in FIXED else sq("d6") if how != "magnet" else sq("d3")
			eq(t.pos, want, what)
			eq(t.acted, false, what + " does not cost its move")

func test_c3_pushed_pieces_get_nothing_from_it() -> void:
	# A black Pawn on its last row, a black Aether hero on Scrap.
	for how in ["roar", "dragon_fist", "magnet"]:
		var s := duel(DRG, AET)
		s.place(s.king_of(0), sq("h1"))
		var by: UnitState = put(s, 0, "dragoneye", sq("d3")) if how == "dragon_fist" else hero(s, 0, DRG if how == "roar" else AET, "Pawn", "Tanker", sq("d3") if how == "roar" else sq("a1"))
		var p := s.add_piece(1, "Pawn", sq("d2") if how != "magnet" else sq("d4"))
		p.hp = 9
		use(s, by, how, by.pos if how == "roar" else p.pos)
		eq(p.base, "Pawn", how + " does not promote an enemy Pawn")
		s = duel(DRG, AET)
		by = put(s, 0, "dragoneye", sq("d4")) if how == "dragon_fist" else hero(s, 0, DRG if how == "roar" else AET, "Pawn", "Tanker", sq("d4") if how == "roar" else sq("d2"))
		var h := s.add_hero(1, "Pawn", "Tanker", sq("d5"))
		s.scrap = {sq("d6"): 3, sq("d3"): 3}
		use(s, by, how, by.pos if how == "roar" else h.pos)
		eq([h.scrap, h.evolved], [0, false], how + " does not feed an enemy hero")

func test_c4_healing() -> void:
	for f in ALLIES:
		for state in ALLIES[f]:
			for how in ["mend", "triage", "supporter king", "dragon land"]:
				if (how == "triage" and f != IRON) or (how == "dragon land" and f != DRG) or (how == "supporter king" and state in KINGS):
					continue
				var s := duel(f, IRON)
				s.players[0].ap = 9
				if how == "supporter king":
					s.make_hero(s.king_of(0), "Supporter")
				var helper := s.add_hero(0, "Pawn", "Supporter", sq("f3")) if how == "triage" else null
				var u := put(s, 0, state, sq("d3"))
				if state == "megamech":
					u.parts = [{"role": "Tanker", "hp": 2, "max": 3, "trap": ""}, {"role": "Archer", "hp": 1, "max": 3, "trap": ""}]
				var gap: int = u.max_hp - u.hp if state != "megamech" else 3
				var before := u.hp + parts_hp(u)
				var what := "%s on %s of %s" % [how, state, f]
				var n: int = {"mend": 3, "triage": 2, "supporter king": 1, "dragon land": 1}[how]
				match how:
					"mend", "triage":
						var can := play(s, "mend", u.pos) if how == "mend" else use(s, helper, "triage", u.pos)
						eq(can, gap > 0, what + " only if it is hurt")
					"dragon land":
						s.shape_land(0, "home")
						pass_turns(s, 2)
					_:
						pass_turns(s, 2)
						if u.form != "hero":
							n = 0  # it says "heroes"
				eq(u.hp + parts_hp(u) - before, mini(n, gap), what)

func test_c5_shields() -> void:
	for f in ALLIES:
		for state in ALLIES[f]:
			for how in ["aegis", "fortify", "blessing", "rune_ward", "dragonscale"]:
				if (how == "fortify" and f != IRON) or (how in ["blessing", "dragonscale"] and f != DRG):
					continue
				var s := duel(f, IRON)
				var helper := s.add_hero(0, "Pawn", "Tanker" if how == "fortify" else "Supporter", sq("e4"))
				var u := put(s, 0, state, sq("d3"))
				var had := u.shield
				var can := true
				match how:
					"fortify": use(s, helper, how)
					"blessing": can = use(s, helper, how, u.pos)
					_:
						can = play(s, how, u.pos)
						if how != "aegis":
							pass_turns(s, 2)
							had = 0
				var what := "%s on %s of %s" % [how, state, f]
				var n: int = 2 if how == "aegis" else 1
				if how == "blessing" and state in ["egg", "bare egg"]:
					eq([can, u.timer], [true, 5], what + ": an egg hatches sooner")
					continue
				if state in BARE:
					if how != "fortify":
						no(can, what + ": must not be possible, he gets no shield")
					continue
				if can or how == "fortify":
					eq(u.shield, had + n, what)

func test_c5_shields_add_up_to_4() -> void:
	var s := duel()
	var u := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	for i in 3:
		s.players[0].ap = 3
		play(s, "aegis", sq("d4"))
	eq(u.shield, 4, "4 at most")
	no(play(s, "aegis", sq("d4")), "a full shield takes no more")

func test_c6_one_more_move() -> void:
	# Text of Haste: "A piece that has already moved can move or attack again."
	for f in ALLIES:
		for state in ALLIES[f]:
			var s := duel(f, IRON)
			var u := put(s, 0, state, sq("d3"))
			u.acted = true
			var able: bool = not MoveFunctions.options(s, u).moves.is_empty() and u.stunned == 0
			eq(play(s, "haste", u.pos), able, "haste on %s of %s" % [state, f])
			eq(s.can_act(u) and able, able, "and it can move: %s of %s" % [state, f])

func test_c6_haste_is_not_for_pieces_that_have_just_arrived() -> void:
	# Panel and Glossary: "Can act from the next turn on."
	var s := duel(ELD)
	var h := s.spawn_helling(0, sq("d4"))
	no(play(s, "haste", sq("d4")), "a new Helling")
	s = duel(IRON)
	s.players[0].ap = 9
	play(s, "conscription", sq("d4"))
	no(play(s, "haste", sq("d4")), "a new Pawn")
	s = duel(ELD)
	s.add_hero(0, "Pawn", "Archer", sq("e4"))
	h = s.add_piece(1, "Rook", sq("d5"))
	h.infection = 2
	play(s, "infest", sq("d5"))
	no(play(s, "haste", sq("d5")), "a new Thrall")

func test_c6_overdrive_and_stim() -> void:
	for state in ["hero", "hurt", "shielded", "infected", "stunned", "big", "hero king"]:
		for how in ["overdrive", "stim"]:
			var s := duel()
			var u := put(s, 0, state, sq("d3"))
			var able: bool = state in ["hero", "shielded", "infected", "big"] or (how == "stim" and state == "hero king")
			var hp := u.hp
			var can := play(s, "overdrive", u.pos) if how == "overdrive" else use(s, u, "stim")
			eq(can, able, "%s on %s" % [how, state])
			if able:
				eq([hp - u.hp, u.shield, u.extra], [0 if state == "hero king" else 1, 2 if state == "shielded" else 0, 1], "%s on %s: HP, not the shield" % [how, state])

func test_c7_traps_against_every_attacker() -> void:
	for trap in ["", "spike_trap", "minefield", "backdraft", "spore_sac", "counter_sigil", "emp", "thorn_mail"]:
		for state in STATES:
			if state in ["building", "egg", "bare egg", "stunned"]:
				continue
			var s := duel(ELD, IRON)
			var u := put(s, 0, state, sq("d4") if state != "megamech" else sq("d3"))
			var h := s.add_hero(1, "Pawn", "Tanker", sq("d5"))
			h.hp = 9
			h.max_hp = 9
			if trap == "thorn_mail":
				h.items = [trap]
			elif trap != "":
				h.slots = [trap]
			var ways: Array = MoveFunctions.options(s, u).attacks.filter(func(c): return h in MoveFunctions.victims(s, u, c))
			if ways.is_empty():
				h.pos = sq("d5")
				s.place(h, sq("e6") if state in ["plain", "armed", "thrall"] else sq("d5"))
				ways = MoveFunctions.options(s, u).attacks
			var what := "%s attacks into %s" % [state, trap if trap != "" else "nothing"]
			yes(not ways.is_empty(), what + " is possible")
			if ways.is_empty():
				continue
			var near_it: bool = s.units_dist(u, h) == 1
			var n: int = {"spike_trap": 2, "minefield": 2, "backdraft": 1 if near_it else 0, "thorn_mail": 1}.get(trap, 0)
			var want := life_after(u, state, n)
			var damage := s.damage_of(u)
			yes(s.apply({"t": "move", "id": u.id, "to": ways[0]}), what)
			var lost := 9 - h.hp
			if trap == "spore_sac":
				if u.side == 0 and state in ["plain", "armed", "hero", "hurt", "shielded", "big", "host"]:
					eq(u.infection, 2, what + ": infected")
				if state == "infected":
					eq([u.side, lost], [1, 0], what + ": changes sides before it strikes")
					continue
			else:
				eq(life(s, u), want, what + ": what is left of it")
			if trap in ["counter_sigil", "emp"]:
				eq(lost, 0, what + ": no damage")
				if trap == "emp":
					eq(u.stunned, 2, what + ": stunned")
			elif want == "gone" and trap != "thorn_mail":
				eq(lost, 0, what + ": dead before it strikes")
			elif state != "flock":
				eq(lost, damage, what + ": then the attack")

func test_c7_a_flock_strikes_with_what_a_trap_has_left_of_it() -> void:
	# Glossary: 2 damage from 2 Hellings on. "The attacker takes 2 damage FIRST."
	var s := duel(ELD, IRON)
	var u := put(s, 0, "flock", sq("d4"))
	var h := s.add_hero(1, "Pawn", "Tanker", sq("d5"))
	h.slots = ["spike_trap"]
	go(s, "d4", "d5")
	eq([u.offsets.size(), h.max_hp - h.hp], [1, 1], "1 Helling is left and deals 1")

func test_c7_guards() -> void:
	for state in STATES:
		if state in ["building"]:
			continue
		var s := duel(ELD, IRON)
		var u := put(s, 1, state, sq("d5"))
		var by := s.add_hero(0, "Pawn", "Archer", sq("d4"))
		var g := hero(s, 1, IRON, "Pawn", "Tanker", sq("e4"))
		var want := life(s, u)
		go(s, "d4", "d5")
		eq([life(s, u), g.max_hp - g.hp], [want, 1], "the guard takes the hit for " + state)
		go(s, "d4", "d5")
		by.acted = false
		s.players[0].ap = 3
		go(s, "d4", "d5")
		eq(g.max_hp - g.hp, 1, "but only one: " + state)

func test_c7_a_stunned_tanker_does_not_guard() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d1"))
	s.add_piece(1, "Rook", sq("d5"))
	var g := s.add_hero(1, "Pawn", "Tanker", sq("e5"))
	g.stunned = 1
	go(s, "d1", "d5")
	eq(g.max_hp - g.hp, 0, "it takes no hit")
	yes("guard" in Glossary.find("Stunned").text, "and the glossary says so")

func test_c7_no_thorns_with_a_guard() -> void:
	var s := duel()
	var by := s.add_hero(0, "Pawn", "Archer", sq("d4"))
	var t := s.add_piece(1, "Rook", sq("d5"))
	t.items = ["thorn_mail"]
	s.add_hero(1, "Pawn", "Tanker", sq("e5"))
	go(s, "d4", "d5")
	eq(by.max_hp - by.hp, 0, "the thorns have not been touched")
	yes("Bodyguard" in GameData.cards.thorn_mail.text, "and the card says so")

func test_c7_royal_switch() -> void:
	# "When your King is attacked within 2 squares of this hero: it swaps places with him and takes the hit."
	for state in ["king", "hero king", "egg", "bare egg", "dragoneye"]:
		var s := duel(IRON, DRG)
		var k := put(s, 1, state, sq("d5"))
		var h := s.add_hero(1, "Pawn", "Fighter", sq("f5"))
		h.slots = ["royal_switch"]
		s.add_piece(0, "Rook", sq("d1"))
		go(s, "d1", "d5")
		eq([k.pos, h.pos, h.max_hp - h.hp], [sq("f5"), sq("d5"), 1], state)

func test_c7_a_large_attacker_hits_nobody_twice() -> void:
	var s := duel(IRON, IRON)
	var u := s.add_hero(0, "Rook", "Fighter", sq("d3"))
	var k := put(s, 1, "king", sq("d6"))
	var h := s.add_hero(1, "Pawn", "Tanker", sq("e6"))
	h.slots = ["royal_switch"]
	var ways: Array = MoveFunctions.options(s, u).attacks.filter(func(c): return MoveFunctions.victims(s, u, c).size() == 2)
	yes(not ways.is_empty(), "it can hit both")
	s.apply({"t": "move", "id": u.id, "to": ways[0]})
	eq([h.max_hp - h.hp, s.winner], [2, -1], "one hit of 2, the King lives")
	yes(k != null, "")

func test_c7_a_stopped_attack_of_a_large_piece_stops_completely() -> void:
	# "When attacked: the attack does nothing."
	for trap in ["counter_sigil", "emp"]:
		var s := duel()
		var u := s.add_hero(0, "Rook", "Fighter", sq("d3"))
		var a := s.add_hero(1, "Pawn", "Fighter", sq("d6"))
		var b := s.add_hero(1, "Pawn", "Fighter", sq("e6"))
		a.slots = [trap]
		var ways: Array = MoveFunctions.options(s, u).attacks.filter(func(c): return MoveFunctions.victims(s, u, c).size() == 2)
		s.apply({"t": "move", "id": u.id, "to": ways[0]})
		eq([a.max_hp - a.hp, b.max_hp - b.hp], [0, 0], trap)

## Can the piece do or suffer anything differently with this item?
func gains(s: GameState, u: UnitState, card: String) -> bool:
	var o := MoveFunctions.attack_pattern(u) != "none" and u.form != "egg"
	match card:
		"iron_sword", "rune_might", "parasite_crown", "vampire_fang":
			return o and (card != "vampire_fang" or u.max_hp > 1)
		"winged_boots", "jump_jets":
			var t := s.clone()
			for d in MoveFunctions.ALL8 + MoveFunctions.JUMPS:  # somebody to strike on half of the squares
				if (d.x + d.y) % 2 == 0 and t.is_free(u.pos + d):
					t.add_piece(1, "Rook", u.pos + d)
			var before := MoveFunctions.options(t, t.units[u.id])
			t.units[u.id].items = t.units[u.id].items + [card]
			var after := MoveFunctions.options(t, t.units[u.id])
			var more: bool = after.moves.any(func(c): return not c in before.moves) or after.attacks.any(func(c): return not c in before.attacks)
			return more and not MoveFunctions.is_rooted(u)
		"rune_ward", "dragonscale":
			return not u.is_bare_king()
	return true

func test_c8_no_card_is_wasted() -> void:
	for f in ALLIES:
		for card in GameData.cards:
			var d: Dictionary = GameData.cards[card]
			if not d.type in ["Item", "Rune"] or not d.faction in ["", f]:
				continue
			for state in ALLIES[f] + ["Queen", "Knight", "Pawn hero", "Queen hero", "building tanker"]:
				var s := duel(f)
				var u: UnitState
				match state:
					"Queen", "Knight": u = s.add_piece(0, state, sq("d4"))
					"Pawn hero": u = s.add_hero(0, "Pawn", "Archer", sq("d4"))
					"Queen hero": u = s.add_hero(0, "Queen", "Archer", sq("d4"))
					"building tanker": u = hero(s, 0, ELD, "Pawn", "Tanker", sq("d4")) if f == ELD else null
					_: u = put(s, 0, state, sq("d4"))
				if u == null:
					continue
				if gains(s, u, card):
					eq(CardRules.useless(u, card), "", "%s helps %s of %s" % [card, state, f])
					continue
				no(play(s, card, u.pos), "%s does nothing for %s of %s" % [card, state, f])
				yes(CardRules.why_not_on(s, card, u) != "", "%s on %s of %s: says why" % [card, state, f])

func test_c8_the_card_says_why_it_would_do_nothing() -> void:
	for x in [["winged_boots", IRON, "Queen", "", "It can go there already"], ["jump_jets", IRON, "Knight", "", "It jumps like this already"], ["vampire_fang", IRON, "Rook", "", "It has only 1 HP"],
			["iron_sword", ELD, "Rook", "Supporter", "It cannot attack"], ["recall", ELD, "Rook", "Tanker", "A building never moves"], ["winged_boots", ELD, "Rook", "Tanker", "A building never moves"],
			["royal_switch", ELD, "Pawn", "Tanker", "A building never moves"]]:
		var s := duel(x[1])
		var u := s.add_piece(0, x[2], sq("d4")) if x[3] == "" else s.add_hero(0, x[2], x[3], sq("d4"))
		eq(CardRules.why_not_on(s, x[0], u), x[4], "%s on %s %s" % [x[0], x[2], x[3]])
		no(play(s, x[0], u.pos), "%s cannot be played" % x[0])
	var s := duel()
	var u := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	u.shield = 4
	eq(CardRules.why_not_on(s, "aegis", u), "It has 4 shield already", "Aegis")
	u.stunned = 1
	eq(CardRules.why_not_on(s, "overdrive", u), "It is stunned", "Overdrive Stim")
	u.stunned = 0
	u.acted = true
	u.fresh = true
	eq(CardRules.why_not_on(s, "haste", u), "It can act from the next turn on", "Haste")
	eq(CardRules.why_not_on(s, "rune_ward", s.king_of(0)), "A King without scales gets no shield", "Rune of Warding")

func test_c9_who_may_use_an_ability() -> void:
	for id in ["triage", "stim", "research", "join", "assemble"]:
		for state in ["ready", "moved", "arrived", "stunned", "waiting", "no actions", "not its turn"]:
			var s := duel(AET if id == "assemble" else ELD if id == "join" else IRON)
			var u: UnitState
			match id:
				"triage": u = s.add_hero(0, "Pawn", "Supporter", sq("d4"))
				"stim": u = s.add_hero(0, "Pawn", "Fighter", sq("d4"))
				"research": u = s.add_hero(0, "Bishop", "Supporter", sq("d4"))
				"join":
					u = helling(s, 0, sq("d4"))
					helling(s, 0, sq("d5"))
				"assemble":
					u = s.king_of(0)
					for i in 3:
						s.add_hero(0, "Pawn", GameData.ROLES[i], v(2 + i, 3))
			if id == "triage":
				u.hp = 1
			u.fresh = state == "arrived"
			u.acted = state in ["moved", "arrived"]
			u.stunned = 1 if state == "stunned" else 0
			u.cooldowns = {id: 1} if state == "waiting" else {}
			if state == "no actions":
				s.players[0].ap = 0
			elif state == "not its turn":
				s.turn = 1
			var able: bool = state == "ready" or (state in ["moved", "arrived"] and not id in ["research", "join"] and not (id == "stim" and state == "arrived"))
			eq(use(s, u, id), able, "%s, %s" % [id, state])
			var why: Array = s.skill_list(u).filter(func(k): return k.id == id)
			if not able and state != "ready" and not why.is_empty():
				yes(why[0].why_not != "", "%s, %s: says why" % [id, state])

func test_c10_a_king_does_what_his_ability_says() -> void:
	for id in ["fortify", "roar", "magnet"]:
		var f: String = {"fortify": IRON, "roar": DRG, "magnet": AET}[id]
		var s := duel(f)
		var k := hero(s, 0, f, "King", "Tanker", sq("d3"))
		var t := s.add_piece(1, "Rook", sq("d6"))
		var text := text_of(s, k, id)
		use(s, k, id, k.pos if id != "magnet" else t.pos)
		eq(k.shield, maxi(0, number(text, "(\\d+) shield for itself")), "%s: %s" % [id, text])

func test_c10_a_tanker_king_does_not_guard_and_the_card_says_so() -> void:
	var s := duel()
	s.add_piece(1, "Rook", sq("d8"))
	s.add_piece(0, "Rook", sq("d4"))
	s.place(s.king_of(0), sq("e4"))
	s.make_hero(s.king_of(0), "Tanker")
	s.turn = 1
	go(s, "d8", "d4")
	eq(s.unit_at(sq("d4")).side, 1, "his neighbour is dead")
	for f in GameData.FACTIONS:
		yes("A King" in GameData.card_text("rite_tanker", f), "Tanker Rite, " + f)
	for role in ["supporter", "archer", "fighter"]:
		yes("King" in GameData.card_text("rite_" + role, ELD), "Eldritch %s Rite" % role)

func test_c10_a_supporter_king_gives_mana() -> void:
	var s := duel()
	var k := s.king_of(0)
	s.make_hero(k, "Supporter")
	s.players[0].max_mana = 3
	pass_turns(s, 2)
	eq(s.players[0].mana, 5, "as the card says")
	yes("mana" in panel(s, k), "and as his panel says")

func test_c10_an_aether_king_collects_scrap() -> void:
	var s := duel(AET)
	var k := s.king_of(0)
	s.make_hero(k, "Fighter")
	s.scrap = {sq("a2"): 3}
	go(s, "a1", "a2")
	eq([k.evolved, k.hp], [true, 1], "he evolves too")
	yes("volve" in panel(s, k), "his panel says so")

func test_c11_large_heroes_push_like_small_ones() -> void:
	# Every enemy that shares an edge with the body and has a free square behind it.
	for at in ["d4", "a2", "g2", "a7", "g7"]:
		for from_side in MoveFunctions.ORTHO:
			var s := duel(DRG)
			s.place(s.king_of(0), sq("e1") if at != "d4" else sq("a8"))
			var h := s.add_hero(0, "Rook", "Tanker", sq(at))
			for c in s.cells_of(h):
				var there: Vector2i = c + from_side
				if s.is_free(there) and s.is_free(there + from_side):
					var t := s.clone()
					var foe := t.add_piece(1, "Rook", there)
					t.players[0].ap = 3
					use(t, t.units[h.id], "roar")
					eq(foe.pos, there + from_side, "hero on %s pushes %s" % [names(s.cells_of(h)), names([there])])

func test_c11_a_flock_at_the_edge_that_loses_a_member() -> void:
	# The attacker is hurt by thorns and moves in: it must stay on the board, 1 square further.
	var lost := 0
	var outside := 0
	for shape in [[v(0, 0), v(1, 0), v(0, 1)], [v(0, 0), v(1, 0), v(1, 1)], [v(0, 0), v(0, 1), v(1, 1)], [v(0, 0), v(1, 0)], [v(0, 0), v(0, 1)], [v(0, 0), v(1, 0), v(2, 0), v(0, 1)]]:
		for d in MoveFunctions.ALL8:
			for x in 8:
				for y in range(1, 7):
					var s := duel(ELD, IRON)
					s.place(s.king_of(0), sq("h1"))
					var u := helling(s, 0, sq("a1"))
					s.grid.erase(u.pos)
					u.pos = v(x, y)
					u.offsets = shape
					u.hp = shape.size()
					var cells := s.cells_of(u)
					if cells.any(func(c): return not s.is_free(c) or not s.tiles.has(c + d)):
						s.units.erase(u.id)
						continue
					s.rebuild_grid()
					var edge: Array = cells.filter(func(c): return not c + d in cells and s.is_free(c + d))
					if edge.is_empty():
						continue
					var t := s.add_piece(1, "Pawn", edge[0] + d)
					t.items = ["thorn_mail"]
					if not s.apply({"t": "move", "id": u.id, "to": u.pos + d}):
						continue
					if s.units.has(u.id):
						var there := s.cells_of(u)
						if there.any(func(c): return not s.tiles.has(c)):
							outside += 1
							if outside == 1:
								eq(there, "on the board", "flock on %s goes %s" % [names(cells), d])
						if there.any(func(c): return not s.tiles.has(c) or not c - d in cells):
							lost += 1
							if lost < 4:
								eq(names(there), "part of " + names(cells.map(func(c): return c + d)), "flock on %s goes %s" % [names(cells), d])
	eq([lost, outside], [0, 0], "wrong places in all, and outside of the board")

func test_c12_a_piece_that_changes_sides_by_its_own_ability_stops() -> void:
	# 3 dying Virus hosts turn whoever kills them. The 4th piece is a friend by then.
	var s := duel(DRG, ELD)
	var h := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	for c in ["c5", "d5", "e5"]:
		s.add_hero(1, "Pawn", "Archer", sq(c)).hp = 1
	var last := s.add_piece(1, "Rook", sq("e4"))
	use(s, h, "claw_sweep")
	eq(h.side, 1, "it has changed sides")
	yes(s.units.has(last.id), "and does not strike its new friend")

func test_c12_dead_attackers_do_not_move_in() -> void:
	var s := duel()
	s.add_piece(0, "Rook", sq("d1"))
	var t := s.add_piece(1, "Rook", sq("d5"))
	t.items = ["thorn_mail"]
	go(s, "d1", "d5")
	eq([s.unit_at(sq("d1")), s.unit_at(sq("d5"))], [null, null], "both die")

func test_c12_a_promoted_hero_is_a_whole_queen_hero() -> void:
	for f in GameData.FACTIONS:
		for role in GameData.ROLES:
			var s := duel(f)
			s.place(s.king_of(1), sq("h5"))
			var h := s.add_hero(0, "Pawn", role, sq("d7"))
			if MoveFunctions.is_rooted(h):
				continue
			go(s, "d7", "d8")
			var like := duel(f).add_hero(0, "Queen", role, sq("d4"))
			eq([h.base, h.max_hp, h.offsets.size()], ["Queen", like.max_hp, like.offsets.size()], "%s %s: base, HP, squares" % [f, role])
			eq(s.cells_of(h).filter(func(c): return s.unit_at(c) != h or not s.tiles.has(c)), [], "it really stands there")

func test_c12_a_promoted_hero_without_room_stays_small() -> void:
	var s := duel(ELD)
	var h := s.add_hero(0, "Pawn", "Fighter", sq("d7"))
	for c in ["c8", "e8", "c7", "e7"]:
		s.add_piece(1, "Rook", sq(c))
	s.add_piece(1, "Rook", sq("d6"))
	s.place(s.king_of(1), sq("h5"))
	go(s, "d7", "d8")
	eq([h.base, h.pos], ["Queen", sq("d8")], "promoted")
	yes(h.offsets.size() in [1, 2] and s.cells_of(h).all(func(c): return s.unit_at(c) == h), "and nobody is run over")

func test_c12_thinking_ahead_does_not_move_the_pieces() -> void:
	# The computer tries moves on copies that share their pieces. A growing hero pushes friends aside.
	var s := duel(ELD)
	s.add_hero(0, "Pawn", "Fighter", sq("d7"))
	var mates: Array = ["c8", "e8"].map(func(c): return s.add_piece(0, "Rook", sq(c)))
	s.place(s.king_of(1), sq("h5"))
	var t := s.clone_light()
	t.apply({"t": "move", "id": s.unit_at(sq("d7")).id, "to": sq("d8")})
	eq(mates.map(func(m): return m.pos), [sq("c8"), sq("e8")], "they stand where they stood")

func test_c12_equipment_of_a_king_survives_the_mech() -> void:
	var s := duel(AET)
	var k := s.king_of(0)
	k.items = ["winged_boots"]
	for i in 3:
		s.add_hero(0, "Pawn", GameData.ROLES[i], v(2 + i, 3))
	use(s, k, "assemble")
	for i in 3:
		s.hit(k, 9, "attack", null, k.pos)
	eq([k.form, k.items], ["normal", ["winged_boots"]], "he climbs out with what he had")

func test_c12_what_the_king_carries_does_nothing_inside_the_mech() -> void:
	var s := duel(AET)
	var k := s.king_of(0)
	s.make_hero(k, "Fighter")
	k.items = ["iron_sword"]
	k.slots = ["spike_trap", "rune_might"]
	for i in 3:
		s.add_hero(0, "Pawn", GameData.ROLES[i], v(2 + i, 3))
	use(s, k, "assemble")
	eq([s.damage_of(k), k.items, k.slots], [2, [], []], "its own 2 damage")
	eq(s.clone_seen_by(1, 1).king_of(0).stowed, ["iron_sword", "rune_might"], "the enemy does not hear of the trap")
	for i in 3:
		s.hit(k, 9, "attack", null, k.pos)
	eq([k.form, k.items, k.slots, k.stowed], ["hero", ["iron_sword"], ["spike_trap", "rune_might"], []], "all of it is back")

func test_c12_a_stunned_helling_does_not_wake_by_joining() -> void:
	var s := duel(ELD)
	var a := helling(s, 0, sq("d4"))
	helling(s, 0, sq("e4")).stunned = 1
	use(s, a, "join")
	no(s.can_act(a) and a.offsets.size() == 2, "a flock with a stunned member")

func test_c12_recall_moves_no_building() -> void:
	# "It never moves again."
	var s := duel(ELD)
	var h := s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	no(play(s, "recall", sq("d4")), "Recall")
	eq(h.pos, sq("d4"), "it stays")
	s = duel(ELD)
	h = s.add_hero(0, "Pawn", "Tanker", sq("d4"))
	no(play(s, "winged_boots", sq("d4")), "Winged Boots")
	no(play(s, "royal_switch", sq("d4")), "Royal Switch")
