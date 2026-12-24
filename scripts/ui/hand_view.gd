## The fan of cards at the bottom. Click a card to pick it, or drag it onto the board.
class_name HandView
extends Control

signal picked(card: String)
signal dropped(at: Vector2)

const SMALL := 0.70
const HIDDEN := 74.0  ## how much of a resting card is below the edge of the screen

## The middle of the deck on screen: new cards come from there.
var deck_at := Vector2.INF

var _views: Array[CardView] = []
var _hover: CardView
var _pressed_at := Vector2.ZERO

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func shown() -> Array:
	return _views.map(func(v): return v.card)

## Rebuilds only what changed, so cards slide instead of blinking.
func set_cards(cards: Array, faction: String) -> void:
	var old := _views.duplicate()
	var fresh: Array[CardView] = []
	_views.clear()
	for card in cards:
		var view: CardView = null
		for v in old:
			if v.card == card and v.faction == faction:
				view = v
				break
		if view != null:
			old.erase(view)
		else:
			view = CardView.new(card, faction)
			view.scale = Vector2.ONE * SMALL
			view.position = Vector2(size.x + 200, 60)
			if deck_at != Vector2.INF:
				view.position = deck_at - global_position - Vector2(CardView.SIZE.x / 2, CardView.SIZE.y * (1.0 - SMALL / 2.0))
				fresh.append(view)
			view.mouse_entered.connect(_on_hover.bind(view))
			view.mouse_exited.connect(_on_leave.bind(view))
			view.gui_input.connect(_on_input.bind(view))
			add_child(view)
			if not fresh.is_empty() and fresh[-1] == view:
				view.turn_over()
		_views.append(view)
	for v in old:
		if v == _hover:
			_hover = null
		v.queue_free()
	arrange()

func set_state(can_play: Callable, chosen: String) -> void:
	var done := false
	for v in _views:
		v.playable = can_play.call(v.card)
		v.chosen = v.card == chosen and not done
		done = done or v.chosen
	arrange()

func arrange() -> void:
	var n := _views.size()
	if n == 0:
		return
	var wide := CardView.SIZE.x * SMALL
	# While a target is being chosen the cards stay low, so they never cover the pieces.
	var choosing := _views.any(func(v): return v.chosen)
	var step := minf(wide + 10, (size.x - wide) / maxf(1, n - 1))
	for i in n:
		var v := _views[i]
		var off := i - (n - 1) / 2.0
		var up := v == _hover and not choosing
		v.lifted = up
		var to := Vector2(size.x / 2 + off * step - CardView.SIZE.x / 2, size.y - CardView.SIZE.y + HIDDEN + absf(off) * absf(off) * 1.6)
		if up:
			to.y = size.y - CardView.SIZE.y - 14
		elif v.chosen:
			to.y -= 22
		v.z_index = 20 if up else (15 if v.chosen else i)
		var grow := 1.0 if up else SMALL
		var tilt := 0.0 if up else off * 0.022
		if Session.instant or not is_inside_tree():
			v.position = to
			v.scale = Vector2.ONE * grow
			v.rotation = tilt
			continue
		var t := v.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		t.tween_property(v, "position", to, 0.18)
		t.tween_property(v, "scale", Vector2.ONE * grow, 0.14)
		t.tween_property(v, "rotation", tilt, 0.14)

func _on_hover(v: CardView) -> void:
	_hover = v
	arrange()

func _on_leave(v: CardView) -> void:
	if _hover == v:
		_hover = null
		arrange()

func _on_input(event: InputEvent, v: CardView) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		var at: Vector2 = v.get_global_transform() * event.position
		if event.pressed:
			_pressed_at = at
			picked.emit(v.card)
		elif at.distance_to(_pressed_at) > 60 and at.y < get_global_rect().end.y - 175:
			dropped.emit(at)

## Darker while the player waits.
func dim(on: bool) -> void:
	var c := SidePlate.WAITING if on else Color.WHITE
	modulate = Color(c.r, c.g, c.b, modulate.a)

## Where resting cards begin, on screen.
func resting_top() -> float:
	return get_global_rect().end.y - CardView.SIZE.y * SMALL + HIDDEN - 10.0

func point_at(i: int) -> void:
	_on_hover(_views[i])

## Upper edge of a card as it appears, in this control's coordinates.
func top_of(i: int) -> float:
	var v := _views[i]
	return v.position.y + CardView.SIZE.y * (1.0 - v.scale.y)

func is_dim(i: int) -> bool:
	return _views[i].is_dim()

func pointed_at() -> int:
	return _views.find(_hover)

func spot_of(i: int) -> Vector2:
	return _views[i].get_global_transform() * (CardView.SIZE / 2)
