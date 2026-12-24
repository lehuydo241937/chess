## Draws a Standing: signs in their colours when they are reached and dark before, joined by
## pips. Whatever lights up jumps for a moment.
class_name StandingView
extends Control

var items: Array = []
var accent := Look.GOLD
var glow := Look.GOLD
var _level: Array[float] = []
var _ends: Array[float] = []  ## where each item ends, from the left

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func show_standing(d: Dictionary, faction: String) -> void:
	accent = Dress.accent(faction)
	glow = Dress.glow(faction)
	if d.items.size() != items.size():
		_level.clear()
		for i in d.items:
			_level.append(1.0 if i.lit else 0.0)
	items = d.items
	queue_redraw()

## The words of the item at this point, "" beside all of them.
func tip_at(at: Vector2) -> String:
	if at.y < 0.0 or at.y > size.y or at.x < 0.0:
		return ""
	for i in _ends.size():
		if at.x < _ends[i] and i < items.size():
			return items[i].get("tip", "")
	return ""

func _process(delta: float) -> void:
	for i in items.size():
		var goal := 1.0 if items[i].lit else 0.0
		if _level[i] != goal:
			_level[i] = goal if Session.instant else move_toward(_level[i], goal, delta * 2.2)
			queue_redraw()

func _draw() -> void:
	if items.is_empty():
		return
	var signs := items.filter(func(i): return i.kind == "sign").size()
	var pips := items.size() - signs
	var big := minf(size.y, size.x / (signs + pips * 0.24))
	# Without pips the signs share the room; with pips these fill what is left.
	var pip := (size.x - signs * big) / pips if pips > 0 else 0.0
	pip = minf(pip, big * 0.46)
	var gap := minf(big * 0.12, (size.x - signs * big) / maxf(1.0, signs - 1)) if pips == 0 else 0.0
	var y := size.y / 2.0
	var x := 0.0
	var ends := signs * big + pips * pip
	if pips > 0:
		draw_line(Vector2(big * 0.3, y), Vector2(ends - big * 0.3, y), Color(0, 0, 0, 0.55), 5.0)
		draw_line(Vector2(big * 0.3, y), Vector2(ends - big * 0.3, y), Color(accent, 0.30), 2.0)
	_ends.clear()
	for i in items.size():
		var d: Dictionary = items[i]
		_ends.append(x + (pip if d.kind == "pip" else big + gap))
		var p := _level[i]
		var jump := 1.0 + 1.6 * (p - p * p)
		if d.kind == "pip":
			var at := Vector2(x + pip / 2.0, y)
			var r := clampf(pip * 0.36, 2.6, 6.5) * jump
			draw_circle(at, r + 1.6, Color(0.02, 0.02, 0.04, 0.95), true, -1.0, true)
			draw_circle(at, r, Color(0.20, 0.20, 0.25).lerp(glow.lerp(Color.WHITE, 0.25), p), true, -1.0, true)
			x += pip
			continue
		var mid := Vector2(x + big / 2.0, y)
		if p > 0.0:
			var r := big * (0.75 + 0.5 * (jump - 1.0))
			draw_texture_rect(Dress.halo(), Rect2(mid - Vector2.ONE * r, Vector2.ONE * r * 2.0), false, Color(glow, 0.34 * p))
		# Portraits stand freely, the sculpted signs fill their picture.
		var wide := big * (1.22 if d.art.contains("portraits") else 1.04) * jump
		draw_texture_rect(Dress.keep(d.art), Rect2(mid - Vector2.ONE * wide / 2.0, Vector2.ONE * wide), false, Color(0.42, 0.42, 0.50, 0.95).lerp(Color.WHITE, p))
		if d.get("count", 0) > 0:
			var font := Look.title_font()
			var tall := int(big * 0.52)
			var text := str(int(d.count))
			var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x
			var at := mid + Vector2(big * 0.52 - w, big * 0.50)
			draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, 8, Color(0.02, 0.02, 0.04, 0.95))
			draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, Look.IVORY)
		x += big + gap
