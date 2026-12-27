## One playing card. Drawn at full size and scaled down while it sits in the hand.
class_name CardView
extends Control

const SIZE := Vector2(240, 344)
## The opening for the picture in the frame.
const WINDOW := Rect2(13, 13, 214, 154)
## Height of the pieces with their prices on a rite.
const PRICE_ROW := 36.0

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
		_glow()

var _back := Panel.new()     ## shadow, and light around a chosen card
var _face := Control.new()   ## everything that turns over
var _cover: TextureRect      ## its back, while it is face down
var _shade: Panel

func _init(card_id := "", card_faction := "", face_down := false) -> void:
	card = card_id
	faction = card_faction
	custom_minimum_size = SIZE
	size = SIZE
	pivot_offset = Vector2(SIZE.x / 2, SIZE.y)
	theme = Look.theme()
	_face.size = SIZE
	_face.pivot_offset = SIZE / 2
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_face)
	_back.size = SIZE
	_back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.add_child(_back)
	_glow()
	if not face_down:
		_fill_front()
	else:
		_cover = _sheet("back")

func frame_picture() -> String:
	return Dress.path(faction, "card")

func _dim() -> void:
	if _shade != null:
		_shade.visible = not playable and not lifted

func _glow() -> void:
	var accent := Dress.glow(faction)
	var s := Look.box(Color.TRANSPARENT, accent if chosen else Color.TRANSPARENT, 4 if chosen else 0, 10, 0)
	s.shadow_color = Color(accent, 0.65) if chosen else Color(0, 0, 0, 0.45)
	s.shadow_size = 20 if chosen else 9
	s.set_expand_margin_all(3.0 if chosen else -4.0)
	_back.add_theme_stylebox_override("panel", s)

func _sheet(part: String) -> TextureRect:
	var t := Look.picture(Dress.path(faction, part), 10)
	t.stretch_mode = TextureRect.STRETCH_SCALE
	t.size = SIZE
	_face.add_child(t)
	return t

func _veil(place: Rect2, dark: float, radius := 4) -> void:
	var p := Panel.new()
	p.position = place.position
	p.size = place.size
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_theme_stylebox_override("panel", Look.box(Color(Dress.fill(faction).darkened(0.35), dark), Color.TRANSPARENT, 0, radius, 0))
	_face.add_child(p)

func _fill_front() -> void:
	var d: Dictionary = GameData.cards[card]
	var tone: Color = Look.TYPE_COLOR[d.type]
	var window := Panel.new()
	window.position = WINDOW.position
	window.size = WINDOW.size
	window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	window.add_theme_stylebox_override("panel", Look.box(tone.darkened(0.60), tone.darkened(0.2), 0, 2, 0))
	_face.add_child(window)
	var shine := Look.picture("res://scr/ui/skin/normal/frame.png", 10)
	shine.texture = Dress.halo()
	shine.position = WINDOW.position + Vector2(10, -20)
	shine.size = Vector2(194, 194)
	shine.modulate = Color(tone, 0.55)
	window.clip_contents = true
	_face.add_child(shine)
	var art := Look.picture(Look.card_art(card, faction if faction != "" else GameData.FACTIONS[0]), 146)
	art.position = Vector2(46, 17)
	art.size = Vector2(148, 148)
	_face.add_child(art)
	_sheet("card")
	_veil(Rect2(15, 177, 210, 40), 0.45)
	_veil(Rect2(15, 222, 210, 107), 0.62)
	if d.type == "Transformation" and faction != "":
		var medal := Look.picture(HeroType.art(HeroType.of(faction, "Pawn", d.role)[0]), 50)
		medal.position = Vector2(172, 114)
		medal.size = Vector2(50, 50)
		_face.add_child(medal)
	var ribbon := Look.label(Look.TYPE_NAME[d.type].to_upper(), 14, tone.lightened(0.40))
	ribbon.position = Vector2(12, 174)
	ribbon.size = Vector2(216, 18)
	ribbon.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_face.add_child(ribbon)
	var title := Look.label(d.name, 22 if d.name.length() < 14 else 19, Look.IVORY, true)
	title.position = Vector2(8, 188)
	title.size = Vector2(224, 28)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_face.add_child(title)
	var words := GameData.card_text(card, faction)
	var rite: bool = d.type == "Transformation"
	var text := Look.paragraph(words, 20, Color("f0e9db"))
	if rite or words.length() > 92:
		text.add_theme_font_size_override("font_size", 16 if rite and words.length() > 88 else (17 if rite or words.length() > 105 else 18))
	text.position = Vector2(20, 222)
	text.size = Vector2(200, 107 - (PRICE_ROW if rite else 0.0))
	if rite:
		_face.add_child(_price_row())
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	text.add_theme_constant_override("line_spacing", 1 if words.length() <= 92 and not rite else -3)
	_face.add_child(text)
	var wide: float = {"Eldritch Pact": 78.0, "Dragon Soul": 78.0, "Aether-Mech": 74.0}.get(faction, 66.0)
	var gem := Look.picture(Dress.path(faction, "mana"), wide)
	gem.position = Vector2.ONE * (18.0 - wide / 2.0)
	gem.size = Vector2.ONE * wide
	_face.add_child(gem)
	var price := Look.label("2+" if d.type == "Transformation" else str(CardRules.cost(card)), 25 if d.type == "Transformation" else 30, Color.WHITE, true)
	price.set_anchors_preset(Control.PRESET_FULL_RECT)
	price.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	price.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	price.add_theme_color_override("font_outline_color", Color(0.03, 0.03, 0.06, 0.95))
	price.add_theme_constant_override("outline_size", 9)
	gem.add_child(price)
	_shade = Panel.new()
	_shade.size = SIZE
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shade.add_theme_stylebox_override("panel", Look.box(Color(0.03, 0.04, 0.08, 0.55), Color.TRANSPARENT, 0, 8, 0))
	_shade.visible = false
	_face.add_child(_shade)

## What a rite costs for each piece: name -> mana.
func prices() -> Dictionary:
	var out := {}
	for base in ["Pawn", "Knight", "Bishop", "Rook", "Queen", "King"]:
		var u := UnitState.new()
		u.base = base
		out[base] = CardRules.cost(card, u)
	return out

func _price_row() -> Control:
	var row := HBoxContainer.new()
	row.position = Vector2(17, 222 + 107 - PRICE_ROW)
	row.size = Vector2(206, PRICE_ROW)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 0)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var list := prices()
	for base in list:
		var pair := Control.new()
		pair.custom_minimum_size = Vector2(34, PRICE_ROW)
		pair.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var art := Look.picture("res://scr/ui/portraits/normal_%s.png" % base.to_lower(), 32)
		art.position = Vector2(-3, 1)
		art.size = Vector2(32, 32)
		pair.add_child(art)
		var n := Look.label(str(list[base]), 18, Look.IVORY, true)
		n.position = Vector2(19, 13)
		n.add_theme_color_override("font_outline_color", Color(0.03, 0.03, 0.06, 0.95))
		n.add_theme_constant_override("outline_size", 7)
		pair.add_child(n)
		row.add_child(pair)
	return row

## Comes face down and turns over.
func turn_over() -> void:
	if Session.instant:
		return
	_cover = _sheet("back")
	var t := create_tween().set_speed_scale(Session.speed)
	t.tween_interval(0.14)
	t.tween_property(_face, "scale:x", 0.0, 0.12).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_SINE)
	t.tween_callback(_cover.queue_free)
	t.tween_property(_face, "scale:x", 1.0, 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)

## A lifted card keeps the strip below it, or it would drop and jump at the screen's edge.
func _has_point(at: Vector2) -> bool:
	return Rect2(Vector2.ZERO, SIZE).grow_side(SIDE_BOTTOM, 40.0 if lifted else 0.0).has_point(at)

func is_dim() -> bool:
	return _shade != null and _shade.visible
