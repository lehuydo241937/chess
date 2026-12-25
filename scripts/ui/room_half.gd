## The right half of the setup screen when the other player sits somewhere else: here one
## finds them. A stranger, or a friend with the code of a room.
class_name RoomHalf
extends Control

const WIDE := 440.0

var menu: MainMenu
var _col := VBoxContainer.new()
var _code := LineEdit.new()
var _shown := []  ## what the column was built for

func _init(m: MainMenu) -> void:
	menu = m
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	anchor_left = 0.5
	var shade := ColorRect.new()  # the cover of the menu is behind it
	shade.color = Color(0.03, 0.03, 0.07, 0.72)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	_col.custom_minimum_size.x = WIDE
	_col.set_anchors_preset(Control.PRESET_CENTER)
	_col.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_col.grow_vertical = Control.GROW_DIRECTION_BOTH
	_col.offset_left = 150  # the settings reach into this half
	_col.offset_right = 150
	_col.add_theme_constant_override("separation", 18)
	add_child(_col)
	_code.placeholder_text = "Code"
	_code.max_length = Lobby.CODE_LENGTH
	_code.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_code.add_theme_font_size_override("font_size", 30)
	_code.custom_minimum_size = Vector2(170, 0)
	_code.add_theme_stylebox_override("normal", Look.box(Color(0.03, 0.03, 0.06, 0.9), Color("8a6a35"), 2, 6, 6))
	_code.add_theme_stylebox_override("focus", Look.box(Color(0.03, 0.03, 0.06, 0.9), Look.GOLD, 2, 6, 6))
	_code.text_changed.connect(func(t):
		var at := _code.caret_column
		_code.text = t.to_upper()
		_code.caret_column = at)
	_code.text_submitted.connect(func(_t): join())
	Online.changed.connect(refresh)

func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and is_instance_valid(_code) and _code.get_parent() == null:
		_code.free()

func code_field() -> LineEdit:
	return _code

# --- What can be done ----------------------------------------------------

func find_anyone() -> void:
	menu.play_online("any")

func open_room() -> void:
	menu.play_online("open")

func join() -> void:
	if _code.text.strip_edges() != "":
		menu.play_online("join", _code.text.strip_edges())

func stop() -> void:
	Online.leave()

# --- Showing -------------------------------------------------------------

func refresh() -> void:
	var now := [Online.stage, Online.code, Online.problem]
	if now == _shown:
		return
	_shown = now
	for n in _col.get_children():
		_col.remove_child(n)
		if n.is_ancestor_of(_code):
			_code.get_parent().remove_child(_code)
		n.queue_free()
	if Online.stage == Connection.OFF:
		_show_ways()
	else:
		_show_waiting()

func _show_ways() -> void:
	_say("Find an opponent", 38, Look.IVORY, true)
	if Online.problem != "":
		_say(Online.problem, 22, Look.BAD.lightened(0.25))
	var anyone := Look.button("Play a stranger", find_anyone, 28, WIDE)
	anyone.tooltip_text = "Always with 2 minutes for a turn."
	_col.add_child(anyone)
	_col.add_child(Look.button("Open a room for a friend", open_room, 28, WIDE))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	row.add_child(_code)
	var go := Look.button("Join a friend", join, 28)
	go.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(go)
	_col.add_child(row)

func _show_waiting() -> void:
	match Online.stage:
		Connection.CONNECTING:
			_say("Connecting", 38, Look.IVORY, true)
		Connection.WAITING:
			if Online.code == "":
				_say("Looking for an opponent", 38, Look.IVORY, true)
			else:
				_say("Your friend needs this code", 28, Look.IVORY)
				_say(Online.code, 96, Look.GOLD, true)
				_col.add_child(Look.button("Copy", func(): DisplayServer.clipboard_set(Online.code), 24, WIDE))
		_:
			_say("Here they come", 38, Look.IVORY, true)
			return
	_col.add_child(Look.button("Cancel", stop, 24, WIDE))

func _say(text: String, letters: int, color: Color, title := false) -> void:
	var l := Look.label(text, letters, color, title)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = WIDE
	l.add_theme_color_override("font_outline_color", Color(0.04, 0.03, 0.06, 0.85))
	l.add_theme_constant_override("outline_size", 8)
	_col.add_child(l)
