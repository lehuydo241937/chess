## Title screen and match setup, in front of the drawn covers.
class_name MainMenu
extends Control

const LEVEL_TEXT := ["Easy. Makes mistakes, good for a first match.", "Medium. Makes few mistakes.", "Hard. Thinks further ahead and takes longer."]

## The name of the game, drawn by tools/cover like the covers.
const LOGO := "res://scr/ui/cover/logo.png"

## What can be chosen as the time for one turn, in seconds.
const TIMES := [0, 60, 120, 180]

var _cover := Cover.new()
var _root := Control.new()
var _page: Control
var _against_computer := true
var _human := 0
var _faction: Array = Session.factions.duplicate()
var _style: Array = Session.styles.duplicate()
var _level := 1
var _time := 120

func _ready() -> void:
	_level = Session.level
	_time = Session.turn_time
	_against_computer = Session.computer.has(true)
	_human = 1 if Session.computer[0] and not Session.computer[1] else 0
	set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_cover)
	_root.theme = Dress.theme(Dress.NONE)
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	open_title()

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
	_draw_setup()

func choose_opponent(computer: bool) -> void:
	_against_computer = computer
	_check_choices()
	_draw_setup()

## The player takes faction and deck along to the other side.
func set_human_side(side: int) -> void:
	if side != _human:
		_human = side
		_faction.reverse()
		_style.reverse()
	_draw_setup()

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
	_draw_setup()

func choose_level(level: int) -> void:
	_level = level
	_draw_setup()

## Seconds for each turn, 0 without a clock.
func choose_time(seconds: int) -> void:
	_time = seconds
	_draw_setup()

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

func _start() -> void:
	store_choices()
	Session.save()
	get_tree().change_scene_to_file("res://scenes/world.tscn")

func _draw_setup() -> void:
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", Dress.frame(Dress.NONE, 0.40, 36.0))
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 18)
	panel.add_child(col)
	var sides := HBoxContainer.new()
	sides.add_theme_constant_override("separation", 26)
	col.add_child(sides)
	# The person at the screen is always the left column against the computer.
	var order := [_human, 1 - _human] if _against_computer else [0, 1]
	for side in order:
		sides.add_child(_side_column(side))
	var against := HBoxContainer.new()
	against.add_theme_constant_override("separation", 12)
	against.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_child(against)
	against.add_child(Look.label("Play against", 23, Look.MUTED))
	against.add_child(_toggle("Computer", _against_computer, choose_opponent.bind(true)))
	against.add_child(_toggle("Second player", not _against_computer, choose_opponent.bind(false)))
	if _against_computer:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		col.add_child(row)
		row.add_child(Look.label("You play", 23, Look.MUTED))
		for side in 2:
			row.add_child(_toggle(Look.SIDE_NAME[side], side == _human, set_human_side.bind(side)))
		var gap := Control.new()
		gap.custom_minimum_size = Vector2(40, 0)
		row.add_child(gap)
		row.add_child(Look.label("Strength", 23, Look.MUTED))
		for i in ComputerPlayer.LEVELS.size():
			row.add_child(_toggle(ComputerPlayer.LEVELS[i], i == _level, choose_level.bind(i)))
		var note := Look.label(LEVEL_TEXT[_level], 20, Look.MUTED)
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(note)
	var clock := HBoxContainer.new()
	clock.add_theme_constant_override("separation", 12)
	clock.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_child(clock)
	clock.add_child(Look.label("Time for a turn", 23, Look.MUTED))
	for t in TIMES:
		clock.add_child(_toggle("No limit" if t == 0 else ("%d minute%s" % [t / 60, "" if t == 60 else "s"]), t == _time, choose_time.bind(t)))
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	buttons.add_theme_constant_override("separation", 16)
	col.add_child(buttons)
	buttons.add_child(Look.button("Back", open_title, 26, 180))
	var go := Look.button("Start the match", _start, 28, 320)
	go.add_theme_stylebox_override("normal", Dress.button(Dress.NONE, Color(1.45, 1.3, 1.0), 0.42))
	go.add_theme_color_override("font_color", Look.GOLD)
	buttons.add_child(go)
	_show_page(_centered(panel))

func _toggle(text: String, on: bool, pressed: Callable) -> Button:
	var b := Look.button(text, pressed, 23, 110)
	if on:
		b.add_theme_stylebox_override("normal", Dress.button(Dress.NONE, Color(1.45, 1.3, 1.0)))
		b.add_theme_color_override("font_color", Look.GOLD)
	return b

func _side_column(side: int) -> Control:
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(640, 0)
	col.add_theme_constant_override("separation", 10)
	var who: String = Look.SIDE_NAME[side]
	if _against_computer:
		who = "You, %s" % who if side == _human else "Computer, %s" % who
	col.add_child(Look.label(who, 30, Look.SIDE[side], true))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	col.add_child(row)
	for faction in GameData.FACTIONS:
		row.add_child(_faction_button(side, faction))
	var info: Dictionary = Look.FACTIONS[_faction[side]]
	var name_label := Look.label(_faction[side], 28, info.color.lightened(0.25), true)
	col.add_child(name_label)
	col.add_child(Look.paragraph(info.line, 21, Look.MUTED))
	col.add_child(Look.label("Deck", 18, Look.GOLD, true))
	for style in GameData.styles(_faction[side]):
		col.add_child(_deck_button(side, style))
	return col

func _faction_button(side: int, faction: String) -> Button:
	var info: Dictionary = Look.FACTIONS[faction]
	var on: bool = _faction[side] == faction
	var b := Look.button("", choose.bind(side, faction, ""), 20, 152)
	b.custom_minimum_size.y = 168
	b.tooltip_text = faction
	b.add_theme_stylebox_override("normal", Look.box(Color(info.color.darkened(0.72), 0.95), info.color if on else Look.LINE, 3 if on else 1, 10, 6))
	b.add_theme_stylebox_override("hover", Look.box(Color(info.color.darkened(0.6), 0.95), info.color, 3, 10, 6))
	var art := Look.picture(Look.hero_art(faction, "Queen" if faction == "Eldritch Pact" else "King", "Fighter"), 150)
	art.set_anchors_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 6
	art.offset_right = -6
	art.offset_top = 6
	art.offset_bottom = -6
	b.add_child(art)
	if not may_play(side, faction):
		b.disabled = true
		b.tooltip_text = lock_text(faction)
		b.add_theme_stylebox_override("disabled", Look.box(Color(info.color.darkened(0.86), 0.95), Look.LINE, 1, 10, 6))
		art.modulate = Color(0.10, 0.10, 0.14)
		b.add_child(_lock_sign(faction))
	return b

## A padlock, and below it the sign of the faction whose match opens it.
func _lock_sign(faction: String) -> Control:
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 2)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for part in [[Dress.path(Dress.NONE, "lock"), 74], [Dress.path(Session.key_to(faction), "emblem"), 52]]:
		var p := Look.picture(part[0], part[1])
		p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		col.add_child(p)
	return col

func _deck_button(side: int, style: String) -> Button:
	var on: bool = _style[side] == style
	var b := Look.button("", choose.bind(side, _faction[side], style), 20)
	b.custom_minimum_size.y = 104
	b.add_theme_stylebox_override("normal", Look.box(Color("4a3a18") if on else Look.RAISED, Look.GOLD if on else Look.LINE, 2 if on else 1, 8, 12))
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	col.offset_left = 16
	col.offset_right = -16
	col.offset_top = 9
	col.add_theme_constant_override("separation", 0)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(col)
	col.add_child(Look.label(style, 23, Look.IVORY, true))
	col.add_child(Look.paragraph(GameData.decks[_faction[side]][style].text, 20, Look.MUTED))
	return b
