## The line at the top of the screen. Its ten points are the last ten moves of both players,
## larger the newer they are; the big one on the right is the turn that is being played.
## Below them runs what is left of the player's time, told in the way of the faction:
##   Iron Sovereignty  a fuse burns towards a bomb
##   Eldritch Pact     a tentacle creeps closer and an eye opens
##   Dragon Soul       a dragon chases the flaming pearl
##   Aether-Mech       a string of bulbs goes dark while a wheel ticks
class_name Timeline
extends Control

## The mouse is on a move that touched these squares, or on none.
signal pointed(cells: Array)

const COUNT := 10
const SIZE := Vector2(740, 150)
const MID := 62.0      ## height of the middle of all points
const BIG := 46.0      ## radius of the current turn
const HURRY := 10.0    ## seconds from which on everything gets nervous
const FAR_OFF := Vector2(-99, -99)
const KIND_COLOR := {"move": Color("26324c"), "attack": Color("5e1f1d"), "skill": Color("41265f"), "card": Color("5a4418")}

var faction: String = GameData.FACTIONS[0]
var side := 0
var turn := 1
var entries: Array = []
var time := -1.0       ## share of the time that is left; negative without a clock
var seconds := 0.0
var thinking := false  ## the computer is at work
var finished := false

var _light := Control.new()  ## everything that shines
var _top := Control.new()
var _note_box := PanelContainer.new()
var _note := Look.label("", 19, Look.IVORY)
var _under := -1       ## index of the point under the mouse
var _slide := 0.0      ## 1 when a new point has just appeared, then 0
var _path := PackedVector2Array()
var _way: Array[float] = []  ## length of the path up to each of its points
var _sparks: Array = []
var _clock := 0.0      ## for everything that moves
var _blink := 3.0
var _turned := 0.0     ## angle of the wheel

func _init() -> void:
	custom_minimum_size = SIZE
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_STOP
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var shine := CanvasItemMaterial.new()
	shine.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_light.material = shine
	for layer: Control in [_light, _top]:
		layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
		layer.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(layer)
	_light.draw.connect(_draw_light)
	_top.draw.connect(_draw_top)
	_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_note_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_note_box.add_child(_note)
	_note_box.visible = false
	_note_box.z_index = 5
	add_child(_note_box)
	mouse_exited.connect(point_at.bind(FAR_OFF))
	_lay_path()

# --- Where things are ----------------------------------------------------

## Points are counted from the oldest, 0, to the current turn, 10. Values between are used
## while they move up.
func radius_of(i: float) -> float:
	return 13.0 + 2.0 * i if i <= 9.0 else lerpf(31.0, BIG, i - 9.0)

func place_of(i: float) -> Vector2:
	var low := floori(clampf(i, 0.0, 10.0))
	var x := _x_of(low)
	if i > low:
		x = lerpf(x, _x_of(low + 1), i - low)
	return Vector2(x, MID)

func _x_of(i: int) -> float:
	if i >= COUNT:
		return SIZE.x - 66.0
	var x := 34.0
	for k in i:
		x += radius_of(k) + radius_of(k + 1) + 9.0
	return x

## The line under the points: it hangs below them and climbs into the last one.
func _lay_path() -> void:
	var c := Curve2D.new()
	var before := Vector2(-6, MID + 22)
	for i in COUNT:
		var p := Vector2(_x_of(i), MID + radius_of(i) + 13.0)
		if i == 0:
			c.add_point(before, Vector2.ZERO, Vector2(12, 0))
		var pull := Vector2(maxf(8.0, (p.x - before.x) / 3.0), 0.6)
		c.add_point(p, -pull, pull if i < COUNT - 1 else Vector2(34, 2))
		before = p
	c.add_point(Vector2(_x_of(COUNT) - BIG * 1.12, MID), Vector2(-26, 14), Vector2.ZERO)
	c.bake_interval = 5.0
	_path = c.get_baked_points()
	_way = [0.0]
	for i in range(1, _path.size()):
		_way.append(_way[-1] + _path[i].distance_to(_path[i - 1]))

## A place on the line, `far` pixels from its start. It goes on straight beyond its ends.
func _along(far: float) -> Vector2:
	if far <= 0.0:
		return _path[0] + Vector2(far, 0)
	if far >= _way[-1]:
		return _path[-1] + (_path[-1] - _path[-2]).normalized() * (far - _way[-1])
	var i := _way.bsearch(far)
	return _path[i - 1].lerp(_path[i], (far - _way[i - 1]) / maxf(0.001, _way[i] - _way[i - 1]))

func _index_at(at: Vector2) -> int:
	for i in range(COUNT, -1, -1):
		if at.distance_to(place_of(i)) <= radius_of(i) + 3.0:
			return i
	return -1

func _entry(i: int) -> Dictionary:
	var k := entries.size() - COUNT + i
	return entries[k] if i < COUNT and k >= 0 else {}

func _has_point(at: Vector2) -> bool:
	return _index_at(at) != -1

# --- What it shows -------------------------------------------------------

## `moves` as the player on screen may read them.
func show_moves(moves: Array, animated: bool) -> void:
	if animated and moves.size() > 0 and (entries.is_empty() or moves[-1] != entries[-1]):
		_slide = 1.0
	entries = moves
	_tell()

func show_turn(number_of_turn: int, playing: int, of: String, at_work: bool, over: bool) -> void:
	turn = number_of_turn
	side = playing
	faction = of
	thinking = at_work
	finished = over
	_note_box.add_theme_stylebox_override("panel", Look.box(Color(Dress.fill(of), 0.94), Dress.accent(of), 1, 8, 9))
	queue_redraw()

func show_time(share: float, left: float) -> void:
	if ceili(left) != ceili(seconds):
		var t := create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT) if is_inside_tree() and not Session.instant else null
		if t != null:
			t.tween_property(self, "_turned", ceilf(left) * -TAU / 20.0, 0.25)
	time = share
	seconds = left

func number() -> String:
	return str(turn)

## The text at the mouse, empty if it points at nothing.
func note() -> String:
	return _note.text if _note_box.visible else ""

func point_at(at: Vector2) -> void:
	var i := _index_at(at)
	if i == _under:
		return
	_under = i
	_tell()
	pointed.emit(_entry(i).get("cells", []) if i != -1 else [])

func _tell() -> void:
	var e := _entry(_under) if _under != -1 else {}
	var text := ""
	if _under == COUNT:
		text = "Turn %d, %s" % [turn, Look.SIDE_NAME[side]]
		if time >= 0.0 and not thinking:
			text += "\n%s left" % _minutes()
	elif not e.is_empty():
		text = "%s\nTurn %d, %s" % [e.text, e.get("turn", turn), Look.SIDE_NAME[e.side]]
	_note_box.visible = text != ""
	_note.text = text
	if text != "":
		_note_box.reset_size()
		var p := place_of(_under)
		_note_box.position = Vector2(p.x - _note_box.size.x / 2.0, p.y + radius_of(_under) + 30.0)

func _minutes() -> String:
	var s := maxi(0, ceili(seconds))
	return "%d:%02d" % [s / 60, s % 60]

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		point_at(event.position)

# --- Moving --------------------------------------------------------------

func _hurried() -> bool:
	return time >= 0.0 and seconds <= HURRY and not finished and not thinking

## How much of the line has been used up, 0 to 1.
func _spent() -> float:
	return 0.0 if time < 0.0 or thinking else 1.0 - time

func _process(delta: float) -> void:
	if not is_visible_in_tree() or DisplayServer.get_name() == "headless":
		return
	_clock += delta
	_slide = move_toward(_slide, 0.0, delta * 3.5)
	_blink -= delta
	if _blink < -0.16:
		_blink = randf_range(2.0, 6.0)
	for p in _sparks:
		p.life -= delta
		p.at += p.go * delta
		p.go += Vector2(0, 130) * delta
	_sparks = _sparks.filter(func(p): return p.life > 0.0)
	if faction == "Iron Sovereignty" and time >= 0.0 and not finished and not thinking and randf() < delta * (110.0 if _hurried() else 55.0):
		var life := randf_range(0.2, 0.55)
		_sparks.append({"at": _along(_spent() * _way[-1]), "go": Vector2.from_angle(randf_range(-PI, 0.3)) * randf_range(25, 120), "life": life, "full": life})
	for layer: Control in [self, _light, _top]:
		layer.queue_redraw()

# --- Drawing -------------------------------------------------------------

func _stamp(on: CanvasItem, picture: Texture2D, at: Vector2, wide: float, tint := Color.WHITE, angle := 0.0) -> void:
	on.draw_set_transform(at, angle)
	on.draw_texture_rect(picture, Rect2(-wide / 2, -wide / 2, wide, wide), false, tint)
	on.draw_set_transform(Vector2.ZERO)

## Bends a picture along the line, from one distance to another.
func _ribbon(on: CanvasItem, picture: Texture2D, from: float, to: float, wide: float, tint: Color, wave := 0.0, u0 := 0.0, u1 := 1.0) -> void:
	var n := clampi(ceili(absf(to - from) / 7.0), 2, 130)
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var colors := PackedColorArray()
	var index := PackedInt32Array()
	for i in n + 1:
		var t := float(i) / n
		var far := lerpf(from, to, t)
		var here := _along(far)
		var across := (_along(far + 3.0) - _along(far - 3.0)).normalized().orthogonal() * -1.0
		if wave > 0.0:  # the head stays steady, the tail swings
			here += across * sin(_clock * 5.0 - t * 9.0) * wave * (1.0 - t * 0.75)
		pts.append(here - across * wide / 2.0)
		pts.append(here + across * wide / 2.0)
		uvs.append(Vector2(lerpf(u0, u1, t), 0))
		uvs.append(Vector2(lerpf(u0, u1, t), 1))
		colors.append(tint)
		colors.append(tint)
		if i < n:
			index.append_array([i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2])
	RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), index, pts, colors, uvs, PackedInt32Array(), PackedFloat32Array(), picture.get_rid())

## The line itself: `tint` for what is left, `gone` for what is used up.
func _draw_track(gone: Color) -> void:
	var picture := Dress.picture(faction, "track")
	var all := _way[-1]
	var cut := _spent()
	if cut > 0.0 and faction != "Eldritch Pact":
		_ribbon(self, picture, 0.0, all * cut, 34.0, gone, 0.0, 0.0, cut)
	if cut < 1.0:
		_ribbon(self, picture, all * cut, all, 34.0, Color.WHITE if faction != "Eldritch Pact" else Color(0.42, 0.34, 0.50), 0.0, cut, 1.0)

func _draw() -> void:
	_draw_track({"Iron Sovereignty": Color(0.16, 0.14, 0.15), "Eldritch Pact": Color(0.55, 0.45, 0.6), "Dragon Soul": Color(0.55, 0.32, 0.25), "Aether-Mech": Color(0.38, 0.42, 0.46)}[faction])
	for i in COUNT:
		_draw_point(i)
	_draw_now()

func _draw_point(i: int) -> void:
	var e := _entry(i)
	var spot := minf(10.0, i + _slide)
	var at := place_of(spot)
	var r := radius_of(minf(spot, 9.0))
	var fade := 0.42 + 0.58 * i / 9.0
	if e.is_empty():
		draw_circle(place_of(i), radius_of(i) * 0.42, Color(0, 0, 0, 0.30), true, -1.0, true)
		draw_arc(place_of(i), radius_of(i) * 0.42, 0, TAU, 32, Color(Dress.accent(faction), 0.35), 1.5, true)
		return
	if i == _under:
		r += 3.0
		fade = 1.0
	var hole := r * 0.74
	draw_circle(at, hole, Color(KIND_COLOR[e.kind], fade), true, -1.0, true)
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for k in 32:
		var way := Vector2.from_angle(TAU * k / 32.0)
		pts.append(at + way * hole)
		uvs.append(Vector2(0.5, 0.5) + way * 0.5)
	draw_colored_polygon(pts, Color(1, 1, 1, fade), uvs, Dress.keep(e.art))
	draw_arc(at, hole - 1.0, 0, TAU, 40, Color(Look.SIDE[e.side], fade), 3.0, true)
	_stamp(self, Dress.picture(e.faction, "point"), at, r * 2.4, Color(1, 1, 1, fade))

func _draw_now() -> void:
	var at := place_of(COUNT)
	var wide := BIG * 2.6
	var hot := _spent()
	var beat := 0.5 + 0.5 * sin(_clock * (14.0 if _hurried() else 3.0))
	match faction:
		"Iron Sovereignty":
			if _hurried():
				at += Vector2(randf_range(-1, 1), randf_range(-1, 1)) * 1.6
			_stamp(self, Dress.picture(faction, "now"), at, wide, Color.WHITE.lerp(Color(2.4, 0.8, 0.55), hot * hot * (0.75 + 0.25 * beat)))
		"Eldritch Pact":
			_draw_eye(at, wide, hot)
		"Aether-Mech":
			_stamp(self, Dress.picture(faction, "gear"), at, wide * 1.02, Color(0.9, 0.9, 0.9), _turned)
			_stamp(self, Dress.picture(faction, "now"), at, wide * 0.94)
		_:
			_stamp(self, Dress.picture(faction, "now"), at, wide, Color.WHITE.lerp(Color(1.25, 0.85, 0.6), hot))

## It is half asleep when the turn begins and stares when the time is up.
func _draw_eye(at: Vector2, wide: float, hot: float) -> void:
	_stamp(self, Dress.picture(faction, "ball"), at, wide * 1.04, Color.WHITE.lerp(Color(1.3, 0.62, 0.55), hot * hot))
	var look := (get_local_mouse_position() - at) / 26.0
	_stamp(self, Dress.picture(faction, "iris"), at + look.limit_length(9.0), wide * lerpf(1.06, 0.92, hot))
	var open := lerpf(0.50, 1.0, hot) if _blink > 0.0 and not thinking else 0.12
	_draw_lid(at, wide, 1.0, open)
	_draw_lid(at, wide, -1.0, 1.0 - (1.0 - open) * 0.75)
	_stamp(self, Dress.picture(faction, "now"), at, wide)

## A lid from the rim of the eye to a curve that opens like a mouth. `up` is -1 for the lower one.
func _draw_lid(at: Vector2, wide: float, up: float, open: float) -> void:
	const N := 18
	var r := wide * 0.352
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var colors := PackedColorArray()
	var index := PackedInt32Array()
	var edge := PackedVector2Array()
	for i in N + 1:
		var a := PI * i / N
		var rim := Vector2(cos(a), -sin(a) * up)
		var hem := Vector2(cos(a), -sin(a) * up * open)
		pts.append(at + rim * r)
		pts.append(at + hem * r)
		edge.append(at + hem * r)
		uvs.append(Vector2(0.5 + cos(a) * 0.325, 0.5 - sin(a) * 0.325))
		uvs.append(Vector2(0.5 + cos(a) * 0.325, 0.5 - 0.02))
		colors.append(Color(1, 1, 1))
		colors.append(Color(1.25, 1.2, 1.25))
		if i < N:
			index.append_array([i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), index, pts, colors, uvs, PackedInt32Array(), PackedFloat32Array(), Dress.picture(faction, "lid").get_rid())
	draw_polyline(edge, Color(0.10, 0.03, 0.10, 0.7), 6.0, true)
	draw_polyline(edge, Color("a8506a"), 3.0, true)

func _glow(at: Vector2, wide: float, color: Color) -> void:
	_stamp(_light, Dress.halo(), at, wide, color)

func _draw_light() -> void:
	var at := place_of(COUNT)
	var all := _way[-1]
	var front := _along(all * _spent())
	var hot := _spent()
	var beat := 0.5 + 0.5 * sin(_clock * (14.0 if _hurried() else 3.0))
	var glow := Dress.glow(faction)
	var runs := time >= 0.0 and not thinking and not finished
	match faction:
		"Iron Sovereignty":
			_glow(at, 150.0, Color(glow, 0.10 + 0.55 * hot * hot * (0.6 + 0.4 * beat)))
			if runs:
				var flick := randf_range(0.8, 1.15)
				_glow(front, 66.0 * flick, Color(1.0, 0.45, 0.12, 0.9))
				_glow(front, 24.0 * flick, Color(1.0, 0.95, 0.75, 1.0))
			for p in _sparks:
				_glow(p.at, 9.0, Color(1.0, 0.65, 0.25, p.life / p.full))
		"Eldritch Pact":
			_glow(at, 150.0, Color(glow, 0.12 + 0.25 * hot * beat))
			for i in 9:
				var far := fposmod(_clock * 16.0 + i * all / 9.0, all)
				_glow(_along(far), 16.0, Color(glow, 0.35 * sin(PI * far / all)))
			if runs:
				_glow(front, 44.0 + 8.0 * beat, Color(glow, 0.55))
		"Dragon Soul":
			for i in 8:  # flames licking around the pearl
				var a := TAU * i / 8.0 + _clock * 0.7
				var lick := 0.5 + 0.5 * sin(_clock * 6.0 + i * 2.3)
				_glow(at + Vector2(cos(a), sin(a)) * 40.0 + Vector2(0, -8.0 * lick), 36.0 + 20.0 * lick, Color(1.0, 0.42, 0.10, 0.22 + 0.55 * hot))
			_glow(at, 90.0, Color(1.0, 0.85, 0.55, 0.12 + 0.2 * beat))
			if runs:
				for i in 7:  # embers where it has passed
					var far := all * hot - 60.0 - i * 26.0
					if far > 0.0:
						_glow(_along(far) + Vector2(0, sin(_clock * 4.0 + i) * 3.0), 20.0, Color(1.0, 0.45, 0.12, 0.55 * (1.0 - i / 7.0)))
				if _hurried():
					for i in 6:
						_glow(front.lerp(at, (i + randf()) / 6.0), 34.0, Color(1.0, 0.5, 0.12, 0.7))
		"Aether-Mech":
			for i in 11:
				var share := (i + 0.5) / 11.0
				var on := 1.0 if share > hot + 0.045 else (randf_range(0.0, 1.0) if share > hot else 0.0)
				_glow(_bulb(share), 40.0, Color(glow, 0.50 * on))
			for i in 5:
				var far := fposmod(_clock * 120.0 + i * all / 5.0, all)
				if far > all * hot:
					_glow(_along(far), 18.0, Color(glow, 0.7))
			if runs and randf() < 0.75:
				_bolt(front, _along(all * hot + randf_range(22, 52)), glow)
			_glow(at, 120.0, Color(glow, (0.28 + 0.10 * beat) * (randf_range(0.4, 1.0) if _hurried() else 1.0)))

## Its tip keeps its shape; the arm behind it is as long as it has to be.
func _draw_tentacle(tip: float) -> void:
	const TIP := 150.0
	const PART := 48.0
	var picture := Dress.picture(faction, "rider")
	var tint := Color(1.35, 1.25, 1.35)
	var flip := true
	# Close to its egg only the front of it is out.
	var back := maxf(0.0, tip - TIP)
	_ribbon(_top, picture, back, tip, 40.0, tint, 0.0, 0.06 if tip > TIP else 1.0 - 0.94 * tip / TIP, 1.0)
	while back > 0.0:
		var from := maxf(0.0, back - PART)
		var share := (back - from) / PART
		var near := 0.06 if flip else 0.34
		_ribbon(_top, picture, from, back, 40.0, tint, 0.0, lerpf(near, 0.34 if flip else 0.06, share), near)
		back = from
		flip = not flip
	_stamp(_top, Dress.picture(faction, "mana"), _along(0.0), 58.0)

## The dragon comes out of a cloud.
func _draw_cloud(at: Vector2, dense: float) -> void:
	for i in 9:
		var way := Vector2.from_angle(i * 2.4) * Vector2(17, 9) * (0.4 + 0.6 * float(i % 3) / 2.0)
		var wide := 46.0 + 9.0 * sin(_clock * 0.9 + i * 1.7)
		_top.draw_texture_rect(Dress.halo(), Rect2(at + way - Vector2(wide, wide) / 2.0, Vector2(wide, wide)), false, Color(1.0, 0.90, 0.80, 0.55 * dense))

func _bulb(share: float) -> Vector2:
	return _along(_way[-1] * share) + Vector2(0, 14)

func _bolt(from: Vector2, to: Vector2, color: Color) -> void:
	var pts := PackedVector2Array([from])
	for i in range(1, 6):
		pts.append(from.lerp(to, i / 6.0) + Vector2(randf_range(-3, 3), randf_range(-8, 8)))
	pts.append(to)
	_light.draw_polyline(pts, Color(color, 0.9), 2.0, true)
	_light.draw_polyline(pts, Color(1, 1, 1, 0.8), 1.0, true)
	_glow(from, 34.0, color)

func _draw_top() -> void:
	var at := place_of(COUNT)
	var all := _way[-1]
	var hot := _spent()
	match faction:
		"Eldritch Pact":
			_draw_tentacle(maxf(30.0, all * hot))
		"Dragon Soul":
			const LONG := 222.0
			var head := maxf(74.0, all * hot)
			_ribbon(_top, Dress.picture(faction, "rider"), maxf(0.0, head - LONG), head, 57.0, Color(1.12, 1.08, 1.05), 8.0, maxf(0.0, 1.0 - head / LONG), 1.0)
			_draw_cloud(_along(0.0), clampf(1.6 - head / LONG, 0.0, 1.0))
		"Aether-Mech":
			for i in 11:
				var share := (i + 0.5) / 11.0
				_stamp(_top, Dress.picture(faction, "mana" if share > hot else "empty"), _bulb(share), 23.0, Color.WHITE, PI)
	_draw_number(at)

func _draw_number(at: Vector2) -> void:
	var font := Look.title_font()
	var text := number()
	var tall := 42 if text.length() < 2 else (36 if text.length() < 3 else 28)
	var ink := Look.IVORY
	var edge := Color(0.03, 0.02, 0.05, 0.92)
	match faction:
		"Dragon Soul":
			ink = Color("6d1512")
			edge = Color(1.0, 0.93, 0.75, 0.9)
		"Aether-Mech":
			ink = Color("d8fbff")
		"Eldritch Pact":
			ink = Color("eaffc9")
			tall -= 8
	var box := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall)
	var from := at + Vector2(-box.x / 2.0, tall * 0.36)
	_top.draw_string_outline(font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, 7, edge)
	_top.draw_string(font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, ink)
	var below := ""
	if thinking:
		below = ".".repeat(1 + int(_clock * 3.0) % 3)
	elif time >= 0.0 and not finished:
		below = _minutes()
	if below == "":
		return
	var hurry := _hurried()
	var plain := Look.theme().default_font
	var high := 26 if hurry else 19
	box = plain.get_string_size(below, HORIZONTAL_ALIGNMENT_LEFT, -1, high)
	from = Vector2(at.x - box.x / 2.0, at.y + BIG + 27.0)
	_top.draw_string_outline(plain, from, below, HORIZONTAL_ALIGNMENT_LEFT, -1, high, 7, Color(0.03, 0.03, 0.06, 0.9))
	_top.draw_string(plain, from, below, HORIZONTAL_ALIGNMENT_LEFT, -1, high, Look.BAD if hurry else Dress.accent(faction))
