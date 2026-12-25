## Playing over the network, as the player sees it. The line to the server is a pretended one,
## the server at its other end is real.
extends ViewCase

class Line extends RefCounted:
	var lobby: Lobby
	var who := 0
	var inbox: Array = []
	var up := true
	func is_open() -> bool: return up
	func is_dead() -> bool: return not up
	func poll() -> Array:
		var out := inbox
		inbox = []
		return out
	func send(m: Dictionary) -> void:
		if up:
			lobby.hear(who, Wire.read(var_to_bytes(m)))
	func close() -> void:
		up = false
		lobby.leave(who)

const FRIEND := 500

var lobby := Lobby.new()
var lines: Array[Line] = []
var reachable := true
var friend := {}   ## the last thing the other player was sent
var token := ""

func _init() -> void:
	Session.instant = true
	Session.unlocked = GameData.FACTIONS.duplicate()
	Session.known = GameData.FACTIONS.duplicate()
	Session.play_online = false
	Session.any_time = false
	lobby.send = _deliver
	Online.leave()
	Online.make_line = _new_line

func _deliver(who: int, m: Dictionary) -> void:
	var copy := Wire.unpack(Wire.pack(m))
	if who == FRIEND:
		friend = copy
		token = copy.get("token", token)
		return
	for l in lines:
		if l.who == who:
			l.inbox.append(copy)

func _new_line() -> Line:
	var l := Line.new()
	l.lobby = lobby
	l.who = lines.size() + 1
	l.up = reachable
	lines.append(l)
	return l

func pump(w: MatchMonitor = null, seconds := 0.0) -> void:
	for i in 3:
		Online.step(seconds if i == 0 else 0.0)
		if w != null:
			w.listen()

func end() -> void:
	Online.leave()
	lobby = null
	lines.clear()

func befriend(more := {}) -> void:
	lobby.hear(FRIEND, {"t": "play", "want": "open", "version": Wire.version(), "faction": DRG, "style": "Wings and Claws", "time": 60}.merged(more, true))

## A match against the friend, on screen. `side` is what the player at the screen gets.
func start(side: int, time := 60) -> MatchMonitor:
	for i in 60:
		befriend({"time": time})
		Online.play("join", IRON, "Technology Advancing", time, friend.code)
		pump()
		if Online.side == side:
			break
		Online.give_up()
		pump()
		Online.leave()
	var w: MatchMonitor = load("res://scenes/world.tscn").instantiate()
	tree().root.add_child(w)
	pump(w)
	return w

func friend_does(a: Dictionary) -> void:
	lobby.hear(FRIEND, {"t": "do", "a": a})

func real() -> GameState:
	return lobby.matches()[0]

func texts(c: Node) -> Array:
	return c.find_children("*", "Label", true, false).filter(func(l): return l.is_visible_in_tree()).map(func(l): return l.text)

# --- Getting there -------------------------------------------------------

func test_opening_a_room_gives_a_code() -> void:
	Online.play("open", IRON, "Technology Advancing", 120)
	eq(Online.stage, Connection.CONNECTING, "on the way")
	pump()
	eq([Online.stage, Online.code.length()], [Connection.WAITING, Lobby.CODE_LENGTH], "a code to pass on")
	Online.change(ELD, "The Virus", 60)
	befriend({"want": "join", "code": Online.code})
	pump()
	eq(Online.stage, Connection.PLAYING, "somebody came")
	eq(Online.factions[Online.side], ELD, "with the deck that was chosen last")
	end()

func test_what_goes_wrong_is_said() -> void:
	Online.play("join", IRON, "Technology Advancing", 60, "ZZZZ")
	pump()
	eq([Online.stage, Online.problem], [Connection.OFF, "There is no open room with this code."], "wrong code")
	reachable = false
	Online.play("any", IRON, "Technology Advancing", 60)
	pump()
	eq([Online.stage, Online.problem], [Connection.OFF, "The server cannot be reached."], "no server")
	reachable = true
	Online.play("any", IRON, "Technology Advancing", 60)
	eq(Online.problem, "", "a new try, a clean slate")
	end()

func test_a_server_that_does_not_answer_is_given_up() -> void:
	reachable = false
	Online.play("any", IRON, "Technology Advancing", 60)
	Online.line = load("res://tests/silent_line.gd").new()
	pump(null, Connection.PATIENCE - 1.0)
	eq(Online.stage, Connection.CONNECTING, "patience")
	pump(null, 2.0)
	eq([Online.stage, Online.problem], [Connection.OFF, "The server cannot be reached."], "has an end")
	end()

func test_leaving_the_room_closes_it() -> void:
	Online.play("open", IRON, "Technology Advancing", 60)
	pump()
	var code := Online.code
	Online.leave()
	befriend({"want": "join", "code": code})
	eq(friend.why, "code", "nobody can come any more")
	end()

# --- The match on screen -------------------------------------------------

func test_the_match_comes_from_the_server() -> void:
	for side in 2:
		var w := start(side)
		eq(w.viewer, side, "their own side is in front")
		eq(w.state.players[side].hand, real().players[side].hand, "their own hand")
		eq(w.ui.hand_shown(), real().players[side].hand, "on screen")
		eq([w.ui.deck(1 - side).count, w.state.players[1 - side].hand.size()], [real().players[1 - side].deck.size(), 5 - side], "the enemy's cards are only counted")
		eq([w.ui.who(side), w.ui.who(1 - side)], ["You", "Enemy"], "who is who")
		no("computer" in w.ui.plate(1 - side).emblem_tip(), "the enemy is a person")
		eq(w.may_act(), side == 0, "White begins")
		eq(mismatches(w), "", "all in place")
		close(w)
		end()
		lobby = Lobby.new()
		lobby.send = _deliver

func test_a_move_is_made_by_the_server() -> void:
	var w := start(0)
	w.click_cell(sq("e2"))
	w.click_cell(sq("e4"))
	eq(real().unit_at(sq("e4")).base, "Pawn", "the server has it")
	yes(w.state.unit_at(sq("e4")) == null, "the screen waits for its word")
	no(w.may_act(), "and nothing else can be done until then")
	pump(w)
	eq(w.state.unit_at(sq("e4")).base, "Pawn", "there it is")
	yes(w.may_act(), "on we go")
	eq(w.history.size(), 1, "it is in the timeline")
	eq(mismatches(w), "", "all in place")
	close(w)
	end()

func test_the_enemys_moves_are_shown() -> void:
	var w := start(0)
	w.end_turn()
	pump(w)
	no(w.may_act(), "their turn")
	friend_does({"t": "move", "id": real().unit_at(sq("d7")).id, "to": sq("d5")})
	friend_does({"t": "move", "id": real().unit_at(sq("a7")).id, "to": sq("a6")})
	friend_does({"t": "end"})
	pump(w)
	eq([w.state.unit_at(sq("d5")).base, w.state.unit_at(sq("a6")).base], ["Pawn", "Pawn"], "both moves")
	eq(w.viewer, 0, "the view stays")
	no(w.ui.curtain_is_up(), "nobody has to look away")
	yes(w.may_act(), "their own turn again")
	eq(mismatches(w), "", "all in place")
	close(w)
	end()

func test_an_enemys_trap_stays_hidden() -> void:
	var w := start(1)
	var hero := real().add_hero(0, "Rook", "Tanker", sq("d4"))
	real().players[0].hand = ["spike_trap"]
	real().players[0].mana = 9
	friend_does({"t": "card", "card": "spike_trap", "to": hero.pos})
	pump(w)
	var told := Chronicle.seen_by(w.history[-1], w.viewer)
	eq([told.text, told.cells], ["A hidden trap on a hero", []], "that is all that is said")
	yes("Hidden traps: 1" in w.ui.plate(0).emblem_tip(), "counted: " + w.ui.plate(0).emblem_tip())
	close(w)
	end()

func test_a_whole_match_on_screen() -> void:
	var w := start(0, 0)
	var r := RandomNumberGenerator.new()
	r.seed = 21
	var match_there := real()
	var steps := 0
	while match_there.winner == -1 and not match_there.is_draw and steps < 900:
		var all := match_there.actions()
		var hits := all.filter(func(a): return a.has("hit"))
		var a: Dictionary = {"t": "end"} if all.is_empty() or r.randf() < 0.1 else (hits if not hits.is_empty() else all)[r.randi() % (hits if not hits.is_empty() else all).size()]
		if match_there.turn == 0:
			w.do(a)
		else:
			friend_does(a)
		pump(w)
		if steps % 20 == 0:
			eq(mismatches(w), "", "step %d" % steps)
		eq([w.state.turn, w.state.units.size()], [match_there.turn, match_there.units.size()], "the same match, step %d" % steps)
		if not failures.is_empty():
			break
		steps += 1
	yes(match_there.winner != -1 or match_there.is_draw, "it ends")
	eq(w.state.winner, match_there.winner, "and the screen knows how")
	close(w)
	end()

func test_what_the_server_refuses_is_taken_back() -> void:
	var w := start(0)
	real().players[0].ap = 0  # the server knows better
	w.click_cell(sq("e2"))
	w.click_cell(sq("e4"))
	pump(w)
	yes(w.state.unit_at(sq("e4")) == null, "it has not moved")
	eq([w.busy, w.state.players[0].ap], [false, 0], "the match as the server has it")
	close(w)
	end()

# --- Time ----------------------------------------------------------------

func test_the_clock_belongs_to_the_room() -> void:
	Session.turn_time = 180
	var w := start(0, 60)
	near(w.time_left(), 1.0, "a full minute")
	w.tick(15.0)
	near(w.time_left(), 0.75, "it runs")
	w.ui.open_pause()
	w.tick(15.0)
	near(w.time_left(), 0.5, "also behind the pause menu: the other one is waiting")
	w.ui.close_dialog()
	w.tick(31.0)
	pump(w)
	eq(real().turn, 1, "then the turn is over")
	near(w.time_left(), 1.0, "the enemy has a minute too")
	w.tick(30.0)
	near(w.time_left(), 0.5, "and that can be seen")
	w.tick(40.0)
	pump(w)
	eq(real().turn, 1, "but only they end it")
	eq(Session.turn_time, 180, "the own setting is left alone")
	Session.turn_time = 0
	close(w)
	end()

# --- Leaving -------------------------------------------------------------

func test_giving_up_asks_first() -> void:
	var w := start(0)
	w.ui.open_pause()
	no("Restart match" in w.ui.dialog_choices(), "nobody can start over alone")
	no("Main menu" in w.ui.dialog_choices(), "the way out is to give up")
	w.ui.press_choice("Give up")
	eq(w.ui.dialog_choices(), ["Keep playing", "Give up"], "a question")
	eq(lobby.matches().size(), 1, "nothing has happened yet")
	w.ui.press_choice("Give up")
	pump(w)
	eq([w.state.winner, w.ui._result], [1, "Defeat"], "lost")
	eq(friend, {"t": "over", "winner": 1, "why": "gave up"}, "the other one has won")
	eq(w.ui.ending_text(), "You gave up.", "and how")
	close(w)
	end()

func test_the_enemy_gives_up() -> void:
	Session.unlocked = [IRON]
	Session.known = []
	var w := start(0)
	lobby.hear(FRIEND, {"t": "quit"})
	pump(w)
	eq([w.state.winner, w.ui._result, w.ui.ending_text()], [0, "Victory", "The enemy gave up."], "won")
	eq(Session.unlocked, [IRON], "but a match that was not played to its end unlocks nothing")
	close(w)
	end()

func test_a_king_that_falls_counts() -> void:
	Session.unlocked = [IRON]
	var w := start(0)
	var s := real()
	s.remove(s.unit_at(sq("e7")))
	s.step_to(s.unit_at(sq("d1")), sq("e7"))
	s.events.clear()
	w.do({"t": "move", "id": s.unit_at(sq("e7")).id, "to": sq("e8")})
	pump(w)
	eq([s.winner, w.state.winner], [0, 0], "the King is dead")
	eq(Session.unlocked, [IRON, ELD], "the next faction opens")
	yes("King died on turn 1" in w.ui.ending_text(), w.ui.ending_text())
	close(w)
	end()

func test_when_the_enemy_is_gone() -> void:
	var w := start(0)
	lobby.leave(FRIEND)
	pump(w)
	yes("The enemy has lost the connection" in w.ui.warning_text(), "told: " + w.ui.warning_text())
	yes(w.may_act(), "one can go on")
	lobby.hear(FRIEND, {"t": "back", "token": token})
	pump(w)
	eq(w.ui.warning_text(), "", "back again")
	lobby.leave(FRIEND)
	lobby.tick(Lobby.AWAY + 1.0)
	pump(w)
	eq([w.state.winner, w.ui.ending_text()], [0, "The enemy left the match."], "or not")
	close(w)
	end()

func test_the_own_connection_breaks_and_comes_back() -> void:
	var w := start(0)
	w.do({"t": "move", "id": w.state.unit_at(sq("e2")).id, "to": sq("e4")})
	pump(w)
	lines[-1].close()
	pump(w)
	yes("Connection lost" in w.ui.warning_text(), "told: " + w.ui.warning_text())
	no(w.may_act(), "nothing can be done meanwhile")
	pump(w, Connection.RETRY + 0.1)
	eq([Online.lost, w.ui.warning_text()], [false, ""], "found again")
	yes(w.may_act(), "on we go")
	eq([w.state.unit_at(sq("e4")).base, w.history.size()], ["Pawn", 1], "nothing is forgotten")
	eq(mismatches(w), "", "all in place")
	close(w)
	end()

func test_an_answer_that_got_lost() -> void:
	var w := start(0)
	w.do({"t": "move", "id": w.state.unit_at(sq("e2")).id, "to": sq("e4")})
	lines[-1].inbox.clear()
	lines[-1].close()
	pump(w)
	pump(w, Connection.RETRY + 0.1)
	eq(w.state.unit_at(sq("e4")).base, "Pawn", "the server had it, so it counts")
	yes(w.may_act(), "and nobody waits for the answer any more")
	close(w)
	end()

func test_a_match_that_is_no_longer_there() -> void:
	var w := start(0)
	lines[-1].close()
	lobby.tick(Lobby.AWAY + 1.0)
	pump(w)
	pump(w, Connection.RETRY + 0.1)
	eq([w.ui._result, w.ui.ending_text()], ["Match over", "It ended while you were not connected."], "said")
	no(w.may_act(), "it is over")
	close(w)
	end()

# --- The screen before it ------------------------------------------------

func open_setup() -> SetupView:
	Session.computer = [false, true]
	Session.factions = [IRON, DRG]
	Session.styles = ["Technology Advancing", "Wings and Claws"]
	Session.turn_time = 60
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	m.open_setup()
	return m.setup()

func test_two_people_play_here_or_online() -> void:
	var v := open_setup()
	eq(v.start_button().text, "Start", "against the computer")
	v.config.mode.pick(MainMenu.LOCAL)
	yes(v.halves[1].visible and not v.room.visible, "the second player chooses")
	eq(v.start_button().text, "Start", "at once")
	v.config.mode.pick(MainMenu.ONLINE)
	yes(v.room.visible and not v.halves[1].visible, "the opponent's half is about a friend")
	eq(v.start_button().text, "Find match", "somebody has to be found first")
	yes(v.config.side.off and v.config.level.off and not v.config.time.off, "only the time can be chosen")
	yes("You" in texts(v.halves[0]), "the left half is still the player: %s" % [texts(v.halves[0])])
	v.config.mode.pick(MainMenu.PVE)
	no(v.room.visible, "back to the computer")
	eq(v.start_button().text, "Start", "which is ready")
	v.menu.free()
	end()

## The version for strangers is built without the address of the server.
func test_without_a_server_nobody_is_asked_to_play_online() -> void:
	Connection.place = "res://data/there_is_none.json"
	eq(Connection.address(), "", "no address")
	var v := open_setup()
	eq(v.config.mode._names, ["PVE", "Local PVP"], "two ways to play")
	v.config.mode._gui_input(_click(v.config.mode.size * Vector2(0.9, 0.5)))
	eq(v.menu.mode(), MainMenu.LOCAL, "the right end of the bar")
	yes(v.halves[1].visible and not v.room.visible, "the second player chooses")
	v.config.mode._gui_input(_click(v.config.mode.size * Vector2(0.1, 0.5)))
	eq(v.menu.mode(), MainMenu.PVE, "the left end")
	v.menu.free()
	Connection.place = Connection.PLACE
	eq(MainMenu.modes().size(), 3, "with a server there are three")
	end()

func _click(at: Vector2) -> InputEventMouseButton:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = true
	e.position = at
	return e

func test_a_stranger_from_the_menu() -> void:
	var v := open_setup()
	v.config.mode.pick(MainMenu.ONLINE)
	v.config.time.drag_to(0.75)
	v.menu.start()
	pump()
	eq([Online.stage, Online.code], [Connection.WAITING, ""], "looking for anybody")
	yes(v.start_button().disabled, "once is enough")
	yes("no limit" in " ".join(texts(v.room)).to_lower(), "and for which turn length: %s" % [texts(v.room)])
	v.config.time.drag_to(0.0)
	yes("1 minute" in " ".join(texts(v.room)), "which can still be changed: %s" % [texts(v.room)])
	befriend({"want": "any", "time": 0})
	eq(friend.t, "wait", "nobody for this length any more")
	befriend({"want": "any", "time": 60})
	eq([friend.t, friend.time], ["start", 60], "found")
	v.menu.free()
	end()

func test_any_turn_length_is_fine() -> void:
	var v := open_setup()
	var time := v.config.time
	v.config.mode.pick(MainMenu.ONLINE)
	var own := Session.turn_time
	time.drag_to(1.0)
	eq([time.text(), v.menu.turn_time()], ["Any", MainMenu.ANY], "behind the longest")
	v.config.mode.pick(MainMenu.LOCAL)
	eq([time.text(), v.menu.turn_time()], ["Blitz", own], "two people at one PC have to choose")
	v.config.mode.pick(MainMenu.ONLINE)
	eq(time.text(), "Any", "and online it is still so")
	befriend({"want": "any", "time": 180})
	v.menu.start()
	eq(Session.turn_time, own, "the clock for other matches is left alone")
	pump()
	eq([friend.t, friend.time, Online.time], ["start", 180, 180], "the wish of the other one counts")
	v.menu.free()
	end()

func test_the_room_says_which_turn_length_it_has() -> void:
	var v := open_setup()
	v.config.mode.pick(MainMenu.ONLINE)
	v.room.open_room()
	pump()
	yes("1 minute" in " ".join(texts(v.room)), "%s" % [texts(v.room)])
	v.config.time.drag_to(0.5)
	yes("3 minutes" in " ".join(texts(v.room)), "changed by the host: %s" % [texts(v.room)])
	befriend({"want": "join", "code": Online.code, "time": 60, "strict": true})
	eq([friend.t, friend.get("why"), friend.get("time")], ["no", "time", 180], "the server knows it")
	v.menu.free()
	end()

func test_a_guest_with_another_wish_is_asked() -> void:
	var v := open_setup()
	befriend({"want": "open", "time": 180})
	v.config.mode.pick(MainMenu.ONLINE)
	v.room.code_field().text = friend.code
	v.room.join()
	pump()
	eq(Online.stage, Connection.OFF, "not in yet")
	yes("3 minutes" in " ".join(texts(v.room)), "what the host has chosen: %s" % [texts(v.room)])
	no(v.start_button().disabled, "nothing is going on")
	v.room.agree()
	pump()
	eq([Online.stage, Online.time, friend.t], [Connection.PLAYING, 180, "start"], "that is fine")
	eq(v.menu.turn_time(), 60, "the own choice stays")
	v.menu.free()
	end()

func test_a_guest_can_say_no() -> void:
	var v := open_setup()
	befriend({"want": "open", "time": 180})
	v.config.mode.pick(MainMenu.ONLINE)
	v.room.code_field().text = friend.code
	v.room.join()
	pump()
	v.room.decline()
	eq(Online.clash, {}, "forgotten")
	yes(v.room.code_field().is_visible_in_tree(), "back to the ways to play")
	eq(friend.t, "wait", "the room is still open")
	v.menu.free()
	end()

func test_looking_for_a_stranger_can_be_stopped() -> void:
	var v := open_setup()
	v.config.mode.pick(MainMenu.ONLINE)
	v.menu.start()
	pump()
	v.room.stop()
	no(v.start_button().disabled, "and begun again")
	v.menu.free()
	end()

func test_a_time_is_only_wished_for_once_the_button_rests() -> void:
	var v := open_setup()
	v.config.mode.pick(MainMenu.ONLINE)
	v.menu.start()
	pump()
	befriend({"want": "any", "time": 120})
	var line := v.config.time
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = true
	e.position = Vector2(line.size.y / 2, 10)
	line._gui_input(e)
	var way := InputEventMouseMotion.new()
	for part in [0.25, 0.5, 0.75]:
		way.position = Vector2(lerpf(line.size.y / 2, line.size.x - line.size.y / 2, part), 10)
		line._gui_input(way)
	eq(line.text(), "Endless", "dragged past the others")
	eq(friend.t, "wait", "without meeting whoever waits there")
	e.pressed = false
	line._gui_input(e)
	befriend({"want": "any", "time": 0})
	eq([friend.t, friend.time], ["start", 0], "it counts when let go")
	v.menu.free()
	end()

func test_a_room_from_the_menu() -> void:
	var v := open_setup()
	v.menu.choose_mode(MainMenu.ONLINE)
	v.halves[0].pick(ELD)
	v.halves[0].pick("The Virus")
	v.room.open_room()
	pump()
	yes(Online.code in texts(v.room), "the code can be read: %s" % [texts(v.room)])
	v.config.time.drag_to(0.75)
	befriend({"want": "join", "code": Online.code})
	eq(friend.time, 0, "the time that is on the line")
	yes(ELD in friend.factions, "the deck on the left")
	v.room.stop()
	v.menu.free()
	end()

func test_a_code_is_typed_in() -> void:
	var v := open_setup()
	v.menu.choose_mode(MainMenu.ONLINE)
	v.room.code_field().text = "zzzz"
	v.room.join()
	pump()
	yes("There is no open room with this code." in texts(v.room), "%s" % [texts(v.room)])
	yes(v.room.code_field().is_visible_in_tree(), "try again")
	v.room.code_field().text = ""
	v.room.join()
	eq(Online.stage, Connection.OFF, "nothing to join")
	v.menu.free()
	end()

func test_going_back_closes_the_room() -> void:
	var v := open_setup()
	v.menu.choose_mode(MainMenu.ONLINE)
	v.room.open_room()
	pump()
	v.menu.open_title()
	eq([Online.stage, lobby.matches()], [Connection.OFF, []], "closed")
	v.menu.free()
	end()
