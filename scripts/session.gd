extends Node

const FILE := "user://settings.cfg"

var factions: Array = ["Iron Sovereignty", "Dragon Soul"]
var styles: Array = ["Technology Advancing", "Wings and Claws"]
var computer: Array = [false, true]
var play_online := false
var any_time := false
var level := 0
var match_seed := 0
var turn_time := 120

var instant := false
var speed := 1.0
var music := 0.5
var effects := 0.8
var fullscreen := false
var scenes := true
var hints := true
var reports := true

var unlocked: Array = [GameData.FACTIONS[0]]
var known: Array = []
var file := FILE

func _ready() -> void:
	read(FILE)
	if fullscreen and DisplayServer.get_name() != "headless":
		show_fullscreen(true)

func is_unlocked(faction: String) -> bool:
	return faction in unlocked

func key_to(faction: String) -> String:
	var i := GameData.FACTIONS.find(faction)
	return GameData.FACTIONS[i - 1] if i > 0 else ""

func finish_match(played: Array) -> Array:
	var opened := []
	for f in GameData.FACTIONS:
		if not is_unlocked(f) and key_to(f) in played:
			opened.append(f)
	var learned := GameData.FACTIONS.filter(func(f): return f in played and not f in known)
	if not opened.is_empty() or not learned.is_empty():
		unlocked = unlocked + opened
		known = known + learned
		save()
	return opened

func save() -> void:
	if file != "":
		write(file)

func read(from: String) -> void:
	var f := ConfigFile.new()
	if f.load(from) != OK:
		return
	speed = f.get_value("settings", "speed", speed)
	music = f.get_value("settings", "music", music)
	effects = f.get_value("settings", "effects", effects)
	fullscreen = f.get_value("settings", "fullscreen", fullscreen)
	scenes = f.get_value("settings", "scenes", scenes)
	hints = f.get_value("settings", "hints", hints)
	reports = f.get_value("settings", "reports", reports)
	turn_time = f.get_value("settings", "turn_time", turn_time)
	var saved: Array = f.get_value("progress", "unlocked", [])
	unlocked = GameData.FACTIONS.filter(func(n): return n in saved or key_to(n) == "")
	known = f.get_value("progress", "known", unlocked.map(key_to).filter(func(n): return n != ""))
	level = f.get_value("settings", "level", mini(1, known.size()))

func write(to: String) -> void:
	var f := ConfigFile.new()
	f.set_value("settings", "speed", speed)
	f.set_value("settings", "music", music)
	f.set_value("settings", "effects", effects)
	f.set_value("settings", "fullscreen", fullscreen)
	f.set_value("settings", "scenes", scenes)
	f.set_value("settings", "hints", hints)
	f.set_value("settings", "reports", reports)
	f.set_value("settings", "turn_time", turn_time)
	f.set_value("settings", "level", level)
	f.set_value("progress", "unlocked", unlocked)
	f.set_value("progress", "known", known)
	f.save(to)

func show_fullscreen(on: bool) -> void:
	fullscreen = on
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)
