## Names the hero while its transformation scene runs.
class_name TitleCard
extends Control

const BAR := 84.0

var _name := Look.label("", 76, Look.IVORY, true)
var _line := Look.label("", 28, Look.IVORY)
var _skip := Look.label("Click to skip", 20, Look.MUTED)
var _color := Look.GOLD
var _amount := 0.0

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	for l: Label in [_name, _line, _skip]:
		l.add_theme_color_override("font_outline_color", Color(0.02, 0.03, 0.06, 0.9))
		l.add_theme_constant_override("outline_size", 10)
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(l)

func set_unit(u: UnitState, color: Color) -> void:
	_color = color
	_name.text = u.title()
	_line.text = u.faction
	if u.form == "hero":
		_line.text += "   %s %s" % [u.base, u.role]
	_line.add_theme_color_override("font_color", color.lightened(0.35))
	for l: Label in [_name, _line, _skip]:
		l.reset_size()

func title() -> String:
	return _name.text

func show_up(amount: float) -> void:
	_amount = amount
	visible = amount > 0.0
	var slide := (1.0 - ease(amount, 0.3)) * -260.0
	_name.position = Vector2(92 + slide, size.y - BAR - 150)
	_line.position = Vector2(96 + slide * 1.5, size.y - BAR - 58)
	_skip.position = Vector2(size.x - _skip.size.x - 40, size.y - BAR + 28)
	modulate.a = clampf(amount * 2.0, 0.0, 1.0)
	queue_redraw()

func _draw() -> void:
	var tall := BAR * _amount
	draw_rect(Rect2(0, 0, size.x, tall), Color(0.02, 0.025, 0.05))
	draw_rect(Rect2(0, size.y - tall, size.x, tall), Color(0.02, 0.025, 0.05))
	draw_rect(Rect2(64, size.y - BAR - 142, 8, 118 * _amount), _color)
