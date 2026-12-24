## Which keys do what right now, as a row of key caps. They can be clicked as well.
class_name KeyGuide
extends HBoxContainer

var _uses := {}  ## key cap -> what it does

func _init() -> void:
	alignment = BoxContainer.ALIGNMENT_CENTER
	add_theme_constant_override("separation", 8)

## entries: [[[name of the key, what it does], ...], what to say about it]
func tell(entries: Array) -> void:
	_uses.clear()
	for c in get_children():
		remove_child(c)
		c.queue_free()
	for entry in entries:
		if get_child_count() > 0:
			var gap := Control.new()
			gap.custom_minimum_size.x = 22
			add_child(gap)
		for key in entry[0]:
			_uses[key[0]] = key[1]
			var b := Look.button(key[0], key[1], 20, 36)
			b.custom_minimum_size.y = 36
			b.add_theme_font_override("font", load("res://scr/ui/fonts/AlegreyaSans-Bold.ttf"))
			for state in ["normal", "hover", "pressed"]:
				b.add_theme_stylebox_override(state, cap_box(state))
			for color in ["font_color", "font_hover_color", "font_pressed_color"]:
				b.add_theme_color_override(color, Color("231d18"))
			add_child(b)
		add_child(Look.label(entry[1], 21, Look.IVORY))

func keys() -> Array:
	return _uses.keys()

func use(key: String) -> void:
	if _uses.has(key):
		_uses[key].call()

static func cap_box(state := "normal") -> StyleBoxFlat:
	var b := Look.box({"normal": Color("e3d8bf"), "hover": Color("fff6df"), "pressed": Color("c4b797")}[state], Color("8b7c5e"), 1, 7, 4)
	b.border_width_bottom = 2 if state == "pressed" else 5
	b.content_margin_left = 8
	b.content_margin_right = 8
	return b

## A key cap that is only looked at, for buttons that have a key.
static func cap(text: String) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", cap_box())
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(Look.label(text, 17, Color("231d18")))
	return p
