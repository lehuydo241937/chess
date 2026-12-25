## Autoload "Online". Finds an opponent on the server and keeps the line to them, from the
## setup screen through the whole match. The messages are described in Lobby.
class_name Connection
extends Node

## The stage, the code, the problem or the state of the line is another one now.
signal changed

enum {OFF, CONNECTING, WAITING, PLAYING}

const PATIENCE := 12.0  ## seconds for the server to answer
const RETRY := 2.0      ## seconds between two tries to come back into a match
const PROBLEMS := {
	"code": "There is no open room with this code.",
	"version": "Your game and the server have different versions. Get the newest game.",
	"full": "The server is full. Try again later.",
	"waited": "Nobody came. The room was closed.",
}
const NO_SERVER := "The server cannot be reached."
const PLACE := "res://data/online.json"

static var place := PLACE  ## the file with the address of the server

var stage := OFF
var code := ""      ## of the open room; "" while waiting for a stranger
var problem := ""   ## why it did not work
var clash := {}     ## {code, time}: this room has another turn length than the one asked for
var side := 0
var factions: Array = []
var styles: Array = []
var time := 0       ## seconds for a turn
var lost := false   ## the line has broken during a match

## Something with is_open, is_dead, poll, send and close. The tests put in their own.
var line: RefCounted
var make_line := func() -> RefCounted: return SocketLine.new(address())

var _wish := {}
var _token := ""
var _asked := false  ## the wish has been sent over this line
var _silence := 0.0  ## seconds without an answer, or without a line
var _news: Array = []

## Where the server is: data/online.json, or --server=ws://... behind "--" on the command line.
## Empty if the game was built without that file; then it cannot be played online.
static func address() -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--server="):
			return a.trim_prefix("--server=")
	return JSON.parse_string(FileAccess.get_file_as_string(place)).server if FileAccess.file_exists(place) else ""

func _process(delta: float) -> void:
	step(delta)

## `want`: open (a room for a friend), join (theirs, with its code) or any (a stranger).
func play(want: String, faction: String, style: String, seconds: int, room := "") -> void:
	leave()
	_wish = {"t": "play", "want": want, "code": room, "faction": faction, "style": style, "time": seconds, "strict": true, "version": Wire.version()}
	problem = ""
	clash = {}
	stage = CONNECTING
	_dial()
	changed.emit()

## Another deck or time while the room is open.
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

## Hangs up. A match that still goes on is given up.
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

## What the server has said about the match and nobody has read yet, one by one; {} if nothing.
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
			_news = [m]  # it holds everything that came before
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
