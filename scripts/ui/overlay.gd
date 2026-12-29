class_name Overlay
extends Control

const AIM := 40.0
const SIGN := 24.0
const LETTERS := 20

var world: MatchMonitor
var _floats: Array[Dictionary] = []
var _time := 0.0

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _process(delta: float) -> void:
	_time += delta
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

func shows(p: ChessPiece) -> bool:
	var cam := world.camera.camera
	return p.visible and not p.posing and (cam.global_transform.affine_inverse() * p.head()).z < -1.0

func _draw() -> void:
	if world == null or world.camera == null:
		return
	var cam := world.camera.camera
	var aims := world.aims()
	for p: ChessPiece in world.pieces.values():
		if shows(p):
			var at := cam.unproject_position(p.head())
			var top := _draw_piece(p, at)
			if aims.has(p.info.id):
				var side := AIM * (1.0 + 0.07 * sin(_time * 4.0))
				var middle := Vector2(at.x, top - AIM * 0.62)
				draw_texture_rect(Dress.halo(), Rect2(middle - Vector2.ONE * side * 0.9, Vector2.ONE * side * 1.8), false, Color(Keywords.find(aims[p.info.id]).color, 0.75))
				draw_texture_rect(Dress.keep(Keywords.sign_of(aims[p.info.id])), Rect2(middle - Vector2.ONE * side / 2.0, Vector2.ONE * side), false)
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

func _draw_piece(p: ChessPiece, at: Vector2) -> float:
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
		pips.append(Color("d5dae3"))
	var w := 11.0 if pips.size() < 9 else 7.0
	var full := pips.size() * (w + 2.0) + 2.0
	if not pips.is_empty():
		draw_rect(Rect2(at.x - full / 2 - 1, at.y - 7, full + 2, 14), Color(0.04, 0.05, 0.09, 0.85))
		for i in pips.size():
			draw_rect(Rect2(at.x - full / 2 + 2 + i * (w + 2.0), at.y - 4, w, 8), pips[i])
	var notes := notes_of(u)
	if notes.is_empty():
		return at.y - 10.0
	var font := Look.theme().default_font
	var total := 0.0
	for n in notes:
		total += _width_of(n) + 4.0
	var x := at.x - total / 2.0
	for n in notes:
		var wide := _width_of(n)
		draw_rect(Rect2(x, at.y - 36.0, wide, SIGN + 2.0), Color(0.04, 0.05, 0.09, 0.85))
		draw_string(font, Vector2(x + 4.0, at.y - 17.0), n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, LETTERS, n.color)
		if n.sign != "":
			draw_texture_rect(Dress.keep(Keywords.sign_of(n.sign)), Rect2(x + wide - SIGN - 1.0, at.y - 35.0, SIGN, SIGN), false)
		x += wide + 4.0
	return at.y - 38.0

func notes_of(u: UnitState) -> Array:
	var out: Array = []
	if u.form == "egg":
		out.append(_note("%d turn%s" % [u.timer, "" if u.timer == 1 else "s"], "", Look.GOLD))
	if u.infection > 0:
		out.append(_note("%d/%d" % [u.infection, world.state.infection_limit(u)], "Infection"))
	if u.stunned > 0:
		out.append(_note("zZ", "", Color("9fe8ff")))
	if u.next_bonus > 0:
		out.append(_note("+%d" % u.next_bonus, "Attack"))
	for i in u.items.size():
		out.append(_note("", "Item"))
	for kind in ["Rune", "Trap"]:
		for card in u.slots:
			if GameData.cards[card].type == kind and (kind == "Rune" or u.side == world.viewer):
				out.append(_note("", kind))
	return out

func _note(text: String, sign_name: String, color := Look.IVORY) -> Dictionary:
	return {"text": text, "sign": sign_name, "color": color if sign_name == "" else Keywords.find(sign_name).color}

func _width_of(n: Dictionary) -> float:
	var wide := Look.theme().default_font.get_string_size(n.text, HORIZONTAL_ALIGNMENT_LEFT, -1, LETTERS).x + 8.0 if n.text != "" else 2.0
	return wide + (SIGN if n.sign != "" else 0.0)
