## Autoload. Sound.play("hit"), Sound.press("tap", button), Sound.act(unit, "step") and Sound.cast("roar")
## from anywhere. The files come from tools/audio.
## The music is one song in ten layers that all run at once. `want` says which of them are heard.
extends Node

const NAMES := ["beam", "block", "buff", "card", "death", "draw", "heal", "hit", "infect", "land", "lose", "mech",
	"move", "roar", "shield", "shoot", "snap", "spawn", "tick", "tier", "transform", "trap", "turn", "warn", "win"]
const MATTERS := ["wood", "iron", "eldritch", "dragon", "aether"]
## A button, one that begins or ends something, one that leads back, a switch, and the mouse that
## only comes in. How many versions there are.
const WAYS := {"tap": 4, "heavy": 3, "back": 3, "notch": 4, "touch": 5}
## What every piece can do: it is picked, leaves, arrives, strikes, shoots, is hit, dies, comes onto the board.
const ACTS := {"select": 2, "go": 2, "step": 3, "swing": 3, "shot": 3, "hurt": 3, "death": 2, "appear": 2}
## Is made like the sound of an ability, but is none.
const OTHER := ["warp", "stun", "scrap"]
## Small ones are higher, large ones lower.
const PITCH := {"Pawn": 1.12, "Knight": 1.03, "Bishop": 1.06, "Rook": 0.93, "Queen": 0.97, "King": 0.90, "Helling": 1.25}
const HEAVY := {1: 1.0, 2: 0.92, 4: 0.80}
const LAYERS := ["menu", "iron_calm", "iron_battle", "eldritch_calm", "eldritch_battle", "dragon_calm", "dragon_battle",
	"aether_calm", "aether_battle", "danger"]
const VOICES := 16
const FADE := 1.6  ## seconds from silent to loud
const SILENT := -80.0

signal heard(sound: String)

var wanted := {}  ## layer -> 0 to 1

var _files := {}
var _last := {}
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _entered: Control  ## the mouse is on it since this frame
var _music := AudioStreamPlayer.new()
var _song := AudioStreamSynchronized.new()
var _heard := {}

func _ready() -> void:
	add_child(_music)
	if DisplayServer.get_name() == "headless":
		return
	for n in NAMES:
		_files[n] = load("res://scr/audio/%s.wav" % n)
	for dir in ["ui", "action"]:
		for f in ResourceLoader.list_directory("res://scr/audio/" + dir):
			if f.ends_with(".wav"):
				_files["res://scr/audio/%s/%s" % [dir, f]] = load("res://scr/audio/%s/%s" % [dir, f])
	for i in VOICES:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)
	var limit := AudioEffectHardLimiter.new()  # many blows at once must not crackle
	limit.ceiling_db = -0.5
	AudioServer.add_bus_effect(0, limit)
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

func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and is_instance_valid(_entered):
		touch(_entered)
		_entered = null

func play(sound: String, pitch := 1.0) -> void:
	heard.emit(sound)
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

## `on` is what was pressed. It sounds like what it is drawn as.
func press(way: String, on: Control = null) -> void:
	_press(way, Dress.of(on))

## Something that can be pressed is under the mouse now. It is heard if the mouse has moved there,
## and not if a new page has opened under it. The engine tells of the movement right after this.
func enter(on: Control) -> void:
	_entered = on

func touch(on: Control) -> void:
	if not (on is BaseButton and on.disabled or on.get("off") == true):
		_press("touch", Dress.of(on))

func _press(way: String, faction: String) -> void:
	var m := "wood" if faction == Dress.NONE else String(Dress.SETS[faction].key)
	heard.emit("%s_%s" % [m, way])
	_sound(press_file(m, way, another(way, WAYS[way])), 1.0)

## Which version comes now: never the one from before.
func another(what: String, versions: int) -> int:
	var i := randi() % versions
	if i == _last.get(what, -1):
		i = (i + 1) % versions
	_last[what] = i
	return i

static func press_file(m: String, way: String, i: int) -> String:
	return "res://scr/audio/ui/%s_%s%d.wav" % [m, way, i + 1]

# --- Pieces ----------------------------------------------------------------

## `what` is one of ACTS.
func act(u: UnitState, what: String) -> void:
	var who := "chess" if u.form == "normal" else String(Dress.SETS[u.faction].key)
	heard.emit("%s_%s" % [who, what])
	_sound(act_file(who, what, another(what, ACTS[what])), PITCH.get(u.base, 1.0) * HEAVY.get(u.offsets.size(), 1.0) * randf_range(0.97, 1.03))

## An ability, or one of OTHER.
func cast(skill: String) -> void:
	heard.emit("skill_" + skill)
	_sound(cast_file(skill), randf_range(0.97, 1.03))

static func act_file(who: String, what: String, i: int) -> String:
	return "res://scr/audio/action/%s_%s%d.wav" % [who, what, i + 1]

static func cast_file(skill: String) -> String:
	return "res://scr/audio/action/skill_%s.wav" % skill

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
	_entered = null
	if not _music.playing:
		return
	for i in LAYERS.size():
		var was: float = _heard.get(LAYERS[i], 0.0)
		var now := move_toward(was, wanted.get(LAYERS[i], 0.0), delta / FADE)
		if now != was:
			_heard[LAYERS[i]] = now
			# One goes while another comes, and together they stay as loud.
			_song.set_sync_stream_volume(i, maxf(linear_to_db(sin(now * PI / 2)), SILENT))
