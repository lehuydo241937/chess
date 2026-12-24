## Draws health bars, status marks and floating numbers over the 3D pieces.
class_name Overlay
extends Control

var world: MatchMonitor
var _floats: Array[Dictionary] = []

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _process(delta: float) -> void:
	for f in _floats:
		f.age += delta * Session.speed
	_floats = _floats.filter(func(f): return f.age < 1.1)
	queue_redraw()

func float_text(at: Vector3, text: String, color: Color, size := 34) -> void:
	if Session.instant:
		return
	var stack := 0
	for f in _floats:
		if f.at.distance_to(at) < 0.6 and f.age < 0.5:
			stack += 1
	_floats.append({"at": at, "text": text, "color": color, "size": size, "age": -0.07 * stack, "row": stack})

## Whether a piece gets its bar: not while it transforms, and not when it stands beside or
## behind the camera, where screen positions mean nothing.
func shows(p: ChessPiece) -> bool:
	var cam := world.camera.camera
	return p.visible and not p.posing and (cam.global_transform.affine_inverse() * p.head()).z < -1.0

func _draw() -> void:
	if world == null or world.camera == null:
		return
	var cam := world.camera.camera
	for p: ChessPiece in world.pieces.values():
		if shows(p):
			_draw_piece(p, cam.unproject_position(p.head()))
	var font := Look.title_font()
	for f in _floats:
		if f.age < 0.0 or cam.is_position_behind(f.at):
			continue
		var at := cam.unproject_position(f.at) + Vector2(0, -60.0 * ease(minf(f.age, 1.0), 0.4) - 30.0 * f.row)
		var fade := clampf((1.1 - f.age) * 2.5, 0, 1)
		var wide := font.get_string_size(f.text, HORIZONTAL_ALIGNMENT_LEFT, -1, f.size).x
		at.x -= wide / 2
		draw_string_outline(font, at, f.text, HORIZONTAL_ALIGNMENT_LEFT, -1, f.size, 10, Color(0.03, 0.04, 0.08, fade * 0.9))
		draw_string(font, at, f.text, HORIZONTAL_ALIGNMENT_LEFT, -1, f.size, Color(f.color, fade))

func _draw_piece(p: ChessPiece, at: Vector2) -> void:
	var u := p.info
	var pips: Array[Color] = []
	if u.form == "megamech":
		for part in u.parts:
			for i in int(part.max):
				pips.append(Color("ffd257") if i < part.hp else Color(0, 0, 0, 0.6))
	else:
		for i in u.armor:
			pips.append(Color("ffd257"))
		if u.max_hp > 1 or u.armor > 0:
			for i in u.max_hp:
				pips.append(Look.SIDE[u.side] if i < u.hp else Color(0, 0, 0, 0.6))
	for i in u.shield:
		pips.append(Color("d8f6ff"))
	var w := 11.0 if pips.size() < 9 else 7.0
	var full := pips.size() * (w + 2.0) + 2.0
	if not pips.is_empty():
		draw_rect(Rect2(at.x - full / 2 - 1, at.y - 7, full + 2, 14), Color(0.04, 0.05, 0.09, 0.85))
		for i in pips.size():
			draw_rect(Rect2(at.x - full / 2 + 2 + i * (w + 2.0), at.y - 4, w, 8), pips[i])
	var notes: Array = []
	if u.form == "egg":
		notes.append(["%d turn%s" % [u.timer, "" if u.timer == 1 else "s"], Look.GOLD])
	if u.infection > 0:
		notes.append(["%d/%d" % [u.infection, world.state.infection_limit(u)], Look.SPORE])
	if u.stunned > 0:
		notes.append(["zZ", Color("9fe8ff")])
	if u.next_bonus > 0:
		notes.append(["+%d" % u.next_bonus, Look.GOLD])
	var gear := u.items.size() + u.slots.filter(func(c): return GameData.cards[c].type == "Rune").size()
	for i in gear:
		notes.append(["", Look.TYPE_COLOR.Item])
	var secret := u.slots.filter(func(c): return GameData.cards[c].type == "Trap").size()
	if secret > 0 and u.side == world.viewer:
		for i in secret:
			notes.append(["", Look.TYPE_COLOR.Trap])
	if notes.is_empty():
		return
	var font := Look.theme().default_font
	var total := 0.0
	for n in notes:
		total += _note_width(font, n[0]) + 12
	var x := at.x - total / 2
	for n in notes:
		var wide := _note_width(font, n[0])
		if n[0] == "":
			# A small diamond: gold for gear, red for your own trap.
			var m := Vector2(x + 8, at.y - 20)
			draw_colored_polygon([m + Vector2(0, -10), m + Vector2(9, 0), m + Vector2(0, 10), m + Vector2(-9, 0)], Color(0.04, 0.05, 0.09, 0.9))
			draw_colored_polygon([m + Vector2(0, -7), m + Vector2(6, 0), m + Vector2(0, 7), m + Vector2(-6, 0)], n[1])
			x += wide + 12
			continue
		draw_rect(Rect2(x, at.y - 32, wide + 8, 21), Color(0.04, 0.05, 0.09, 0.85))
		draw_string(font, Vector2(x + 4, at.y - 15), n[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, n[1])
		x += wide + 12

func _note_width(font: Font, text: String) -> float:
	return font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x if text != "" else 6.0
