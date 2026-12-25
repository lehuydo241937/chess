## Title screen and match setup, in front of the drawn covers.
class_name MainMenu
extends Control

## The name of the game, drawn by tools/cover like the covers.
const LOGO := "res://scr/ui/cover/logo.png"

const LEVEL_NAME := ComputerPlayer.LEVELS
const LEVEL_NOTE := ["many mistakes", "few mistakes", "thinks ahead"]
## What can be chosen as the time for one turn, in seconds, from short to long.
const TIMES := [60, 120, 180, 0]
const TIME_NAME := ["Blitz", "Standard", "Long", "Endless"]
const TIME_NOTE := ["1 minute", "2 minutes", "3 minutes", "no limit"]

## The menu begins with the setup and not with the title. Only once.
static var opens_setup := false

var _cover := Cover.new()
var _root := Control.new()
var _page: Control
var _against_computer := true
var _online := false
var _human := 0
var _faction: Array = Session.factions.duplicate()
var _style: Array = Session.styles.duplicate()
var _level := 1
var _time := 120

func _ready() -> void:
	_level = Session.level
	_time = Session.turn_time
	_online = Session.play_online
	_against_computer = Session.computer.has(true) and not _online
	_human = 1 if Session.computer[0] and not Session.computer[1] else 0
	set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_cover)
	_root.theme = Dress.theme(Dress.NONE)
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	Online.changed.connect(_on_line)
	open_title()
	if opens_setup:
		opens_setup = false
		open_setup()

func cover() -> Cover:
	return _cover

# --- Pages ---------------------------------------------------------------

func _show_page(p: Control) -> void:
	if _page != null:
		_root.remove_child(_page)
		_page.queue_free()
	_page = p
	_root.add_child(p)

func open_title() -> void:
	Online.leave()
	_cover.change()
	var page := Control.new()
	page.set_anchors_preset(Control.PRESET_FULL_RECT)
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shade := TextureRect.new()
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.colors = PackedColorArray([Color(0.03, 0.04, 0.09, 0.6), Color(0.03, 0.04, 0.09, 0.0)])
	g.fill_to = Vector2(1, 0)
	shade.texture = g
	shade.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	shade.offset_right = 860
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(shade)
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_CENTER_LEFT)
	col.offset_left = 120
	col.offset_top = -410
	col.add_theme_constant_override("separation", 16)
	page.add_child(col)
	var title := TextureRect.new()
	title.texture = load(LOGO)
	title.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	title.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	title.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	title.custom_minimum_size = Vector2(580, 321)
	title.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(title)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 14)
	col.add_child(gap)
	for item in [["Play", open_setup], ["Compendium", open_compendium], ["How to play", _open_panel.bind("help")], ["Settings", _open_panel.bind("settings")], ["Quit", _quit]]:
		var b := Look.button(item[0], item[1], 30, 360)
		b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		col.add_child(b)
	_show_page(page)

func _open_panel(which: String) -> void:
	var panel: PanelContainer = HelpPanel.new() if which == "help" else SettingsPanel.new()
	panel.closed.connect(open_title)
	_show_page(_centered(panel))

func open_compendium() -> void:
	var book := Compendium.new()
	book.closed.connect(open_title)
	_show_page(_centered(book))

func _centered(panel: Control) -> Control:
	var c := CenterContainer.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.add_child(panel)
	return c

func _quit() -> void:
	get_tree().quit()

# --- Match setup ---------------------------------------------------------

func open_setup() -> void:
	_check_choices()
	_show_page(SetupView.new(self))

## The setup, while it is open.
func setup() -> SetupView:
	return _page as SetupView

func _refresh() -> void:
	if setup() != null:
		setup().refresh()

func choose_opponent(computer: bool) -> void:
	_against_computer = computer
	if computer:
		set_online(false)
	_check_choices()
	_refresh()

## Two people: at this PC, or one of them somewhere else.
func set_online(on: bool) -> void:
	if on:
		_against_computer = false
	elif _online:
		Online.leave()
	_online = on
	Session.play_online = on
	_check_choices()
	_refresh()

func is_online() -> bool:
	return _online

func play_online(want: String, code := "") -> void:
	store_choices()
	Session.save()
	Online.play(want, _faction[_human], _style[_human], _time, code)

func _on_line() -> void:
	if _online and Online.stage == Connection.PLAYING and not Session.instant:
		get_tree().change_scene_to_file("res://scenes/world.tscn")

## A room that is open already takes over what is changed.
func _tell_room() -> void:
	if _online:
		Online.change(_faction[_human], _style[_human], _time)

## The player takes faction and deck along to the other side.
func set_human_side(side: int) -> void:
	if side != _human:
		_human = side
		_faction.reverse()
		_style.reverse()
	_refresh()

## People play what they have unlocked. The computer plays everything.
func may_play(side: int, faction: String) -> bool:
	return Session.is_unlocked(faction) or (_against_computer and side != _human)

func _check_choices() -> void:
	for side in 2:
		if not may_play(side, _faction[side]):
			_faction[side] = Session.unlocked[0]
		if not _style[side] in GameData.styles(_faction[side]):
			_style[side] = GameData.styles(_faction[side])[0]

func lock_text(faction: String) -> String:
	return "%s is locked.\nFinish a match as %s to unlock it." % [faction, Session.key_to(faction)]

func choose(side: int, faction: String, style: String) -> void:
	if not may_play(side, faction):
		return
	_faction[side] = faction
	_style[side] = style if style in GameData.styles(faction) else GameData.styles(faction)[0]
	_tell_room()
	_refresh()

func choose_level(to: int) -> void:
	_level = to
	_refresh()

## Seconds for each turn, 0 without a clock.
func choose_time(seconds: int) -> void:
	_time = seconds
	_tell_room()
	_refresh()

func against_computer() -> bool:
	return _against_computer

## The side of the left half: the person at the screen, or the first of two.
func human_side() -> int:
	return _human

func level() -> int:
	return _level

func turn_time() -> int:
	return _time

func faction_of(side: int) -> String:
	return _faction[side]

func style_of(side: int) -> String:
	return _style[side]

func store_choices() -> void:
	Session.factions = _faction.duplicate()
	Session.styles = _style.duplicate()
	Session.computer = [_against_computer and _human == 1, _against_computer and _human == 0]
	Session.level = _level
	Session.match_seed = 0
	Session.turn_time = _time

func start() -> void:
	store_choices()
	Session.save()
	get_tree().change_scene_to_file("res://scenes/world.tscn")
