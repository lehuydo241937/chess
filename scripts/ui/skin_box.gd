## A frame made from a rendered picture. Its corners keep their size. Its sides are repeated an
## odd number of times, every second time as a mirror image, so they join without a seam.
class_name SkinBox
extends StyleBox

var texture: Texture2D
var corner := 128.0  ## size of a corner in the picture
var zoom := 0.36     ## how large a pixel of the picture is on screen
var tint := Color.WHITE
var whole := false   ## the middle belongs to the picture too
var _fill := StyleBoxFlat.new()
var _inset := 0.0    ## how far under the border the fill begins, in pixels of the picture

func _init(picture: Texture2D = null, corner_size := 128.0, size := 0.36, inside := Color.TRANSPARENT, inset := 0.0, pad := 16.0) -> void:
	texture = picture
	corner = corner_size
	zoom = size
	_inset = inset
	_fill.bg_color = inside
	_fill.shadow_color = Color(0, 0, 0, 0.40 if inside.a > 0.0 else 0.0)
	_fill.shadow_size = 14
	content_margin_left = pad
	content_margin_right = pad
	content_margin_top = pad
	content_margin_bottom = pad

func recolored(color: Color) -> SkinBox:
	var b: SkinBox = duplicate()
	b.texture = texture
	b.corner = corner
	b.zoom = zoom
	b.whole = whole
	b._inset = _inset
	b._fill = _fill
	b.tint = color
	return b

func _draw(item: RID, rect: Rect2) -> void:
	if texture == null:
		return
	var z := minf(zoom, minf(rect.size.x, rect.size.y) / (2.0 * corner))
	if _fill.bg_color.a > 0.0:
		_fill.draw(item, rect.grow(-_inset * z))
	var c := corner * z
	var full := texture.get_size()
	var mid := full - Vector2.ONE * 2.0 * corner
	var inner := rect.size - Vector2.ONE * 2.0 * c
	var nx := _times(inner.x, mid.x * z)
	var ny := _times(inner.y, mid.y * z)
	# Column and row strips: [place on screen, size, place in the picture, size, mirrored]
	var cols := [[rect.position.x, c, 0.0, corner, false]]
	for i in nx:
		cols.append([rect.position.x + c + inner.x * i / nx, inner.x / nx, corner, mid.x, i % 2 == 1])
	cols.append([rect.end.x - c, c, full.x - corner, corner, false])
	var rows := [[rect.position.y, c, 0.0, corner, false]]
	for i in ny:
		rows.append([rect.position.y + c + inner.y * i / ny, inner.y / ny, corner, mid.y, i % 2 == 1])
	rows.append([rect.end.y - c, c, full.y - corner, corner, false])
	for x in cols.size():
		for y in rows.size():
			var edge_x: bool = x == 0 or x == cols.size() - 1
			var edge_y: bool = y == 0 or y == rows.size() - 1
			if not whole and not edge_x and not edge_y:
				continue
			var a: Array = cols[x]
			var b: Array = rows[y]
			if a[1] <= 0.0 or b[1] <= 0.0:
				continue
			var from := Rect2(a[2], b[2], a[3], b[3])
			if a[4]:
				from = Rect2(from.position.x, from.position.y, -from.size.x, from.size.y)
			if b[4]:
				from = Rect2(from.position.x, from.position.y, from.size.x, -from.size.y)
			RenderingServer.canvas_item_add_texture_rect_region(item, Rect2(a[0], b[0], a[1], b[1]), texture.get_rid(), from, tint)

## Pieces along a side: an odd number, stretched as little as possible.
func _times(length: float, piece: float) -> int:
	if length <= 0.0 or piece <= 0.0:
		return 1
	return maxi(1, 2 * roundi((length / piece - 1.0) / 2.0) + 1)
