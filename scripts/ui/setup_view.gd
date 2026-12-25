## The screen before a match: the left half is the player, the right half the opponent, and the
## settings of the match stand on the line between them.
class_name SetupView
extends Control

const HALF_KEYS := [[KEY_A, KEY_D, KEY_W, KEY_S], [KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN]]

var menu: MainMenu
var halves: Array[DeckHalf] = []
var config: MatchConfig
var room: RoomHalf  ## in the place of the right half, if the opponent is online
var _go: Button
var _back: Button

func _init(m: MainMenu) -> void:
	menu = m
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in 2:
		halves.append(DeckHalf.new(m, i == 1))
		add_child(halves[i])
	room = RoomHalf.new(m)
	add_child(room)
	var line := TextureRect.new()
	line.texture = load("res://scr/ui/decks/split.png")
	line.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	line.stretch_mode = TextureRect.STRETCH_SCALE
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.set_anchors_preset(Control.PRESET_FULL_RECT)
	line.anchor_left = 0.5
	line.anchor_right = 0.5
	line.offset_left = -24
	line.offset_right = 24
	add_child(line)
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_CENTER)
	col.grow_horizontal = Control.GROW_DIRECTION_BOTH
	col.grow_vertical = Control.GROW_DIRECTION_BOTH
	col.offset_top = -50
	col.offset_bottom = -50
	col.add_theme_constant_override("separation", 14)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(col)
	config = MatchConfig.new(m)
	col.add_child(config)
	_go = _button("Start", "Enter", m.start, 34, 330)
	_go.add_theme_stylebox_override("normal", Dress.button(Dress.NONE, Color(1.45, 1.3, 1.0), 0.42))
	_go.add_theme_color_override("font_color", Look.GOLD)
	col.add_child(_go)
	_back = _button("Back", "Esc", m.open_title, 24, 220)
	col.add_child(_back)
	refresh()

func refresh() -> void:
	for h in halves:
		h.refresh()
	config.refresh()
	halves[1].visible = not menu.is_online()
	room.visible = menu.is_online()
	show_line()

## What the line to the server is doing.
func show_line() -> void:
	room.refresh()
	_go.text = "Find match" if menu.is_online() else "Start"
	_go.disabled = menu.is_online() and Online.stage != Connection.OFF

func start_button() -> Button:
	return _go

func back_button() -> Button:
	return _back

func _button(text: String, key: String, pressed: Callable, letters: int, wide: float) -> Button:
	var b := Look.button(text, pressed, letters, wide)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var cap := KeyGuide.cap(key)
	cap.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	cap.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	cap.grow_vertical = Control.GROW_DIRECTION_BOTH
	cap.offset_left = -20
	cap.offset_right = -20
	b.add_child(cap)
	return b

func _unhandled_key_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		var here := get_viewport()
		if take_key(e):
			here.set_input_as_handled()

## Letters count by their place on the keyboard, so they lie in a cross everywhere.
func take_key(e: InputEventKey) -> bool:
	match e.keycode:
		KEY_ESCAPE:
			Sound.play("click")
			menu.open_title()
			return true
		KEY_ENTER, KEY_KP_ENTER:
			if _go.disabled:
				return false
			Sound.play("click")
			menu.start()
			return true
	for i in 1 if menu.is_online() else 2:
		var which: int = HALF_KEYS[i].find(e.physical_keycode if i == 0 else e.keycode)
		var cap: String = DeckHalf.KEYS[i][which] if which >= 0 else ""
		if cap in halves[i].guide.keys():
			Sound.play("click")
			halves[i].guide.use(cap)
			return true
	return false
