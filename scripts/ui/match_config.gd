## The settings of a match, on the line between the two players. Name, track and value stand
## in three columns. All tracks are as large, and their middle is the middle of the screen.
class_name MatchConfig
extends PanelContainer

const TRACK := Vector2(196, 44)
const SIDE_COLUMN := 104.0

var menu: MainMenu
var mode := Switch.new(["PVE", "PVP"], [Color("1d3a55"), Color("6b1f1c")], [Look.IVORY, Look.IVORY])
var side := Switch.new(["White", "Black"], [Color("e8dfca"), Color("121118")], [Color("231d18"), Look.IVORY])
## Where the second player sits.
var place := Switch.new(["Here", "Online"], [Color("3a3226"), Color("1d3a55")], [Look.IVORY, Look.IVORY])
var level := StopLine.new(MainMenu.LEVEL_NAME)
var time := StopLine.new(MainMenu.TIME_NAME)
var _side_row: Control
var _place_row: Control
var _level_row: Control
var _level_value: VBoxContainer
var _time_value: VBoxContainer

func _init(m: MainMenu) -> void:
	menu = m
	add_theme_stylebox_override("panel", Dress.frame(Dress.NONE, 0.34, 28.0, 0.92))
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 14)
	add_child(col)
	col.add_child(_row("Mode", mode, null))
	_side_row = _row("Side", side, null)
	col.add_child(_side_row)
	_place_row = _row("Opponent", place, null)
	col.add_child(_place_row)
	_level_value = _value()
	_level_row = _row("Difficulty", level, _level_value)
	col.add_child(_level_row)
	_time_value = _value()
	col.add_child(_row("Turn length", time, _time_value))
	mode.switched.connect(func(to): menu.choose_opponent(to == 0))
	side.switched.connect(func(to): menu.set_human_side(to))
	place.switched.connect(func(to): menu.set_online(to == 1))
	level.moved.connect(func(to): menu.choose_level(to))
	time.moved.connect(func(to): menu.choose_time(MainMenu.TIMES[to]))
	refresh()

func refresh() -> void:
	mode.set_on(0 if menu.against_computer() else 1)
	side.set_on(menu.human_side())
	level.off = not menu.against_computer()
	level.set_at(menu.level())
	place.set_on(int(menu.is_online()))
	side.off = menu.is_online()  # the server draws lots
	_side_row.modulate.a = 0.32 if side.off else 1.0
	_place_row.visible = not menu.against_computer()
	_level_row.visible = menu.against_computer()
	time.set_at(maxi(0, MainMenu.TIMES.find(menu.turn_time())))
	_say(_level_value, level.text(), MainMenu.LEVEL_NOTE[level.at])
	_say(_time_value, time.text(), MainMenu.TIME_NOTE[time.at])

func _row(text: String, track: Control, value: Control) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	row.custom_minimum_size.y = 50
	var l := Look.label(text, 22, Look.MUTED)
	l.custom_minimum_size.x = SIDE_COLUMN
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(l)
	row.add_child(track)
	if value == null:  # the name stands inside the switch
		value = Control.new()
		value.mouse_filter = Control.MOUSE_FILTER_IGNORE
	value.custom_minimum_size.x = SIDE_COLUMN
	row.add_child(value)
	return row

func _value() -> VBoxContainer:
	var v := VBoxContainer.new()
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.add_theme_constant_override("separation", -4)
	v.add_child(Look.label("", 22, Look.GOLD))
	v.add_child(Look.label("", 17, Look.MUTED))
	return v

func _say(v: VBoxContainer, text: String, note: String) -> void:
	v.get_child(0).text = text
	v.get_child(1).text = note

# --- What switches and lines are made of ----------------------------------

static func groove(fill: Color, radius: float) -> StyleBoxFlat:
	var b := Look.box(fill, Color("8a6a35"), 2, int(radius), 0)
	b.shadow_color = Color(0, 0, 0, 0.35)
	b.shadow_size = 3
	return b

## The golden King that is pushed about.
static func draw_button(on: Control, x: float) -> void:
	var r := on.size.y / 2 + 4
	on.draw_circle(Vector2(x, on.size.y / 2 + 2), r * 0.86, Color(0, 0, 0, 0.45))
	on.draw_texture_rect(Dress.picture(Dress.NONE, "emblem"), Rect2(x - r, on.size.y / 2 - r, 2 * r, 2 * r), false)
