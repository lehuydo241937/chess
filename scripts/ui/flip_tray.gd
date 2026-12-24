## Four tiles that can be turned over. What is on their backs belongs together in twos, so
## four logos become two decks.
class_name FlipTray
extends Control

const TILE := 146.0
const GAP := 12.0
const WIDE := 4 * TILE + 3 * GAP
const PAIR := 2 * TILE + GAP
const HALF_TURN := 0.13
const LATER := 0.05  ## each tile starts this much after the one before it

var fronts: Array[Button] = []
var backs: Array[Button] = []
var turned := false
var _halves: Array[Control] = []  ## the backs while they are being turned, cut in two
var _tween: Tween

func _init() -> void:
	custom_minimum_size = Vector2(WIDE, TILE)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

## Lays out new tiles, on the side that is up.
func lay(front: Array[Button], back: Array[Button]) -> void:
	_stop()
	for b in fronts + backs:
		remove_child(b)
		b.queue_free()
	fronts = front
	backs = back
	for i in fronts.size():
		_put(fronts[i], i * (TILE + GAP), TILE)
	for i in backs.size():
		_put(backs[i], i * (PAIR + GAP), PAIR)
	_show_side()

func turn(over: bool) -> void:
	if over == turned:
		return
	turned = over
	_stop()
	if Session.instant or not is_inside_tree():
		_show_side()
		return
	Sound.play("card")
	for b in fronts:
		b.show()
	for b in backs:
		b.hide()
	for i in fronts.size():
		_halves.append(_half(i))
	_tween = create_tween().set_parallel()
	for i in fronts.size():
		var gone: Control = fronts[i] if over else _halves[i]
		var here: Control = _halves[i] if over else fronts[i]
		here.scale.x = 0.0
		var start := i * LATER
		_tween.tween_property(gone, "scale:x", 0.0, HALF_TURN).set_delay(start).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		_tween.tween_property(gone, "modulate", Color(0.45, 0.45, 0.5), HALF_TURN).set_delay(start)
		_tween.tween_property(here, "scale:x", 1.0, HALF_TURN * 1.4).set_delay(start + HALF_TURN).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tween.chain().tween_callback(func():
		_stop()
		_show_side())

func moving() -> bool:
	return _tween != null

func _put(b: Button, x: float, wide: float) -> void:
	b.position = Vector2(x, 0)
	b.custom_minimum_size = Vector2(wide, TILE)
	b.size = Vector2(wide, TILE)
	b.pivot_offset = b.size / 2
	add_child(b)

## The half of a deck that is on the back of one tile. It covers half of the gap as well.
func _half(i: int) -> Control:
	var right := i % 2 == 1
	var c := Control.new()
	c.clip_contents = true
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.position = Vector2(i * (TILE + GAP) - (GAP / 2 if right else 0.0), 0)
	c.size = Vector2(TILE + GAP / 2, TILE)
	c.pivot_offset = c.size / 2
	var b: Button = backs[i / 2].duplicate(0)
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.position = Vector2(-c.size.x if right else 0.0, 0)
	b.show()
	c.add_child(b)
	add_child(c)
	return c

func _stop() -> void:
	if _tween != null:
		_tween.kill()
		_tween = null
	for h in _halves:
		h.queue_free()
	_halves.clear()

func _show_side() -> void:
	for b in fronts:
		b.visible = not turned
		b.scale.x = 1.0
		b.modulate = Color.WHITE
	for b in backs:
		b.visible = turned
