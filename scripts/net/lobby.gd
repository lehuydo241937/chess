class_name Lobby
extends RefCounted

const LETTERS := "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
const CODE_LENGTH := 4
const ROOMS := 200
const WAIT := 1800.0
const AWAY := 120.0
const SLACK := 60.0
const TIMES := [0, 60, 120, 180]
const USUAL_TIME := 120
const ANY := -1
const MISTAKES := 15
const WRONG_KEY := 5

class Seat:
	var who := 0
	var token := ""
	var faction := ""
	var style := ""
	var gone := 0.0

class Room:
	var code := ""
	var time := USUAL_TIME
	var seats: Array[Seat] = []
	var state: GameState
	var log: MatchLog
	var left := 0.0
	var waited := 0.0

var send := func(_who: int, _message: Dictionary): pass
var keep := func(_report: Dictionary): pass
var drop := func(_who: int): pass
var _rooms: Array[Room] = []
var _room_of := {}
var _mistakes := {}
var _dice := Crypto.new()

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

func _blame(who: int, much := 1) -> void:
	_mistakes[who] = _mistakes.get(who, 0) + much
	if _mistakes[who] >= MISTAKES:
		drop.call(who)

func _chance(n: int) -> int:
	return (_dice.generate_random_bytes(8).decode_u64(0) & 0x7fffffffffffffff) % n

func _key() -> String:
	return _dice.generate_random_bytes(16).hex_encode()

func leave(who: int) -> void:
	_mistakes.erase(who)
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
		var later := 0 if r.seats[0].gone > r.seats[1].gone else 1
		if r.seats[later].who == 0 and r.seats[later].gone > AWAY:
			_finish(r, 1 - later, "left")
			continue
		r.left -= seconds
		if r.time > 0 and r.left < 0.0:
			_apply(r, {"t": "end"})

func _play(who: int, m: Dictionary) -> void:
	if not m.get("version") is String or m.version != Wire.version():
		send.call(who, {"t": "no", "why": "version"})
		return
	var seat := Seat.new()
	seat.who = who
	seat.token = _key()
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
				_blame(who, WRONG_KEY)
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

func _waiting(code: String, time := 0, but: Room = null) -> Room:
	for r in _rooms:
		if r.state == null and r.code == code and r != but and (code != "" or _agree(r.time, time)):
			return r
	return null

func _come_in(there: Room, seat: Seat, time: int) -> void:
	if there.time == ANY:
		there.time = time if time != ANY else USUAL_TIME
	there.seats.append(seat)
	_room_of[seat.who] = there
	_start(there)

func _meet(r: Room) -> void:
	var there := _waiting("", r.time, r)
	if there != null:
		_rooms.erase(r)
		_come_in(there, r.seats[0], r.time)

func _new_code() -> String:
	while true:
		var code := ""
		for i in CODE_LENGTH:
			code += LETTERS[_chance(LETTERS.length())]
		if not _rooms.any(func(r): return r.code == code):
			return code
	return ""

func _leave_room(who: int) -> void:
	var r: Room = _room_of.get(who)
	if r != null and r.state == null:
		_rooms.erase(r)
		_room_of.erase(who)

func _start(r: Room) -> void:
	if _chance(2) == 1:
		r.seats.reverse()
	var luck := _key()
	r.state = GameState.new_match(r.seats.map(func(s): return s.faction), r.seats.map(func(s): return s.style), 0, luck)
	r.log = MatchLog.new(r.state, {"game": ProjectSettings.get_setting("application/config/version", ""), "rules": Wire.version(), "build": "server",
		"mode": "online", "level": "", "turn_time": r.time, "seed": 0, "luck": luck})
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
		_blame(who)
	else:
		_mistakes.erase(who)

func _apply(r: Room, a: Dictionary) -> bool:
	var by := r.state.turn
	r.log.before(r.state, a)
	if not r.state.apply(a):
		return false
	var events := r.state.events.duplicate()
	r.state.events.clear()
	r.log.after(r.state, a, events)
	if a.t == "end":
		r.left = r.time + SLACK
	for side in 2:
		_tell(r, side, {"t": "did", "action": Wire.told_action(a, by, side), "events": Wire.told(events, side), "state": Wire.view(r.state, side), "left": _seconds(r)})
	if r.state.winner != -1 or r.state.is_draw:
		_close(r)
	elif a.t == "end":
		_write_down(r, "left")
	return true

func _seconds(r: Room) -> float:
	return clampf(r.left, 0.0, r.time)

func _finish(r: Room, winner: int, why: String) -> void:
	for side in 2:
		_tell(r, side, {"t": "over", "winner": winner, "why": why})
	r.state.winner = winner
	_close(r, why)

func _write_down(r: Room, why := "") -> void:
	if not r.log.moves.is_empty():
		keep.call(r.log.report(r.state, why))

func _close(r: Room, why := "") -> void:
	_write_down(r, why)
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
	_blame(who, WRONG_KEY)

func _side_of(r: Room, who: int) -> int:
	return 0 if r.seats[0].who == who else 1

func _tell(r: Room, side: int, m: Dictionary) -> void:
	if r.seats[side].who != 0:
		send.call(r.seats[side].who, m)
