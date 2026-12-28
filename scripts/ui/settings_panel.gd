class_name SettingsPanel
extends PanelContainer

signal closed

const ABOUT_REPORTS := "The moves, the result and the last pieces of your matches\nare sent to the maker of the game. Nothing about you."

func _init(faction := Dress.NONE) -> void:
	theme = Dress.theme(faction)
	add_theme_stylebox_override("panel", Dress.frame(faction, 0.40, 38.0))
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(560, 0)
	col.add_theme_constant_override("separation", 18)
	add_child(col)
	var head := Look.label("Settings", 42, Look.IVORY, true)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(head)
	_slider(col, "Music", Session.music, 0.0, 1.0, Sound.set_music)
	_slider(col, "Sounds", Session.effects, 0.0, 1.0, func(v): Session.effects = v)
	_slider(col, "Animation speed", Session.speed, 0.5, 3.0, func(v): Session.speed = v)
	_switch(col, "Fullscreen", Session.fullscreen, func(on): Session.show_fullscreen(on))
	_switch(col, "Transformation scenes", Session.scenes, func(on): Session.scenes = on)
	_switch(col, "Hints", Session.hints, func(on): Session.hints = on)
	if Reporter.address() != "":
		_switch(col, "Send match reports", Session.reports, func(on): Session.reports = on).tooltip_text = ABOUT_REPORTS
	col.add_child(Look.button("Back", func():
		Session.save()
		closed.emit(), 26))

func _switch(col: Control, text: String, on: bool, changed: Callable) -> CheckButton:
	var b := CheckButton.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.button_pressed = on
	b.toggled.connect(func(to):
		changed.call(to)
		Sound.press("notch", b))
	Look.touchable(b)
	col.add_child(b)
	return b

func _slider(col: Control, text: String, value: float, low: float, high: float, changed: Callable) -> void:
	var row := HBoxContainer.new()
	var name_label := Look.label(text, 24)
	name_label.custom_minimum_size = Vector2(210, 0)
	row.add_child(name_label)
	var s := HSlider.new()
	s.min_value = low
	s.max_value = high
	s.step = 0.05
	s.value = value
	s.focus_mode = Control.FOCUS_NONE
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	s.custom_minimum_size = Vector2(0, 24)
	s.value_changed.connect(func(to):
		changed.call(to)
		Sound.press("notch", s))
	Look.touchable(s)
	row.add_child(s)
	col.add_child(row)
