class_name MainMenu
extends Control

const LOGO := "res://scr/ui/cover/logo.png"

enum {PVE, LOCAL, ONLINE}
const MODE_NAME := ["PVE", "Local PVP", "Online PVP"]
const LEVEL_NAME := ComputerPlayer.LEVELS
const LEVEL_NOTE := ["many mistakes", "few mistakes", "thinks ahead"]
const ANY := Lobby.ANY
const TIMES := [60, 120, 180, 0, ANY]
const TIME_NAME := ["Blitz", "Standard", "Long", "Endless", "Any"]
const TIME_NOTE := ["1 minute", "2 minutes", "3 minutes", "no limit", "all are fine"]

static var opens_setup := false

var _cover := Cover.new()
var _root := Control.new()
var _page: Control
var _note: Label
var _mode := PVE
var _human := 0
var _faction: Array = Session.factions.duplicate()
var _style: Array = Session.styles.duplicate()
var _level := 1
var _time := 120
var _any_time := false

func _ready() -> void:
	_level = Session.level
	_time = Session.turn_time
	_any_time = Session.any_time
	_mode = ONLINE if Session.play_online else PVE if Session.computer.has(true) else LOCAL
	_human = 1 if Session.computer[0] and not Session.computer[1] else 0
	set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_cover)
	_root.theme = Dress.theme(Dress.NONE)
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	Online.changed.connect(_on_line)
	Sound.want({"menu": 1.0})
	open_title()
	if opens_setup:
		opens_setup = false
		open_setup()

func cover() -> Cover:
	return _cover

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
	_note = null
	if Session.known.is_empty() and Session.reports and Reporter.address() != "":
		_note = Look.label(SettingsPanel.ABOUT_REPORTS + "\nYou can turn it off in the settings.", 21)
		_note.add_theme_stylebox_override("normal", Look.box(Color("14110d", 0.86), Color("8a6a35"), 1, 8, 14))
		_note.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
		_note.offset_left = 120
		_note.offset_top = -36
		_note.offset_bottom = -36
		_note.grow_vertical = Control.GROW_DIRECTION_BEGIN
		page.add_child(_note)
	_show_page(page)

func report_note() -> Label:
	return _note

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

func open_setup() -> void:
	_check_choices()
	_show_page(SetupView.new(self))

func setup() -> SetupView:
	return _page as SetupView

func _refresh() -> void:
	if setup() != null:
		setup().refresh()

func choose_mode(to: int) -> void:
	if is_online() and to != ONLINE:
		Online.leave()
	_mode = to
	Session.play_online = is_online()
	_check_choices()
	_refresh()

static func modes() -> Array:
	return MODE_NAME if Connection.address() != "" else MODE_NAME.slice(0, ONLINE)

func mode() -> int:
	return _mode

func is_online() -> bool:
	return _mode == ONLINE

func play_online(want: String, code := "") -> void:
	store_choices()
	Session.save()
	Online.play(want, _faction[_human], _style[_human], turn_time(), code)

func accept_clash() -> void:
	Online.play("join", _faction[_human], _style[_human], Online.clash.time, Online.clash.code)

func _on_line() -> void:
	if setup() != null:
		setup().show_line()
	if is_online() and Online.stage == Connection.PLAYING and not Session.instant:
		get_tree().change_scene_to_file("res://scenes/world.tscn")

func tell_room() -> void:
	if is_online():
		Online.change(_faction[_human], _style[_human], turn_time())

func set_human_side(side: int) -> void:
	if side != _human:
		_human = side
		_faction.reverse()
		_style.reverse()
	_refresh()

func may_play(side: int, faction: String) -> bool:
	return Session.is_unlocked(faction) or (against_computer() and side != _human)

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
	tell_room()
	_refresh()

func choose_level(to: int) -> void:
	_level = to
	_refresh()

func choose_time(seconds: int, for_good := true) -> void:
	_any_time = seconds == ANY
	Session.any_time = _any_time
	if not _any_time:
		_time = seconds
	if for_good:
		tell_room()
	_refresh()

func against_computer() -> bool:
	return _mode == PVE

func human_side() -> int:
	return _human

func level() -> int:
	return _level

func turn_time() -> int:
	return ANY if _any_time and is_online() else _time

static func time_in_words(seconds: int) -> String:
	return "Turn length: " + ("any" if seconds == ANY else TIME_NOTE[TIMES.find(seconds)])

func faction_of(side: int) -> String:
	return _faction[side]

func style_of(side: int) -> String:
	return _style[side]

func store_choices() -> void:
	Session.factions = _faction.duplicate()
	Session.styles = _style.duplicate()
	Session.computer = [against_computer() and _human == 1, against_computer() and _human == 0]
	Session.level = _level
	Session.match_seed = 0
	Session.turn_time = _time

func start() -> void:
	if is_online():
		play_online("any")
		return
	store_choices()
	Session.save()
	get_tree().change_scene_to_file("res://scenes/world.tscn")
