## One playing card. Drawn at full size and scaled down while it sits in the hand.
class_name CardView
extends Control

const SIZE := Vector2(240, 344)

var card := ""
var faction := ""
var playable := true:
	set(value):
		playable = value
		_dim()
## Being read: shown clearly even if it cannot be played.
var lifted := false:
	set(value):
		lifted = value
		_dim()
var chosen := false:
	set(value):
		chosen = value
		_frame()

var _back := Panel.new()
var _shade: Panel

func _init(card_id := "", card_faction := "", face_down := false) -> void:
	card = card_id
	faction = card_faction
	custom_minimum_size = SIZE
	size = SIZE
	pivot_offset = Vector2(SIZE.x / 2, SIZE.y)
	theme = Look.theme()
	_back.set_anchors_preset(Control.PRESET_FULL_RECT)
	_back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_back)
	_frame()
	if face_down:
		_fill_back()
	else:
		_fill_front()

func _dim() -> void:
	if _shade != null:
		_shade.visible = not playable and not lifted

func _edge() -> Color:
	if card == "" or GameData.cards[card].faction == "":
		return Color("c9c2b2")
	return Look.FACTIONS[GameData.cards[card].faction].color

func _frame() -> void:
	var s := Look.box(Look.PANEL, Look.GOLD if chosen else _edge(), 5 if chosen else 3, 14, 0)
	s.shadow_color = Color(Look.GOLD, 0.45) if chosen else Color(0, 0, 0, 0.45)
	s.shadow_size = 16 if chosen else 9
	_back.add_theme_stylebox_override("panel", s)

func _fill_back() -> void:
	var q := Look.label("?", 130, Color(Look.TYPE_COLOR.Trap, 0.9), true)
	q.set_anchors_preset(Control.PRESET_FULL_RECT)
	q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	q.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(q)

func _fill_front() -> void:
	var d: Dictionary = GameData.cards[card]
	var tone: Color = Look.TYPE_COLOR[d.type]
	var window := Panel.new()
	window.position = Vector2(12, 12)
	window.size = Vector2(216, 156)
	window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	window.add_theme_stylebox_override("panel", Look.box(tone.darkened(0.62), tone.darkened(0.2), 1, 8, 0))
	add_child(window)
	var art := Look.picture(Look.card_art(card, faction), 146)
	art.position = Vector2(47, 17)
	art.size = Vector2(146, 146)
	add_child(art)
	var ribbon := Look.label(Look.TYPE_NAME[d.type].to_upper(), 15, tone.lightened(0.35))
	ribbon.position = Vector2(12, 172)
	ribbon.size = Vector2(216, 20)
	ribbon.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(ribbon)
	var title := Look.label(d.name, 23 if d.name.length() < 15 else 20, Look.IVORY, true)
	title.position = Vector2(8, 191)
	title.size = Vector2(224, 28)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(title)
	var text := Look.paragraph(d.text, 20, Color("e6dfd1"))
	if d.type == "Transformation":
		text.text = d.text + "\nPawn 2, Knight or Bishop 3, Rook 4, Queen 5, King 8."
		text.add_theme_font_size_override("font_size", 18)
	elif d.text.length() > 92:
		text.add_theme_font_size_override("font_size", 18)
	text.position = Vector2(16, 221)
	text.size = Vector2(208, 114)
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	text.add_theme_constant_override("line_spacing", -3)
	add_child(text)
	var gem := Panel.new()
	gem.position = Vector2(-8, -8)
	gem.size = Vector2(52, 52)
	gem.mouse_filter = Control.MOUSE_FILTER_IGNORE
	gem.add_theme_stylebox_override("panel", Look.box(Color("2558b8"), Color("9cc6ff"), 3, 26, 0))
	add_child(gem)
	var cost := CardRules.cost(card)
	var price := Look.label("2+" if d.type == "Transformation" else str(cost), 25 if d.type == "Transformation" else 30, Color.WHITE, true)
	price.set_anchors_preset(Control.PRESET_FULL_RECT)
	price.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	price.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	gem.add_child(price)
	_shade = Panel.new()
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shade.add_theme_stylebox_override("panel", Look.box(Color(0.03, 0.04, 0.08, 0.55), Color.TRANSPARENT, 0, 14, 0))
	_shade.visible = false
	add_child(_shade)

## A lifted card keeps the strip below it, or it would drop and jump at the screen's edge.
func _has_point(at: Vector2) -> bool:
	return Rect2(Vector2.ZERO, SIZE).grow_side(SIDE_BOTTOM, 40.0 if lifted else 0.0).has_point(at)

func is_dim() -> bool:
	return _shade != null and _shade.visible
