## What is sent between the server and the players: only what each of them may know.
extends TestCase

## A match in the middle of things, played by chance.
func midgame(factions := [ELD, AET], steps := 160, dice := 3) -> GameState:
	var s := GameState.new_match(factions, [GameData.styles(factions[0])[0], GameData.styles(factions[1])[0]], dice)
	var r := RandomNumberGenerator.new()
	r.seed = dice
	for i in steps:
		var all := s.actions()
		var before := s.clone()
		if all.is_empty() or r.randf() < 0.12:
			s.apply({"t": "end"})
		else:
			s.apply(all[r.randi() % all.size()])
		if s.winner != -1:  # one step back: a match that still goes on
			before.events.clear()
			return before
	s.events.clear()
	return s

func sent(s: GameState, side: int) -> GameState:
	return Wire.open(Wire.unpack(Wire.pack(Wire.view(s, side))))

func test_a_match_arrives_as_it_was_sent() -> void:
	for factions in [[ELD, AET], [IRON, DRG]]:
		var s := midgame(factions)
		var t := sent(s, s.turn)
		eq([t.turn, t.turn_number, t.winner, t.is_draw, t.next_id], [s.turn, s.turn_number, s.winner, s.is_draw, s.next_id], "the match")
		eq([t.grid, t.tiles, t.scrap, t.en_passant], [s.grid, s.tiles, s.scrap, s.en_passant], "the board")
		eq(t.units.keys(), s.units.keys(), "the pieces")
		for id in s.units:
			var a: UnitState = s.units[id]
			var b: UnitState = t.units[id]
			eq([b.id, b.side, b.base, b.form, b.role, b.pos, b.offsets, b.hp, b.max_hp, b.armor, b.shield, b.infection, b.acted, b.extra, b.cooldowns, b.items, b.scrap],
				[a.id, a.side, a.base, a.form, a.role, a.pos, a.offsets, a.hp, a.max_hp, a.armor, a.shield, a.infection, a.acted, a.extra, a.cooldowns, a.items, a.scrap], "%s %d" % [a.title(), id])
		var p := s.players[s.turn]
		var q := t.players[s.turn]
		eq([q.hand, q.ap, q.mana, q.max_mana, q.sections, q.research, q.tier, q.faction, q.style], [p.hand, p.ap, p.mana, p.max_mana, p.sections, p.research, p.tier, p.faction, p.style], "the player")
		eq(t.actions(), s.actions(), "and the same can be done")

func test_nobody_is_told_the_enemys_cards() -> void:
	var s := midgame()
	s.players[0].hand = ["infest", "spore_sac"]
	s.players[0].deck = ["brood_surge", "mend", "infest"]
	s.players[0].discard = ["spore_sac"]
	var t := sent(s, 1)
	eq(t.players[0].hand, ["", ""], "two cards, nobody knows which")
	eq(t.players[0].deck, ["", "", ""], "three left")
	eq(t.players[0].discard, [""], "a trap that was played stays a secret")

func test_a_hidden_trap_is_only_counted() -> void:
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Rook", "Tanker", sq("d4"))
	s.add_hero(0, "Bishop", "Archer", sq("f4"))
	u.slots = ["rune_might", "spike_trap"]
	var t := sent(s, 1)
	eq(t.units[u.id].slots, ["rune_might"], "the rune can be seen, the trap cannot")
	eq(t.players[0].hidden_traps, 1, "that there is one is known")
	eq(sent(s, 0).units[u.id].slots, ["rune_might", "spike_trap"], "their own side sees it")
	eq(sent(s, 0).players[0].hidden_traps, 0, "and has nothing to count")
	no("spike_trap" in str(Wire.view(s, 1)), "it is nowhere in what is sent")

func test_traps_in_a_megamech_are_hidden_too() -> void:
	var s := duel(AET, DRG)
	var k := s.king_of(0)
	k.parts = [{"role": "Tanker", "hp": 3, "max": 3, "trap": "emp"}, {"role": "Archer", "hp": 3, "max": 3, "trap": ""}]
	var t := sent(s, 1)
	eq(t.king_of(0).parts.map(func(p): return p.trap), ["", ""], "not told which part")
	eq(t.players[0].hidden_traps, 1, "counted")
	eq(k.parts[0].trap, "emp", "the real match keeps it")

func test_nobody_can_look_into_the_future() -> void:
	var s := GameState.new_match([IRON, DRG], ["Technology Advancing", "Wings and Claws"], 77)
	var d := Wire.view(s, 0)
	no(d.has("rng_state"), "the dice are not sent")
	var deck: Array = sent(s, 0).players[0].deck
	var sorted: Array = s.players[0].deck.duplicate()
	sorted.sort()
	eq(deck, sorted, "their own deck comes in alphabetical order")
	no(deck == s.players[0].deck, "which is not the order it lies in")

func test_events_keep_the_same_secrets() -> void:
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Rook", "Tanker", sq("d4"))
	s.players[0].deck = ["mend"]
	play(s, "spike_trap", sq("d4"))
	s.draw(0)
	var foe := Wire.told(s.events, 1)
	eq(foe, [{"e": "card", "side": 0, "card": "", "id": 0, "to": Vector2i.ZERO}], "a card, face down")
	eq(Wire.told(s.events, 0), s.events, "their own side reads everything")
	var a := {"t": "card", "card": "spike_trap", "to": u.pos, "section": ""}
	eq(Wire.told_action(a, 0, 1), {"t": "card", "card": "", "to": Vector2i.ZERO, "section": ""}, "the action too")
	eq(Wire.told_action(a, 0, 0), a, "but not for whoever did it")
	var b := {"t": "card", "card": "mend", "to": u.pos, "section": ""}
	eq(Wire.told_action(b, 0, 1), b, "other cards are played openly")

func test_only_real_actions_get_through() -> void:
	eq(Wire.clean({"t": "move", "id": 3, "to": v(1, 2), "hit": true, "more": "x"}), {"t": "move", "id": 3, "to": v(1, 2)}, "a move")
	eq(Wire.clean({"t": "skill", "id": 3, "skill": "stim", "to": v(1, 2)}), {"t": "skill", "id": 3, "skill": "stim", "to": v(1, 2)}, "an ability")
	eq(Wire.clean({"t": "card", "card": "mend", "to": v(1, 2)}), {"t": "card", "card": "mend", "to": v(1, 2), "section": ""}, "a card")
	eq(Wire.clean({"t": "end"}), {"t": "end"}, "the end of a turn")
	for bad in [null, 5, "end", [], {}, {"t": 4}, {"t": "win"}, {"t": "move"}, {"t": "move", "id": "3", "to": v(1, 2)}, {"t": "move", "id": 3, "to": "b2"},
			{"t": "skill", "id": 3, "skill": "nuke", "to": v(1, 2)}, {"t": "skill", "id": 3, "skill": 7, "to": v(1, 2)}, {"t": "card", "card": "nuke", "to": v(1, 2)},
			{"t": "card", "card": "mend", "to": v(1, 2), "section": 4}]:
		eq(Wire.clean(bad), {}, "nonsense: %s" % [bad])

func test_broken_bytes_are_no_message() -> void:
	eq(Wire.read(PackedByteArray()), {}, "nothing")
	eq(Wire.read(PackedByteArray([1, 2, 3, 4, 5, 6, 7, 8, 9])), {}, "noise")
	eq(Wire.read(var_to_bytes("hello")), {}, "not a message")
	eq(Wire.read(var_to_bytes({"t": "quit"})), {"t": "quit"}, "a message")
	eq(Wire.unpack(PackedByteArray([1, 2, 3])), {}, "noise from the server")

func test_both_ends_know_whether_they_play_the_same_game() -> void:
	eq(Wire.version(), Wire.version(), "always the same")
	yes(Wire.version().length() >= 8, "says something")
