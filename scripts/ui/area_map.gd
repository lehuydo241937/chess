## A little board that shows which squares around a piece something is about. See Reach for
## what is in a map. It is turned the way its reader sees the real board.
class_name AreaMap
extends Control

const COLORS := {"move": Color("58b4f5"), "both": Color("58b4f5"), "foe": Color("f0513f"), "aim": Color("ff9a2e"), "friend": Color("5fce74"),
	"new": Color("b77bff"), "scrap": Color("3fd8e6"), "king": Color("f0c35e"), "block": Color("8a90a6"), "also": Color("f0513f", 0.5)}
const WORDS := {"foe": "enemies", "aim": "target", "friend": "your pieces", "new": "free squares", "scrap": "Scrap", "king": "your King", "block": "in the way", "both": "moves or attacks", "move": "moves"}
## The same on the panel of an enemy piece, for whom "your" pieces are the enemies.
const FOE_WORDS := {"foe": "your pieces", "friend": "its own side", "king": "its King"}
const MOVE_WORDS := {"move": "moves", "both": "moves or attacks", "foe": "attacks"}

var _map := {}
var _body: Array = []
var _turned := false
var _art: Texture2D
var _color := Look.GOLD

func _init(map := {}, body: Array = [Vector2i.ZERO], seen_by := 0, art := "", wide := 116.0, color := Look.GOLD) -> void:
	_map = map
	_body = body
	_turned = seen_by == 1
	_art = load(art) if art != "" else null
	_color = color
	custom_minimum_size = Vector2(wide, wide)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

## [[colour, what it means], ...] for the kinds of squares on a map.
static func legend(map: Dictionary, moves := false, of_enemy := false) -> Array:
	var out: Array = []
	var words: Dictionary = MOVE_WORDS if moves else FOE_WORDS.merged(WORDS) if of_enemy else WORDS
	for kind in COLORS:
		if kind in map.get("cells", {}).values():
			out.append([COLORS[kind], words.get(kind, ""), kind])
	if not map.get("also", []).is_empty():
		out.append([COLORS.also, "hit as well", "also"])
	return out

func _draw() -> void:
	var cells: Dictionary = _map.get("cells", {})
	var also: Array = _map.get("also", [])
	var arrows: Array = _map.get("arrows", [])
	var all: Array = cells.keys() + also + _body
	for a in arrows:
		all += [a[0], a[1]]
	var low: Vector2i = all[0]
	var high: Vector2i = all[0]
	for c: Vector2i in all:
		low = low.min(c)
		high = high.max(c)
	var span := maxi(5, maxi(high.x - low.x, high.y - low.y) + 1)
	var px := size.x / span
	# The middle of what matters is the middle of the map, on whole squares.
	var first := low - Vector2i((span - (high.x - low.x + 1)) / 2, (span - (high.y - low.y + 1)) / 2)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.025, 0.045, 0.85))
	for x in span:
		for y in span:
			draw_rect(Rect2(x * px, y * px, px, px).grow(-0.5), Color(1, 1, 1, 0.22 if (x + y) % 2 else 0.12))
	var spot := func(c: Vector2i) -> Rect2:
		var g := c - first
		return Rect2((span - 1 - g.x if _turned else g.x) * px, (g.y if _turned else span - 1 - g.y) * px, px, px)
	for c in also:
		if not cells.has(c):
			_square(spot.call(c), "also", px)
	for c in cells:
		if not c in _body:
			_square(spot.call(c), cells[c], px)
	var body := Rect2(spot.call(_body[0]))
	for c in _body:
		var r: Rect2 = spot.call(c)
		draw_rect(r.grow(-0.5), Color(_color, 0.85))
		body = body.merge(r)
	if _art != null:
		var wide := maxf(minf(body.size.x, body.size.y), px) * 1.25
		draw_texture_rect(_art, Rect2(body.get_center() - Vector2.ONE * wide / 2.0, Vector2.ONE * wide), false)
	for a in arrows:
		_arrow(spot.call(a[0]).get_center(), spot.call(a[1]).get_center(), px)
	draw_rect(Rect2(Vector2.ZERO, size), Color(_color, 0.55), false, 1.0)

func _square(r: Rect2, kind: String, px: float) -> void:
	var color: Color = COLORS[kind]
	draw_rect(r.grow(-0.5), Color(color, color.a * 0.62))
	if px < 12.0:  # too small for a sign
		draw_rect(r.grow(-px * 0.24), COLORS.foe.lightened(0.15) if kind == "both" else Color(color.lightened(0.35), 0.9))
		return
	var m := r.get_center()
	var w := maxf(1.2, px * 0.09)
	var q := px * 0.24
	var ink := Color(1, 1, 1, 0.92)
	match kind:
		"foe", "aim":
			draw_line(m + Vector2(-q, -q), m + Vector2(q, q), ink, w, true)
			draw_line(m + Vector2(-q, q), m + Vector2(q, -q), ink, w, true)
			if kind == "aim":
				draw_arc(m, px * 0.40, 0, TAU, 24, ink, w * 0.8, true)
		"friend", "king":
			draw_line(m + Vector2(-q, 0), m + Vector2(q, 0), ink, w, true)
			draw_line(m + Vector2(0, -q), m + Vector2(0, q), ink, w, true)
		"both", "move":
			draw_circle(m, px * 0.17, ink, true, -1.0, true)
			if kind == "both":
				draw_arc(m, px * 0.34, 0, TAU, 24, COLORS.foe.lightened(0.15), w, true)
		"new", "scrap":
			draw_arc(m, px * 0.24, 0, TAU, 20, ink, w, true)

func _arrow(from: Vector2, to: Vector2, px: float) -> void:
	var way := (to - from).normalized()
	var tip := to + way * px * 0.18
	var side := way.orthogonal() * px * 0.20
	for ink in [[Color(0, 0, 0, 0.75), 4.0], [Color(1, 0.96, 0.85), 1.8]]:
		draw_line(from, tip, ink[0], ink[1], true)
		draw_line(tip, tip - way * px * 0.30 + side, ink[0], ink[1], true)
		draw_line(tip, tip - way * px * 0.30 - side, ink[0], ink[1], true)
