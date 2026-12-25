## The cards a side has not drawn yet, face down. A distant pile also shows the hand beside it.
## The near one can be clicked to see what is left in it.
class_name DeckPile
extends Control

signal pressed

const CARD := Vector2(112, 160.5)

var faction := ""
var count := 0
var hand := 0
var _pointed := false
var near := true:
	set(value):
		near = value
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if near else Control.CURSOR_ARROW
		_shape()

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mouse_entered.connect(_point.bind(true))
	mouse_exited.connect(_point.bind(false))
	_shape()

func _point(on: bool) -> void:
	_pointed = on
	if on and near:
		Sound.enter(self)
	queue_redraw()

func press() -> void:
	pressed.emit()

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		press()

## Darker while its owner waits.
func dim(on: bool) -> void:
	var c := SidePlate.WAITING if on else Color.WHITE
	modulate = Color(c.r, c.g, c.b, modulate.a)

func _card() -> Vector2:
	return CARD if near else CARD * 0.42

func _shape() -> void:
	custom_minimum_size = _card() + (Vector2(16, 18) if near else Vector2(128, 12))
	size = custom_minimum_size
	queue_redraw()

func show_deck(of: String, left: int, in_hand: int) -> void:
	if of != faction or left != count or in_hand != hand:
		faction = of
		count = left
		hand = in_hand
		tooltip_text = ("Cards left in your deck: %d. Click to see them.\nAn empty deck is filled again with your used cards." % left) if near else ("Cards in the deck: %d, in the hand: %d." % [left, in_hand])
		queue_redraw()

## How many cards the pile is drawn with.
func layers() -> int:
	return mini(6, ceili(count / 5.0))

## The middle of the top card, on screen. Drawn cards come from here.
func top_card() -> Vector2:
	return global_position + _corner(maxi(0, layers() - 1)) + _card() / 2.0

func _corner(layer: int) -> Vector2:
	var gap := 2.2 if near else 1.2
	return Vector2(2.0 + layer * gap * 0.6, custom_minimum_size.y - _card().y - 2.0 - layer * gap)

func _draw() -> void:
	if faction == "":
		return
	var back := Dress.picture(faction, "back")
	var card := _card()
	if layers() == 0:
		draw_rect(Rect2(_corner(0), card), Color(0, 0, 0, 0.35))
		draw_rect(Rect2(_corner(0), card), Color(Dress.accent(faction), 0.4), false, 2.0)
	else:
		draw_rect(Rect2(_corner(0) + Vector2(-3, 4), card), Color(0, 0, 0, 0.35))
	if near and _pointed:
		draw_texture_rect(Dress.halo(), Rect2(_corner(0) + card / 2.0 - card * 0.95, card * 1.9), false, Color(Dress.glow(faction), 0.55))
	for i in layers():
		draw_texture_rect(back, Rect2(_corner(i), card), false, (Color(1.15, 1.15, 1.15) if near and _pointed else Color.WHITE) if i == layers() - 1 else Color(0.55, 0.55, 0.6))
	if not near:
		var one := card * 0.86
		var step := minf(15.0, 62.0 / maxf(1.0, hand - 1.0))
		for i in hand:
			var off := i - (hand - 1) / 2.0
			draw_set_transform(Vector2(card.x + 18.0 + one.x / 2.0 + i * step, custom_minimum_size.y - 4.0 + absf(off) * 0.8), off * 0.05)
			draw_texture_rect(back, Rect2(Vector2(-one.x / 2.0, -one.y), one), false)
		draw_set_transform(Vector2.ZERO)
		return
	var font := Look.title_font()
	var text := str(count)
	var at := _corner(maxi(0, layers() - 1)) + Vector2(card.x / 2.0, card.y - 12.0)
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x
	draw_string_outline(font, at - Vector2(wide / 2.0, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 25, 8, Color(0.02, 0.02, 0.04, 0.95))
	draw_string(font, at - Vector2(wide / 2.0, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 25, Look.IVORY)

func picture() -> String:
	return Dress.path(faction, "back")
