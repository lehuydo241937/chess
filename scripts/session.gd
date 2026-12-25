## Autoload. What the menu hands over to the match, plus the saved settings.
extends Node

const FILE := "user://settings.cfg"

var factions: Array = ["Iron Sovereignty", "Dragon Soul"]
var styles: Array = ["Technology Advancing", "Wings and Claws"]
## Which sides the computer plays.
var computer: Array = [false, true]
## The second player sits somewhere else. Only remembered until the game is closed.
var play_online := false
var any_time := false  ## online, every turn length is fine
## Index into ComputerPlayer.LEVELS.
var level := 0
## 0 means a different match every time.
var match_seed := 0
## Seconds a player has for each turn; 0 for as long as they like.
var turn_time := 120

## No animations and no waiting. Only the tests use this.
var instant := false
var speed := 1.0
var music := 0.5
var effects := 0.8
var fullscreen := false
## Show the full scene the first time a hero appears in a match.
var scenes := true
## Explain on the screen how to go on: the line at the bottom and the advice for a new faction.
var hints := true

## The factions a person may play. They are earned in the order of GameData.FACTIONS: a match
## that is played to its end opens the one after it.
var unlocked: Array = [GameData.FACTIONS[0]]
## The factions somebody here has played a match to its end with. The others still get hints.
var known: Array = []
var file := FILE  ## where all this is saved; "" in tests, which must not touch the save of the player

func _ready() -> void:
	read(FILE)
	if fullscreen and DisplayServer.get_name() != "headless":
		show_fullscreen(true)

func is_unlocked(faction: String) -> bool:
	return faction in unlocked

## The faction that has to be played to open this one, "" if it is there from the start.
func key_to(faction: String) -> String:
	var i := GameData.FACTIONS.find(faction)
	return GameData.FACTIONS[i - 1] if i > 0 else ""

## People have played a match to its end with these factions. Gives what that has opened.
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
	turn_time = f.get_value("settings", "turn_time", turn_time)
	var saved: Array = f.get_value("progress", "unlocked", [])
	unlocked = GameData.FACTIONS.filter(func(n): return n in saved or key_to(n) == "")
	# Older saves only tell what was opened, and that was done by playing the one before it.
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
	f.set_value("settings", "turn_time", turn_time)
	f.set_value("settings", "level", level)
	f.set_value("progress", "unlocked", unlocked)
	f.set_value("progress", "known", known)
	f.save(to)

func show_fullscreen(on: bool) -> void:
	fullscreen = on
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)
