class_name SettingsPanel
extends PanelContainer

signal closed

func _init() -> void:
	theme = Look.theme()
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
	var full := CheckButton.new()
	full.text = "Fullscreen"
	full.focus_mode = Control.FOCUS_NONE
	full.button_pressed = Session.fullscreen
	full.toggled.connect(func(on): Session.show_fullscreen(on))
	col.add_child(full)
	col.add_child(Look.button("Back", func():
		Session.save()
		closed.emit(), 26))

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
	s.value_changed.connect(changed)
	row.add_child(s)
	col.add_child(row)
