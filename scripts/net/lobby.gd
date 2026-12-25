## The server: it brings two players together, runs their match by the real rules and tells
## each of them what they may know. It knows nothing about the network: `hear` gets what a
## player has sent, `send` is called with the answers. A player is a number.
##
## From a player:  play {want: open|join|any, code, faction, style, time, strict, version}, change {faction, style, time},
##                 do {a: action}, quit, back {token}
## To a player:    wait {code}, start {side, token, factions, styles, time, left, state, again},
##                 did {action, events, state, left}, refused {state, left}, away {left}, here,
##                 over {winner, why}, no {why, time}
##
## `time` is what a player wants, or ANY. In a room with a code its host decides. Somebody who
## joins with another wish is told, if they are `strict`, and can ask again with that time.
class_name Lobby
extends RefCounted

const LETTERS := "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  ## without I, O, 0 and 1, which look alike
const CODE_LENGTH := 4
const ROOMS := 200
const WAIT := 1800.0  ## seconds a room stays open for somebody to come
const AWAY := 120.0   ## seconds somebody who has lost the connection has to come back
## The clock of a player stops while something is shown to them, and that of the server does not.
const SLACK := 60.0
const TIMES := [0, 60, 120, 180]
const USUAL_TIME := 120
const ANY := -1  ## every turn length is fine

class Seat:
	var who := 0  ## 0: nobody is connected
	var token := ""
	var faction := ""
	var style := ""
	var gone := 0.0

class Room:
	var code := ""  ## "" for strangers
	var time := USUAL_TIME
	var seats: Array[Seat] = []  ## White first, once the match has begun
	var state: GameState
	var left := 0.0    ## seconds until the server ends the turn
	var waited := 0.0

var send := func(_who: int, _message: Dictionary): pass
var _rooms: Array[Room] = []
var _room_of := {}  ## player -> Room

func matches() -> Array:
	return _rooms.filter(func(r): return r.state != null).map(func(r): return r.state)

func is_busy(who: int) -> bool:
	return _room_of.has(who)

func hear(who: int, m: Dictionary) -> void:
	var r: Room = _room_of.get(who)
	match m.get("t"):
		"play":
			if r == null or r.state == null:
				_leave_room(who)
				_play(who, m)
		"change":
			if r != null and r.state == null and _take_wishes(r, r.seats[0], m) and r.code == "":
				_meet(r)
		"do":
			if r != null and r.state != null:
				_do(r, who, Wire.clean(m.get("a")))
		"quit":
			if r != null and r.state != null:
				_finish(r, 1 - _side_of(r, who), "gave up")
			_leave_room(who)
		"back":
			_come_back(who, m.get("token"))

## The connection of a player is gone.
func leave(who: int) -> void:
	var r: Room = _room_of.get(who)
	if r == null or r.state == null:
		_leave_room(who)
		return
	_room_of.erase(who)
	var side := _side_of(r, who)
	r.seats[side].who = 0
	r.seats[side].gone = 0.0
	_tell(r, 1 - side, {"t": "away", "left": AWAY})

func tick(seconds: float) -> void:
	for r: Room in _rooms.duplicate():
		if r.state == null:
			r.waited += seconds
			if r.waited > WAIT:
				var who := r.seats[0].who
				_leave_room(who)
				send.call(who, {"t": "no", "why": "waited"})
			continue
		for side in 2:
			if r.seats[side].who == 0:
				r.seats[side].gone += seconds
		var later := 0 if r.seats[0].gone > r.seats[1].gone else 1  # who has been away for longer
		if r.seats[later].who == 0 and r.seats[later].gone > AWAY:
			_finish(r, 1 - later, "left")
			continue
		r.left -= seconds
		if r.time > 0 and r.left < 0.0:
			_apply(r, {"t": "end"})

# --- Finding each other --------------------------------------------------

func _play(who: int, m: Dictionary) -> void:
	if not m.get("version") is String or m.version != Wire.version():
		send.call(who, {"t": "no", "why": "version"})
		return
	var seat := Seat.new()
	seat.who = who
	seat.token = Crypto.new().generate_random_bytes(16).hex_encode()
	var r := Room.new()
	if not _take_wishes(r, seat, m):
		send.call(who, {"t": "no", "why": "deck"})
		return
	var there: Room = null
	match m.get("want"):
		"any":
			there = _waiting("", r.time)
		"join":
			var code: String = m.code.strip_edges().to_upper() if m.get("code") is String else ""
			there = _waiting(code) if code != "" else null
			if there == null:
				send.call(who, {"t": "no", "why": "code"})
				return
			if m.get("strict") == true and not _agree(there.time, r.time):
				send.call(who, {"t": "no", "why": "time", "time": there.time})
				return
		_:
			r.code = _new_code()
	if there != null:
		_come_in(there, seat, r.time)
	elif _rooms.size() >= ROOMS:
		send.call(who, {"t": "no", "why": "full"})
	else:
		r.seats.append(seat)
		_rooms.append(r)
		_room_of[who] = r
		send.call(who, {"t": "wait", "code": r.code})

## The deck and the time somebody would like. False if there is no such deck.
func _take_wishes(r: Room, seat: Seat, m: Dictionary) -> bool:
	if not m.get("faction") is String or not m.get("style") is String or not m.faction in GameData.FACTIONS or not m.style in GameData.styles(m.faction):
		return false
	seat.faction = m.faction
	seat.style = m.style
	if m.get("time") is int and (m.time in TIMES or m.time == ANY):
		r.time = m.time
	return true

func _agree(one: int, other: int) -> bool:
	return one == other or one == ANY or other == ANY

## The open room with this code. Strangers ("") only meet if the time suits both.
func _waiting(code: String, time := 0, but: Room = null) -> Room:
	for r in _rooms:
		if r.state == null and r.code == code and r != but and (code != "" or _agree(r.time, time)):
			return r
	return null

## The second player. Their wish only counts if the first has none.
func _come_in(there: Room, seat: Seat, time: int) -> void:
	if there.time == ANY:
		there.time = time if time != ANY else USUAL_TIME
	there.seats.append(seat)
	_room_of[seat.who] = there
	_start(there)

## A stranger wants another time now. Maybe somebody is waiting for that one.
func _meet(r: Room) -> void:
	var there := _waiting("", r.time, r)
	if there != null:
		_rooms.erase(r)
		_come_in(there, r.seats[0], r.time)

func _new_code() -> String:
	while true:
		var code := ""
		for i in CODE_LENGTH:
			code += LETTERS[randi() % LETTERS.length()]
		if not _rooms.any(func(r): return r.code == code):
			return code
	return ""

## Whoever waits alone closes the room behind them.
func _leave_room(who: int) -> void:
	var r: Room = _room_of.get(who)
	if r != null and r.state == null:
		_rooms.erase(r)
		_room_of.erase(who)

# --- Playing -------------------------------------------------------------

func _start(r: Room) -> void:
	if randi() % 2 == 1:
		r.seats.reverse()
	r.state = GameState.new_match(r.seats.map(func(s): return s.faction), r.seats.map(func(s): return s.style), randi())
	r.left = r.time + SLACK
	for side in 2:
		_tell_start(r, side, false)

func _tell_start(r: Room, side: int, again: bool) -> void:
	_tell(r, side, {"t": "start", "side": side, "token": r.seats[side].token, "factions": r.seats.map(func(s): return s.faction),
		"styles": r.seats.map(func(s): return s.style), "time": r.time, "left": _seconds(r), "state": Wire.view(r.state, side), "again": again})

func _do(r: Room, who: int, a: Dictionary) -> void:
	var side := _side_of(r, who)
	if a.is_empty() or r.state.turn != side or not _apply(r, a):
		_tell(r, side, {"t": "refused", "state": Wire.view(r.state, side), "left": _seconds(r)})

func _apply(r: Room, a: Dictionary) -> bool:
	var by := r.state.turn
	if not r.state.apply(a):
		return false
	var events := r.state.events.duplicate()
	r.state.events.clear()
	if a.t == "end":
		r.left = r.time + SLACK
	for side in 2:
		_tell(r, side, {"t": "did", "action": Wire.told_action(a, by, side), "events": Wire.told(events, side), "state": Wire.view(r.state, side), "left": _seconds(r)})
	if r.state.winner != -1 or r.state.is_draw:
		_close(r)
	return true

## The time a player still has, as their own clock counts it.
func _seconds(r: Room) -> float:
	return clampf(r.left, 0.0, r.time)

func _finish(r: Room, winner: int, why: String) -> void:
	for side in 2:
		_tell(r, side, {"t": "over", "winner": winner, "why": why})
	_close(r)

func _close(r: Room) -> void:
	_rooms.erase(r)
	for seat in r.seats:
		_room_of.erase(seat.who)

func _come_back(who: int, token: Variant) -> void:
	if is_busy(who):
		return
	for r in _rooms:
		for side in r.seats.size():
			var seat := r.seats[side]
			if r.state != null and token is String and seat.token == token:
				var was_away := seat.who == 0
				_room_of.erase(seat.who)
				seat.who = who
				seat.gone = 0.0
				_room_of[who] = r
				_tell_start(r, side, true)
				if was_away:
					_tell(r, 1 - side, {"t": "here"})
				if r.seats[1 - side].who == 0:
					_tell(r, side, {"t": "away", "left": AWAY - r.seats[1 - side].gone})
				return
	send.call(who, {"t": "no", "why": "gone"})

func _side_of(r: Room, who: int) -> int:
	return 0 if r.seats[0].who == who else 1

func _tell(r: Room, side: int, m: Dictionary) -> void:
	if r.seats[side].who != 0:
		send.call(r.seats[side].who, m)
