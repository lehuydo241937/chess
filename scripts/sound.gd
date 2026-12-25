## Autoload. Sound.play("hit") and Sound.press("tap") from anywhere. The files come from tools/audio.
## The music is one song in ten layers that all run at once. `want` says which of them are heard.
extends Node

const NAMES := ["beam", "block", "buff", "card", "death", "draw", "heal", "hit", "infect", "land", "lose", "mech",
	"move", "roar", "shield", "shoot", "snap", "spawn", "tick", "tier", "transform", "trap", "turn", "warn", "win"]
## What the buttons are made of. In a match it is the material of the faction.
const MATTERS := ["wood", "iron", "eldritch", "dragon", "aether"]
## A button, one that begins or ends something, one that leads back, a switch. How many versions there are.
const WAYS := {"tap": 4, "heavy": 3, "back": 3, "notch": 4}
const LAYERS := ["menu", "iron_calm", "iron_battle", "eldritch_calm", "eldritch_battle", "dragon_calm", "dragon_battle",
	"aether_calm", "aether_battle", "danger"]
const VOICES := 10
const FADE := 1.6  ## seconds from silent to loud
const SILENT := -80.0

var matter := "wood"
var pressed := ""  ## the last way
var wanted := {}  ## layer -> 0 to 1

var _files := {}
var _last := {}
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _music := AudioStreamPlayer.new()
var _song := AudioStreamSynchronized.new()
var _heard := {}

func _ready() -> void:
	add_child(_music)
	if DisplayServer.get_name() == "headless":
		return
	for n in NAMES:
		_files[n] = load("res://scr/audio/%s.wav" % n)
	for m in MATTERS:
		for way in WAYS:
			for i in WAYS[way]:
				_files[press_file(m, way, i)] = load(press_file(m, way, i))
	for i in VOICES:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)
	_song.stream_count = LAYERS.size()
	for i in LAYERS.size():
		var layer: AudioStreamOggVorbis = load(music_file(LAYERS[i]))
		layer.loop = true
		_song.set_sync_stream(i, layer)
		_song.set_sync_stream_volume(i, SILENT)
	_music.stream = _song
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_music(Session.music)
	_music.play()

func play(sound: String, pitch := 1.0) -> void:
	_sound(sound, pitch * randf_range(0.96, 1.04))

func _sound(file: String, pitch: float) -> void:
	if _voices.is_empty() or Session.effects <= 0.01:
		return
	var v := _voices[_next]
	_next = (_next + 1) % VOICES
	v.stream = _files[file]
	v.volume_db = linear_to_db(Session.effects)
	v.pitch_scale = pitch
	v.play()

# --- Buttons ---------------------------------------------------------------

func press(way: String) -> void:
	pressed = way
	_sound(press_file(matter, way, another(way)), 1.0)

## Which version comes now: never the one from before.
func another(way: String) -> int:
	var i := randi() % int(WAYS[way])
	if i == _last.get(way, -1):
		i = (i + 1) % int(WAYS[way])
	_last[way] = i
	return i

static func press_file(m: String, way: String, i: int) -> String:
	return "res://scr/audio/ui/%s_%s%d.wav" % [m, way, i + 1]

# --- Music -----------------------------------------------------------------

static func music_file(layer: String) -> String:
	return "res://scr/audio/music/%s.ogg" % layer

## From now on these layers are heard, each from 0 to 1, and no others. They change slowly.
func want(layers: Dictionary) -> void:
	wanted = layers

func set_music(level: float) -> void:
	Session.music = level
	_music.volume_db = linear_to_db(maxf(level * 0.6, 0.0001))

func _process(delta: float) -> void:
	if not _music.playing:
		return
	for i in LAYERS.size():
		var was: float = _heard.get(LAYERS[i], 0.0)
		var now := move_toward(was, wanted.get(LAYERS[i], 0.0), delta / FADE)
		if now != was:
			_heard[LAYERS[i]] = now
			# One goes while another comes, and together they stay as loud.
			_song.set_sync_stream_volume(i, maxf(linear_to_db(sin(now * PI / 2)), SILENT))
