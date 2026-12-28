class_name Connection
extends Node

signal changed

enum {OFF, CONNECTING, WAITING, PLAYING}

const PATIENCE := 12.0
const RETRY := 2.0
const PROBLEMS := {
	"code": "There is no open room with this code.",
	"version": "Your game and the server have different versions. Get the newest game.",
	"full": "The server is full. Try again later.",
	"waited": "Nobody came. The room was closed.",
}
const NO_SERVER := "The server cannot be reached."
const PLACE := "res://data/online.json"

static var place := PLACE

var stage := OFF
var code := ""
var problem := ""
var clash := {}
var side := 0
var factions: Array = []
var styles: Array = []
var time := 0
var lost := false

var line: RefCounted
var make_line := func() -> RefCounted: return SocketLine.new(address())

var _wish := {}
var _token := ""
var _asked := false
var _silence := 0.0
var _news: Array = []

static func address() -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--server="):
			return a.trim_prefix("--server=")
	return JSON.parse_string(FileAccess.get_file_as_string(place)).server if FileAccess.file_exists(place) else ""

func _process(delta: float) -> void:
	step(delta)

func play(want: String, faction: String, style: String, seconds: int, room := "") -> void:
	leave()
	_wish = {"t": "play", "want": want, "code": room, "faction": faction, "style": style, "time": seconds, "strict": true, "version": Wire.version()}
	problem = ""
	clash = {}
	stage = CONNECTING
	_dial()
	changed.emit()

func change(faction: String, style: String, seconds: int) -> void:
	_wish.merge({"faction": faction, "style": style, "time": seconds}, true)
	if stage == WAITING:
		line.send({"t": "change", "faction": faction, "style": style, "time": seconds})

func act(a: Dictionary) -> void:
	if line != null and line.is_open():
		line.send({"t": "do", "a": a})

func give_up() -> void:
	if line != null and line.is_open():
		line.send({"t": "quit"})

func leave() -> void:
	if line != null:
		give_up()
		line.close()
	line = null
	stage = OFF
	code = ""
	lost = false
	_token = ""
	_news = []
	changed.emit()

func next() -> Dictionary:
	return {} if _news.is_empty() else _news.pop_front()

func step(delta: float) -> void:
	if stage == OFF:
		return
	_silence += delta
	if line == null:
		if _silence >= RETRY:
			_dial()
		return
	for m in line.poll():
		_hear(m)
		if line == null:
			return
	if line.is_open() and not _asked:
		_asked = true
		line.send({"t": "back", "token": _token} if stage == PLAYING else _wish)
	if line.is_dead() or (_silence > PATIENCE and (stage == CONNECTING or lost)):
		_drop()

func _dial() -> void:
	line = make_line.call()
	_asked = false
	_silence = 0.0

func _drop() -> void:
	line.close()
	line = null
	_silence = 0.0
	if stage != PLAYING:
		_fail(NO_SERVER)
	elif not lost:
		lost = true
		changed.emit()

func _fail(why: String) -> void:
	stage = OFF
	problem = why
	changed.emit()

func _hear(m: Dictionary) -> void:
	_silence = 0.0
	match m.get("t"):
		"wait":
			stage = WAITING
			code = m.code
		"start":
			stage = PLAYING
			lost = false
			side = m.side
			factions = m.factions
			styles = m.styles
			time = m.time
			_token = m.token
			_news = [m]
		"no":
			line.close()
			line = null
			if stage == PLAYING:
				_news.append({"t": "over", "winner": -1, "why": "gone"})
				stage = OFF
			elif m.why == "time":
				clash = {"code": _wish.code, "time": m.time}
				_fail("")
				return
			else:
				_fail(PROBLEMS.get(m.why, NO_SERVER))
				return
		_:
			_news.append(m)
			return
	changed.emit()
