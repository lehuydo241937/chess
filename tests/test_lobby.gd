extends TestCase

var box := {}
var lobby: Lobby

func _init() -> void:
	lobby = Lobby.new()
	lobby.send = func(who: int, m: Dictionary): box.get_or_add(who, []).append(Wire.unpack(Wire.pack(m)))

func last(who: int) -> Dictionary:
	return box[who][-1] if box.has(who) and not box[who].is_empty() else {}

func ask(who: int, want: String, more := {}) -> void:
	var m := {"t": "play", "want": want, "version": Wire.version(), "faction": IRON, "style": "Technology Advancing", "time": 60}
	m.merge(more, true)
	lobby.hear(who, m)

func pair(more := {}, other := {}) -> Array:
	ask(1, "open", more)
	ask(2, "join", {"code": last(1).code, "faction": DRG, "style": "Wings and Claws"}.merged(other, true))
	return [1, 2] if last(1).side == 0 else [2, 1]

func act(who: int, a: Dictionary) -> void:
	lobby.hear(who, {"t": "do", "a": a})

func real() -> GameState:
	return lobby.matches()[0]

func test_a_room_is_opened_and_joined_with_its_code() -> void:
	ask(1, "open")
	eq(last(1).t, "wait", "waiting")
	eq(last(1).code.length(), Lobby.CODE_LENGTH, "a short code")
	ask(2, "join", {"code": " " + last(1).code.to_lower() + " ", "faction": DRG, "style": "Wings and Claws"})
	eq([last(1).t, last(2).t], ["start", "start"], "both start")
	eq([last(1).side, last(2).side].count(0), 1, "one has White")
	var white := 1 if last(1).side == 0 else 2
	eq(last(1).factions, [IRON, DRG] if white == 1 else [DRG, IRON], "everybody plays their own faction")
	eq(last(2).factions, last(1).factions, "and both know it")
	eq(last(1).time, 60, "the room decides about the time")
	no(last(1).token == last(2).token, "each has a key of their own")

func test_a_wrong_code_opens_nothing() -> void:
	ask(1, "open")
	ask(2, "join", {"code": "????"})
	eq(last(2), {"t": "no", "why": "code"}, "no such room")
	ask(2, "join", {"code": 7})
	eq(last(2), {"t": "no", "why": "code"}, "not even a code")

func test_a_full_room_takes_nobody_else() -> void:
	pair()
	ask(3, "join", {"code": box[1][0].code})
	eq(last(3).why, "code", "too late")

func test_strangers_are_put_together() -> void:
	ask(1, "any", {"time": 180})
	eq([last(1).t, last(1).code], ["wait", ""], "nobody there yet")
	ask(2, "open")
	eq(last(2).t, "wait", "a room for a friend stays closed to strangers")
	ask(3, "any", {"time": 180})
	eq([last(1).t, last(3).t], ["start", "start"], "the next one is the opponent")
	eq([last(1).time, last(3).time], [180, 180], "with the time both want")

func test_strangers_want_the_same_time() -> void:
	ask(1, "any", {"time": 0})
	ask(2, "any", {"time": 60})
	eq([last(1).t, last(2).t], ["wait", "wait"], "these two do not")
	lobby.hear(1, {"t": "change", "faction": ELD, "style": "The Virus", "time": 60})
	eq([last(1).t, last(2).t], ["start", "start"], "until one of them changes it")
	eq([last(1).time, lobby.matches().size()], [60, 1], "one match with that time")
	yes(ELD in last(2).factions and IRON in last(2).factions, "with the decks of both")
	ask(3, "any", {"time": 0})
	eq(last(3).t, "wait", "nobody is left behind")

func test_any_time_goes_with_every_other() -> void:
	ask(1, "any", {"time": 0})
	ask(2, "any", {"time": Lobby.ANY})
	eq([last(1).t, last(1).time, last(2).time], ["start", 0, 0], "the one with a wish decides")
	ask(3, "any", {"time": Lobby.ANY})
	ask(4, "any", {"time": 180})
	eq([last(3).time, last(4).time], [180, 180], "whoever came first")
	ask(5, "any", {"time": Lobby.ANY})
	ask(6, "any", {"time": Lobby.ANY})
	eq([last(5).time, last(6).time], [120, 120], "nobody has a wish: the usual one")
	ask(7, "any", {"time": 60})
	ask(8, "any", {"time": 180})
	lobby.hear(8, {"t": "change", "faction": ELD, "style": "The Virus", "time": Lobby.ANY})
	eq([last(7).time, last(8).time], [60, 60], "also when the wish is given up later")

func test_the_host_decides_and_a_guest_who_minds_is_asked() -> void:
	ask(1, "open", {"time": 180})
	var code: String = last(1).code
	ask(2, "join", {"code": code, "time": 60, "strict": true})
	eq(last(2), {"t": "no", "why": "time", "time": 180}, "told what is played here")
	eq(last(1).t, "wait", "and the room stays open")
	lobby.hear(1, {"t": "change", "faction": IRON, "style": "Technology Advancing", "time": 120})
	ask(2, "join", {"code": code, "time": 180, "strict": true})
	eq(last(2), {"t": "no", "why": "time", "time": 120}, "changed in the meantime: asked again")
	ask(2, "join", {"code": code, "time": 120, "strict": true})
	eq([last(1).t, last(2).time], ["start", 120], "agreed")

func test_a_guest_who_does_not_mind_just_comes_in() -> void:
	ask(1, "open", {"time": 0})
	ask(2, "join", {"code": last(1).code, "time": Lobby.ANY, "strict": true})
	eq([last(2).t, last(2).time], ["start", 0], "the time of the host")
	ask(3, "open", {"time": Lobby.ANY})
	ask(4, "join", {"code": last(3).code, "time": 60, "strict": true})
	eq([last(3).time, last(4).time], [60, 60], "a host who does not mind takes that of the guest")
	ask(5, "open", {"time": 180})
	ask(6, "join", {"code": last(5).code, "time": 60})
	eq([last(6).t, last(6).time], ["start", 180], "a game from before this rule cannot ask")

func test_a_strange_time_becomes_the_usual_one() -> void:
	ask(1, "any", {"time": 7})
	ask(2, "any", {"time": 120})
	eq([last(1).t, last(2).time], ["start", 120], "2 minutes")

func test_an_older_game_is_told_so() -> void:
	ask(1, "open", {"version": "old"})
	eq(last(1), {"t": "no", "why": "version"}, "must be updated")

func test_nonsense_is_turned_away() -> void:
	ask(1, "open", {"faction": "Pirates"})
	eq(last(1), {"t": "no", "why": "deck"}, "no such faction")
	ask(1, "open", {"style": "The Virus"})
	eq(last(1), {"t": "no", "why": "deck"}, "a deck of somebody else")
	ask(1, "open", {"faction": 3, "style": []})
	eq(last(1), {"t": "no", "why": "deck"}, "not even words")
	for m in [{}, {"t": 5}, {"t": "back"}, {"t": "back", "token": 5}, {"t": "do"}, {"t": "do", "a": "x"}, {"t": "quit"}, {"t": "change"}, {"t": "dance"}]:
		lobby.hear(9, m)
	eq(lobby.matches(), [], "and nothing has happened")

func test_the_deck_can_still_be_changed_while_waiting() -> void:
	ask(1, "open")
	lobby.hear(1, {"t": "change", "faction": ELD, "style": "The Virus", "time": 180})
	ask(2, "join", {"code": last(1).code})
	yes(ELD in last(2).factions, "the new one: %s" % [last(2).factions])
	eq(last(2).time, 180, "and the new time")

func test_whoever_stops_waiting_is_gone() -> void:
	ask(1, "open")
	var code: String = last(1).code
	lobby.hear(1, {"t": "quit"})
	ask(2, "join", {"code": code})
	eq(last(2).why, "code", "the room is closed")
	ask(3, "any")
	lobby.leave(3)
	ask(4, "any")
	eq(last(4).t, "wait", "nobody is put together with somebody who has left")

func test_nobody_can_try_out_room_codes() -> void:
	var gone: Array = []
	lobby.drop = func(who): gone.append(who)
	ask(1, "open")
	for i in 2:
		ask(2, "join", {"code": "????"})
	eq(gone, [], "a slip is allowed")
	ask(2, "join", {"code": "????"})
	eq([last(2).why, gone], ["code", [2]], "whoever guesses has to go")
	lobby.leave(2)
	gone.clear()
	for i in 3:
		lobby.hear(3, {"t": "back", "token": "x"})
	eq(gone, [3], "the same with the key of somebody else")

func test_whoever_only_sends_forbidden_moves_has_to_go() -> void:
	var gone: Array = []
	lobby.drop = func(who): gone.append(who)
	var p := pair()
	var bad := {"t": "move", "id": 999, "to": sq("e4")}
	for i in Lobby.MISTAKES - 1:
		act(p[0], bad)
	act(p[0], {"t": "move", "id": real().unit_at(sq("e2")).id, "to": sq("e4")})
	for i in Lobby.MISTAKES - 1:
		act(p[0], bad)
	eq(gone, [], "a real move makes up for it")
	act(p[0], bad)
	eq(gone, [p[0]], "but not for ever")

func test_the_shuffle_cannot_be_worked_out() -> void:
	var p := pair()
	var s := real()
	yes(s.luck.length() >= 32, "128 bits, and not one of a billion")
	for who in p:
		no(s.luck in str(box[who]), "nobody is told")
	var kept: Array = []
	lobby.keep = func(r): kept.append(r)
	var pawn := s.unit_at(sq("e2"))
	act(p[0], {"t": "move", "id": pawn.id, "to": sq("e4")})
	act(p[0], {"t": "end"})
	var log: Dictionary = JSON.parse_string(JSON.stringify(kept[-1]))
	var again := GameState.new_match(log.sides.map(func(x): return x.faction), log.sides.map(func(x): return x.deck), int(log.seed), log.luck)
	for m in log.moves:
		yes(again.apply(MatchLog.action(m.do)), "played again from the log of the server")
	eq([again.players[0].hand, again.players[1].hand, again.players[1].deck], [s.players[0].hand, s.players[1].hand, s.players[1].deck], "with the same cards")
	lobby.hear(p[0], {"t": "quit"})
	pair()
	no(real().luck == s.luck, "every match has its own")

func test_asking_twice_opens_one_room() -> void:
	ask(1, "open")
	var first: String = last(1).code
	ask(1, "any")
	ask(2, "join", {"code": first})
	eq(last(2).why, "code", "the first is closed")

func test_a_room_does_not_wait_forever() -> void:
	ask(1, "open")
	lobby.tick(Lobby.WAIT - 1.0)
	eq(last(1).t, "wait", "still open")
	lobby.tick(2.0)
	eq(last(1), {"t": "no", "why": "waited"}, "closed")

func test_the_server_can_be_full() -> void:
	for i in Lobby.ROOMS:
		ask(100 + i, "open")
	ask(1, "open")
	eq(last(1), {"t": "no", "why": "full"}, "no more rooms")

func test_a_move_reaches_both() -> void:
	var p := pair()
	var pawn := real().unit_at(sq("e2"))
	act(p[0], {"t": "move", "id": pawn.id, "to": sq("e4")})
	for who in p:
		eq([last(who).t, last(who).action.to], ["did", sq("e4")], "told")
		eq(Wire.open(last(who).state).unit_at(sq("e4")).id, pawn.id, "it stands there")
		yes(last(who).events.any(func(e): return e.e == "move"), "and how it got there")

func test_only_the_one_whose_turn_it_is_may_act() -> void:
	var p := pair()
	var theirs := real().unit_at(sq("e7"))
	var before: int = box[p[0]].size()
	act(p[1], {"t": "move", "id": theirs.id, "to": sq("e5")})
	eq(last(p[1]).t, "refused", "not their turn")
	eq(box[p[0]].size(), before, "the other hears nothing of it")
	act(p[0], {"t": "move", "id": theirs.id, "to": sq("e5")})
	eq(last(p[0]).t, "refused", "not their piece")
	act(p[0], {"t": "move", "id": real().unit_at(sq("e2")).id, "to": sq("e7")})
	eq(last(p[0]).t, "refused", "not a legal move")
	act(p[0], {"t": "card", "card": "wyrmfire", "to": sq("e7")})
	eq(last(p[0]).t, "refused", "not in the hand")
	eq(real().turn_number * 10 + real().turn, 10, "nothing has changed")
	yes(last(p[0]).has("state"), "whoever is refused gets the match as it is")

func test_a_trap_is_not_told_to_the_enemy() -> void:
	var seen := {}
	for attempt in 64:
		var p := pair()
		var s := real()
		var enemy := s.players[1]
		if not seen.has(enemy.style):
			seen[enemy.style] = true
			enemy.hand = enemy.hand.filter(func(c): return c != "spike_trap")
			enemy.deck = enemy.deck.filter(func(c): return c != "spike_trap")
			enemy.discard = enemy.discard.filter(func(c): return c != "spike_trap")
			s.add_hero(0, "Rook", "Tanker", sq("d4"))
			s.players[0].hand = ["spike_trap"]
			s.players[0].mana = 9
			act(p[0], {"t": "card", "card": "spike_trap", "to": sq("d4")})
			eq(last(p[0]).action.card, "spike_trap", "their own")
			eq(last(p[1]).action.card, "", "a card, face down")
			no("spike_trap" in str(last(p[1])), "not a word about it: %s" % str(last(p[1]).events))
			eq(Wire.open(last(p[1]).state).players[0].hidden_traps, 1, "but that there is one")
		lobby.hear(p[0], {"t": "quit"})
		if seen.size() == 2:
			break
	yes(seen.has("Technology Advancing") and seen.has("Wings and Claws"), "both enemy decks were tested")

func test_a_whole_match_by_chance() -> void:
	var p := pair()
	var s := real()
	var r := RandomNumberGenerator.new()
	r.seed = 8
	var steps := 0
	while s.winner == -1 and not s.is_draw and steps < 900:
		var side := s.turn
		var seen := Wire.open(last(p[side]).state)
		if steps % 25 == 0:
			eq(seen.actions(), s.actions(), "the player can do what the rules allow, step %d" % steps)
		var all := seen.actions()
		var hits := all.filter(func(a): return a.has("hit"))
		act(p[side], {"t": "end"} if all.is_empty() or r.randf() < 0.1 else (hits if not hits.is_empty() else all)[r.randi() % (hits if not hits.is_empty() else all).size()])
		eq(last(p[side]).t, "did", "nothing is refused")
		if not failures.is_empty():
			return
		steps += 1
	yes(s.winner != -1 or s.is_draw, "it comes to an end (%d steps)" % steps)
	eq(Wire.open(last(p[0]).state).winner, s.winner, "both know who has won")
	eq(lobby.matches(), [], "and the room is empty again")

func test_the_server_ends_a_turn_that_takes_too_long() -> void:
	var p := pair({"time": 60})
	lobby.tick(60.0 + Lobby.SLACK - 1.0)
	eq(real().turn, 0, "the player's own clock comes first")
	lobby.tick(2.0)
	eq(real().turn, 1, "then the server's")
	eq([last(p[0]).t, last(p[1]).action], ["did", {"t": "end"}], "both are told")
	lobby.tick(60.0 + Lobby.SLACK - 1.0)
	eq(real().turn, 1, "the next turn has all its time")

func test_no_clock_no_end() -> void:
	pair({"time": 0})
	lobby.tick(100000.0)
	eq(real().turn, 0, "as long as they like")

func test_giving_up_loses() -> void:
	var p := pair()
	lobby.hear(p[0], {"t": "quit"})
	eq(last(p[1]), {"t": "over", "winner": 1, "why": "gave up"}, "the other wins")
	eq(last(p[0]), {"t": "over", "winner": 1, "why": "gave up"}, "and both know")
	eq(lobby.matches(), [], "it is over")

func test_a_lost_connection_can_be_picked_up_again() -> void:
	var p := pair()
	var token: String = last(p[1]).token
	lobby.leave(p[1])
	eq(last(p[0]), {"t": "away", "left": Lobby.AWAY}, "the other is told")
	act(p[0], {"t": "move", "id": real().unit_at(sq("e2")).id, "to": sq("e4")})
	eq(last(p[0]).t, "did", "and can go on")
	lobby.hear(77, {"t": "back", "token": token})
	eq([last(77).t, last(77).side, last(77).again], ["start", 1, true], "back in the seat")
	eq(Wire.open(last(77).state).unit_at(sq("e4")).base, "Pawn", "with everything that has happened")
	eq(last(p[0]), {"t": "here"}, "the other is told that too")
	act(p[0], {"t": "end"})
	act(77, {"t": "end"})
	eq(last(77).t, "did", "and it goes on")

func test_coming_back_before_the_server_has_noticed() -> void:
	var p := pair()
	lobby.hear(77, {"t": "back", "token": last(p[1]).token})
	eq(last(77).t, "start", "let in")
	lobby.leave(p[1])
	no(last(p[0]).t == "away", "nobody is missing")
	lobby.tick(Lobby.AWAY + 1.0)
	eq(lobby.matches().size(), 1, "the match goes on")

func test_whoever_stays_away_loses() -> void:
	var p := pair({"time": 0})
	lobby.leave(p[0])
	lobby.tick(Lobby.AWAY - 1.0)
	eq(lobby.matches().size(), 1, "there is some time")
	lobby.tick(2.0)
	eq(last(p[1]), {"t": "over", "winner": 1, "why": "left"}, "then it is lost")
	lobby.hear(78, {"t": "back", "token": "nothing"})
	eq(last(78), {"t": "no", "why": "gone"}, "there is nothing to come back to")

func test_an_abandoned_match_is_cleared_away() -> void:
	var p := pair({"time": 0})
	lobby.leave(p[0])
	lobby.leave(p[1])
	lobby.tick(Lobby.AWAY + 1.0)
	eq(lobby.matches(), [], "nobody is left")

func test_one_player_can_play_only_one_match() -> void:
	var p := pair()
	ask(p[0], "open")
	eq(last(p[0]).t, "start", "nothing happens")
	eq(lobby.matches().size(), 1, "still the one")

func test_the_server_writes_down_every_match() -> void:
	var kept: Array = []
	lobby.keep = func(r): kept.append(r)
	var p := pair()
	act(p[0], {"t": "move", "id": real().unit_at(sq("e2")).id, "to": sq("e4")})
	eq(kept.size(), 0, "not in the middle of a turn")
	act(p[0], {"t": "end"})
	eq([kept.size(), kept[-1].result.finished], [1, false], "after every turn, in case the server stops")
	lobby.hear(p[1], {"t": "quit"})
	var r: Dictionary = kept[-1]
	eq([r.mode, r.result, r.moves.size()], ["online", {"finished": true, "winner": "White", "how": "gave up"}, 2], "and at the end")
	eq([r.id, r.sides[0].by, r.sides[1].by], [kept[0].id, "person", "person"], "under the same number")
	eq(r.moves[0].text, "Pawn e2 to e4", "with the moves")
	p = pair({"time": 0})
	act(p[0], {"t": "end"})
	lobby.leave(p[0])
	lobby.tick(Lobby.AWAY + 1.0)
	eq(kept[-1].result, {"finished": true, "winner": "Black", "how": "left"}, "somebody stayed away")
	var before := kept.size()
	p = pair()
	lobby.hear(p[0], {"t": "quit"})
	eq(kept.size(), before, "a match without a move is none")
