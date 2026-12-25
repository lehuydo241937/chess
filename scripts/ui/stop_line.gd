## A line with a button on it that can be dragged. It rests on one of a few stops.
class_name StopLine
extends Control

signal moved(to: int)
signal let_go

const SLIDE := 0.12
const THICK := 10.0

var at := 0
var last := 0  ## the stops behind this one are dark: they are not for now
var off := false:  ## it cannot be moved now
	set(value):
		off = value
		mouse_default_cursor_shape = Control.CURSOR_ARROW if off else Control.CURSOR_POINTING_HAND
var _names: Array
var _place := 0.0  ## where the button is, 0 to 1
var held := false  ## it follows the mouse
var _tween: Tween

func _init(names: Array) -> void:
	_names = names
	last = names.size() - 1
	custom_minimum_size = MatchConfig.TRACK
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	off = false
	Look.touchable(self)

func text() -> String:
	return _names[at]

func line_length() -> float:
	return size.x

func set_at(to: int) -> void:
	at = to
	if not held:
		_glide()

## The button is held over this part of the line, 0 to 1. The nearest stop counts.
func drag_to(part: float) -> void:
	if off:
		return
	var to := mini(roundi(clampf(part, 0.0, 1.0) * (_names.size() - 1)), last)
	if to != at:
		at = to
		Sound.press("notch", self)
		moved.emit(to)
	if not held:
		_glide()

func _glide() -> void:
	var to := at / float(_names.size() - 1)
	if _tween != null:
		_tween.kill()
	if Session.instant or not is_inside_tree():
		_slide(to)
		return
	_tween = create_tween()
	_tween.tween_method(_slide, _place, to, SLIDE).set_trans(Tween.TRANS_SINE)

func _slide(to: float) -> void:
	_place = to
	queue_redraw()

func _gui_input(e: InputEvent) -> void:
	if off:
		return
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		held = e.pressed
		if held:
			_follow(e.position.x)
		else:
			_glide()
			let_go.emit()
	elif e is InputEventMouseMotion and held:
		accept_event()
		_follow(e.position.x)

func _follow(x: float) -> void:
	if _tween != null:
		_tween.kill()
	_slide(clampf((x - size.y / 2) / (size.x - size.y), 0.0, last / float(_names.size() - 1)))
	drag_to(_place)

func _draw() -> void:
	var y := size.y / 2
	var x := lerpf(y, size.x - y, _place)
	draw_style_box(MatchConfig.groove(Color("0b0b12"), THICK / 2), Rect2(0, y - THICK / 2, size.x, THICK))
	draw_style_box(MatchConfig.groove(Look.GOLD.darkened(0.25), THICK / 2), Rect2(0, y - THICK / 2, x, THICK))
	for i in _names.size():
		var s := Vector2(lerpf(y, size.x - y, i / float(_names.size() - 1)), y)
		var r := 8.0
		draw_colored_polygon(PackedVector2Array([s + Vector2(0, -r), s + Vector2(r, 0), s + Vector2(0, r), s + Vector2(-r, 0)]), Look.GOLD if s.x <= x + 1 else Color("6d5c3a") if i <= last else Color("2b2620"))
	MatchConfig.draw_button(self, x)
