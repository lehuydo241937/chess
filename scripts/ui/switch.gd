## A switch with two ends. The name of what is on stands inside, where the button is not.
class_name Switch
extends Control

signal switched(to: int)

const SLIDE := 0.16

var on := 0  ## 0 left, 1 right
var off := false:  ## it cannot be moved now
	set(value):
		off = value
		mouse_default_cursor_shape = Control.CURSOR_ARROW if off else Control.CURSOR_POINTING_HAND
var _names: Array
var _fill: Array   ## colour of the inside, for each end
var _letters: Array  ## colour of the name, for each end
var _place := 0.0  ## where the button is, 0 to 1
var _tween: Tween

func _init(names: Array, fill: Array, letters: Array) -> void:
	_names = names
	_fill = fill
	_letters = letters
	custom_minimum_size = MatchConfig.TRACK
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	Look.touchable(self)

func text() -> String:
	return _names[on]

func press() -> void:
	if off:
		return
	switched.emit(1 - on)

func set_on(to: int) -> void:
	if to == on and _tween == null:
		_place = to
		queue_redraw()
		return
	on = to
	if _tween != null:
		_tween.kill()
	if Session.instant or not is_inside_tree():
		_slide(to)
		return
	_tween = create_tween()
	_tween.tween_method(_slide, _place, float(to), SLIDE).set_trans(Tween.TRANS_SINE)
	_tween.tween_callback(func(): _tween = null)

func _slide(to: float) -> void:
	_place = to
	queue_redraw()

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if not off:
			Sound.press("notch", self)
		press()

func _draw() -> void:
	var fill: Color = _fill[0].lerp(_fill[1], _place)
	draw_style_box(MatchConfig.groove(fill, size.y / 2), Rect2(Vector2.ZERO, size))
	var font := Look.title_font()
	var free := size.x - size.y
	var left := 0.0 if on == 1 else size.y
	var letters: Color = _letters[on]
	letters.a = absf(_place - (1 - on))  # it comes in with the button
	draw_string(font, Vector2(left, size.y / 2 + 8), text(), HORIZONTAL_ALIGNMENT_CENTER, free, 22, letters)
	MatchConfig.draw_button(self, lerpf(size.y / 2, size.x - size.y / 2, _place))
