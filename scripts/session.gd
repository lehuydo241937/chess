## Autoload. What the menu hands over to the match, plus the saved settings.
extends Node

const FILE := "user://settings.cfg"

var factions: Array = ["Iron Sovereignty", "Dragon Soul"]
var styles: Array = ["Technology Advancing", "Wings and Claws"]
## Which sides the computer plays.
var computer: Array = [false, true]
## Index into ComputerPlayer.LEVELS.
var level := 1
## 0 means a different match every time.
var match_seed := 0

## No animations and no waiting. Only the tests use this.
var instant := false
var speed := 1.0
var music := 0.5
var effects := 0.8
var fullscreen := false
## Show the full scene the first time a hero appears in a match.
var scenes := true

func _ready() -> void:
	var f := ConfigFile.new()
	if f.load(FILE) == OK:
		speed = f.get_value("settings", "speed", speed)
		music = f.get_value("settings", "music", music)
		effects = f.get_value("settings", "effects", effects)
		fullscreen = f.get_value("settings", "fullscreen", fullscreen)
		scenes = f.get_value("settings", "scenes", scenes)
	if fullscreen and DisplayServer.get_name() != "headless":
		show_fullscreen(true)

func save() -> void:
	var f := ConfigFile.new()
	f.set_value("settings", "speed", speed)
	f.set_value("settings", "music", music)
	f.set_value("settings", "effects", effects)
	f.set_value("settings", "fullscreen", fullscreen)
	f.set_value("settings", "scenes", scenes)
	f.save(FILE)

func show_fullscreen(on: bool) -> void:
	fullscreen = on
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)
