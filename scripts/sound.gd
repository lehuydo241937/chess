## Autoload. Sound.play("hit") from anywhere. The files come from tools/audio.
extends Node

const NAMES := ["beam", "block", "buff", "card", "click", "death", "draw", "heal", "hit", "infect", "land", "lose", "mech",
	"move", "music", "roar", "shield", "shoot", "spawn", "tick", "tier", "transform", "trap", "turn", "warn", "win"]
const VOICES := 10

var _files := {}
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _music := AudioStreamPlayer.new()

func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		return
	for n in NAMES:
		_files[n] = load("res://scr/audio/%s.wav" % n)
	for i in VOICES:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)
	var song: AudioStreamWAV = _files["music"]
	song.loop_mode = AudioStreamWAV.LOOP_FORWARD
	song.loop_end = int(song.get_length() * song.mix_rate)
	_music.stream = song
	add_child(_music)
	set_music(Session.music)
	_music.play()

func play(sound: String, pitch := 1.0) -> void:
	if _voices.is_empty() or Session.effects <= 0.01:
		return
	var v := _voices[_next]
	_next = (_next + 1) % VOICES
	v.stream = _files[sound]
	v.volume_db = linear_to_db(Session.effects)
	v.pitch_scale = pitch * randf_range(0.96, 1.04)
	v.play()

func set_music(level: float) -> void:
	Session.music = level
	_music.volume_db = linear_to_db(maxf(level * 0.6, 0.0001))
