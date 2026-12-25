## A few names side by side, one of which is on. All of them can be read, so nobody has to
## try what else there is.
class_name ChoiceBar
extends Control

signal picked(to: int)

const SLIDE := 0.16
const RIM := 4.0

var on := 0
var _names: Array
var _fill: Array   ## colour behind each name while it is on
var _place := 0.0  ## where the light tile is, counted in names
var _over := -1    ## the mouse is on this one
var _tween: Tween

func _init(names: Array, fill: Array, wide: float) -> void:
	_names = names
	_fill = fill
	custom_minimum_size = Vector2(wide, MatchConfig.TRACK.y)
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	mouse_exited.connect(func():
		_over = -1
		queue_redraw())

func text() -> String:
	return _names[on]

func pick(to: int) -> void:
	if to != on:
		picked.emit(to)

func set_on(to: int) -> void:
	if to == on:
		return
	on = to
	if _tween != null:
		_tween.kill()
	if Session.instant or not is_inside_tree():
		_slide(to)
		return
	_tween = create_tween()
	_tween.tween_method(_slide, _place, float(to), SLIDE).set_trans(Tween.TRANS_SINE)

func _slide(to: float) -> void:
	_place = to
	queue_redraw()

func _at(p: Vector2) -> int:
	return clampi(int(p.x / size.x * _names.size()), 0, _names.size() - 1)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		if _at(e.position) != _over:
			_over = _at(e.position)
			Sound.touch(self)
			queue_redraw()
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if _at(e.position) != on:
			Sound.press("notch", self)
		pick(_at(e.position))

func _draw() -> void:
	draw_style_box(MatchConfig.groove(Color("0b0b12"), size.y / 2), Rect2(Vector2.ZERO, size))
	var wide := size.x / _names.size()
	var near := floori(_place)
	var fill: Color = _fill[near].lerp(_fill[mini(near + 1, _fill.size() - 1)], _place - near)
	var tile := Look.box(fill, Look.GOLD, 2, int(size.y / 2 - RIM), 0)
	draw_style_box(tile, Rect2(_place * wide + RIM, RIM, wide - 2 * RIM, size.y - 2 * RIM))
	for i in _names.size():
		var letters := Look.MUTED.lerp(Look.IVORY, clampf(1.0 - absf(_place - i), 0.55 if i == _over else 0.0, 1.0))
		draw_string(Look.title_font(), Vector2(i * wide, size.y / 2 + 7), _names[i], HORIZONTAL_ALIGNMENT_CENTER, wide, 19, letters)
