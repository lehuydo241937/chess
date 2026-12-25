## Autoload. From anywhere: Sound.press("tap", button), Sound.act(unit, "step"), Sound.cast("roar"),
## Sound.side(faction, "turn"), and Sound.play("card") for everything else.
## The files come from tools/audio. "card" is card1.wav, card2.wav and so on: never the same one twice.
## The music is one song in ten layers that all run at once. `want` says which of them are heard.
extends Node

const DIRS := ["res://scr/audio/ui/", "res://scr/audio/action/"]
const MATTERS := ["wood", "iron", "eldritch", "dragon", "aether"]
## A button, one that begins or ends something, one that leads back, a switch, and the mouse that
## only comes in.
const WAYS := ["tap", "heavy", "back", "notch", "touch"]
## What every piece can do: it is picked, leaves, arrives, strikes, shoots, is hit, dies, comes onto the board.
## And what happens to it: it is healed, gets a shield, the shield holds, it gets stronger, it becomes something else.
const ACTS := ["select", "go", "step", "swing", "shot", "hurt", "death", "appear", "heal", "shield", "block", "buff", "change"]
## Is made like the sound of an ability, but is none.
const OTHER := ["warp", "stun", "scrap", "infect", "convert", "trap", "part_lost", "scrap_taken", "tier"]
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

var _files := {}  ## name -> its versions
var _streams := {}
var _last := {}
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _entered: Control  ## the mouse is on it since this frame
var _music := AudioStreamPlayer.new()
var _song := AudioStreamSynchronized.new()
var _heard := {}

func _ready() -> void:
	add_child(_music)
	for dir in DIRS:
		for f in ResourceLoader.list_directory(dir):
			if f.ends_with(".wav"):
				_files.get_or_add(f.get_basename().rstrip("0123456789"), []).append(dir + f)
	if DisplayServer.get_name() == "headless":
		return
	for all in _files.values():
		for file in all:
			_streams[file] = load(file)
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
	_sound(sound, pitch * randf_range(0.97, 1.03))

func _sound(sound: String, pitch := 1.0) -> void:
	heard.emit(sound)
	if _voices.is_empty() or Session.effects <= 0.01:
		return
	var all := versions(sound)
	if all.is_empty():
		push_error("There is no sound " + sound)
		return
	var v := _voices[_next]
	_next = (_next + 1) % VOICES
	v.stream = _streams[all[another(sound, all.size())]]
	v.volume_db = linear_to_db(Session.effects)
	v.pitch_scale = pitch
	v.play()

## The files of a sound.
func versions(sound: String) -> Array:
	return _files.get(sound, [])

## Which version comes now: never the one from before.
func another(what: String, count: int) -> int:
	var i := randi() % count
	if i == _last.get(what, -1):
		i = (i + 1) % count
	_last[what] = i
	return i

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
	_sound("%s_%s" % ["wood" if faction == Dress.NONE else String(Dress.SETS[faction].key), way])

# --- The match -------------------------------------------------------------

## A piece does something, or something happens to it: one of ACTS.
func act(u: UnitState, what: String) -> void:
	var who := "chess" if u.form == "normal" else String(Dress.SETS[u.faction].key)
	play("%s_%s" % [who, what], PITCH.get(u.base, 1.0) * HEAVY.get(u.offsets.size(), 1.0))

## An ability, or one of OTHER.
func cast(skill: String) -> void:
	play("skill_" + skill)

## Something a whole side does: its turn begins, its land comes, it wins or loses. Or a moment of a transformation.
func side(faction: String, what: String, pitch := 1.0) -> void:
	play("%s_%s" % [Dress.SETS[faction].key, what], pitch)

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
