## The line at the top of the screen. Its ten points are the last ten moves of both players,
## larger the newer they are; the big one on the right is the turn that is being played, in a
## medallion of the faction whose turn it is.
## The medallion sends out a ray of light behind the points, which sit on it like pieces on a
## skewer: the time that is left. It shortens,
## and turns from yellow to orange at one half and to red below one tenth.
class_name Timeline
extends Control

## The mouse is on a move that touched these squares, or on none.
signal pointed(cells: Array)

const COUNT := 10
const SIZE := Vector2(740, 150)
const MID := 62.0      ## height of the middle of all points and of the beam
const BIG := 46.0      ## radius of the current turn
const RIM := 57.0      ## where the beam leaves the medallion, counted from its middle
const START := 10.0    ## how far to the left a whole beam reaches
const BEAM := 10.0     ## half its width at the medallion
const WARNING := 0.5
const DANGER := 0.1
const LIGHT := {"calm": Color("ffcf3a"), "warning": Color("ff7a14"), "danger": Color("ff1f14")}
const FAR_OFF := Vector2(-99, -99)
## How long a move of the enemy is read out, in seconds.
const READING := 4.0
const KIND_COLOR := {"move": Color("26324c"), "attack": Color("5e1f1d"), "skill": Color("41265f"), "card": Color("5a4418")}

var faction: String = GameData.FACTIONS[0]
var side := 0
var turn := 1
var entries: Array = []
var time := -1.0       ## share of the time that is left; negative without a clock
var seconds := 0.0
var thinking := false  ## the computer is at work
var finished := false
## The side of the player on screen. What the other side does is read out without being asked.
var reader := -1
## What the two sides are called.
var names: Array = Look.SIDE_NAME

var _beam := ColorRect.new()
var _ray := ShaderMaterial.new()
var _shade: Color = LIGHT.calm  ## on its way from one colour to the next
var _light := Control.new()  ## everything that shines
var _top := Control.new()
var _note_box := PanelContainer.new()
var _note := Look.label("", 19, Look.IVORY)
var _under := -1       ## index of the point under the mouse
var _slide := 0.0      ## 1 when a new point has just appeared, then 0
var _clock := 0.0      ## for everything that moves
var _blink := 3.0
var _turned := 0.0     ## angle of the wheel
var _reading := 0.0    ## seconds that the newest move is still read out
var _told := ""        ## what has been read out

func _init() -> void:
	custom_minimum_size = SIZE
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_STOP
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var shine := CanvasItemMaterial.new()
	shine.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_light.material = shine
	_ray.shader = preload("res://scr/shader/beam.gdshader")
	_beam.material = _ray
	_beam.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_beam.show_behind_parent = true
	_beam.position = Vector2(0, MID - 45.0)
	_beam.size = Vector2(_x_of(COUNT), 90)
	_ray.set_shader_parameter("size", _beam.size)
	_ray.set_shader_parameter("rim", RIM)
	_ray.set_shader_parameter("wide", BEAM)
	add_child(_beam)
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

# --- Where things are ----------------------------------------------------

## Points are counted from the oldest, 0, to the current turn, 10. Values between are used
## while they move up.
func radius_of(i: float) -> float:
	return 13.0 + 2.0 * i if i <= 9.0 else lerpf(31.0, BIG, i - 9.0)

func place_of(i: float) -> Vector2:
	var low := floori(clampf(i, 0.0, 10.0))
	var x := _x_of(low)
	return Vector2(lerpf(x, _x_of(low + 1), i - low) if i > low else x, MID)

func _x_of(i: int) -> float:
	if i >= COUNT:
		return SIZE.x - 66.0
	var x := 34.0
	for k in i:
		x += radius_of(k) + radius_of(k + 1) + 9.0
	return x

# --- The beam ------------------------------------------------------------

static func stage(share: float) -> String:
	return "calm" if share > WARNING else ("warning" if share >= DANGER else "danger")

func stage_now() -> String:
	return stage(1.0 - _spent())

func whole_length() -> float:
	return _x_of(COUNT) - RIM - START

func beam_length() -> float:
	return whole_length() * (1.0 - _spent())

## Half the width of the beam, from 0 at the medallion to 1 at its tip.
func beam_width(out: float) -> float:
	return BEAM * (1.0 - out)

## Where and how large point `i` is drawn just now: it moves up when a new one comes in.
func _spot(i: int) -> Vector2:
	if _entry(i).is_empty():
		return Vector2(_x_of(i), radius_of(i) * 0.42)
	var spot := minf(10.0, i + _slide)
	return Vector2(place_of(spot).x, radius_of(minf(spot, 9.0)) + (3.0 if i == _under else 0.0))

## What the points hide of the light behind them, as (middle, radius). The older ones are
## transparent, and it must not shine through their pictures.
func beads() -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in COUNT:
		var spot := _spot(i)
		out.append(spot if _entry(i).is_empty() else Vector2(spot.x, spot.y * 0.97))
	return out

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
	if animated:
		var last: Dictionary = moves[-1] if not moves.is_empty() else {}
		var story := _story(last) if not last.is_empty() and last.side != reader else ""
		if story != _told:
			_told = story
			_reading = READING if story != "" else 0.0
	_tell()

func pass_time(delta: float) -> void:
	if _reading > 0.0:
		_reading -= delta
		if _reading <= 0.0:
			_tell()

## A move and what came of it, in the words of the reader.
func _story(e: Dictionary) -> String:
	var other: String = {"You": "your", "Enemy": "enemy"}.get(names[1 - e.side], names[1 - e.side])
	var lines: Array = [e.text] + e.get("more", []).map(func(l): return l.replace(Chronicle.OTHER, other[0].to_upper() + other.substr(1)) if l.begins_with(Chronicle.OTHER) else l)
	return "\n".join(lines).replace(Chronicle.OTHER, other)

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
	var at := _under
	if at == -1 and _reading > 0.0:
		at = COUNT - 1
	var e := _entry(at) if at != -1 else {}
	var text := ""
	if at == COUNT:
		text = "Turn %d, %s" % [turn, names[side]]
		if time >= 0.0 and not thinking:
			text += "\n%s left" % _minutes()
	elif not e.is_empty():
		text = "%s: %s" % [names[e.side], _story(e)]
		if _under != -1:
			text += "\nTurn %d" % e.get("turn", turn)
	_note_box.visible = text != ""
	_note.text = text
	if text != "":
		_note_box.reset_size()
		var p := place_of(at)
		_note_box.position = Vector2(p.x - _note_box.size.x / 2.0, p.y + radius_of(at) + 30.0)

func _minutes() -> String:
	var s := maxi(0, ceili(seconds))
	return "%d:%02d" % [s / 60, s % 60]

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		point_at(event.position)

# --- Moving --------------------------------------------------------------

func _hurried() -> bool:
	return time >= 0.0 and time < DANGER and not finished and not thinking

## How much of the line has been used up, 0 to 1.
func _spent() -> float:
	return 0.0 if time < 0.0 or thinking else 1.0 - time

func _process(delta: float) -> void:
	if not is_visible_in_tree() or DisplayServer.get_name() == "headless":
		return
	_clock += delta
	pass_time(delta)
	_slide = move_toward(_slide, 0.0, delta * 3.5)
	_blink -= delta
	if _blink < -0.16:
		_blink = randf_range(2.0, 6.0)
	_shade = _shade.lerp(LIGHT[stage_now()], 1.0 - exp(-delta * 5.0))
	_ray.set_shader_parameter("color", _shade)
	_ray.set_shader_parameter("len", beam_length())
	_ray.set_shader_parameter("clock", _clock)
	_ray.set_shader_parameter("beads", beads())
	_ray.set_shader_parameter("strength", _strength())
	_beam.visible = not finished
	for layer: Control in [self, _light, _top]:
		layer.queue_redraw()

## A clock that does not run gives a quiet light, one that runs out a pulsing one.
func _strength() -> float:
	if thinking:
		return 0.30 + 0.06 * sin(_clock * 2.4)
	if _hurried():
		return 1.15 + 0.35 * sin(_clock * 11.0)
	return 0.8 if time < 0.0 else 1.0

# --- Drawing -------------------------------------------------------------

func _stamp(on: CanvasItem, picture: Texture2D, at: Vector2, wide: float, tint := Color.WHITE, angle := 0.0) -> void:
	on.draw_set_transform(at, angle)
	on.draw_texture_rect(picture, Rect2(-wide / 2, -wide / 2, wide, wide), false, tint)
	on.draw_set_transform(Vector2.ZERO)

func _draw() -> void:
	draw_line(Vector2(START, MID), Vector2(_x_of(COUNT) - RIM, MID), Color(1, 1, 1, 0.10), 2.0, true)  # where the whole beam lay
	for i in COUNT:
		_draw_point(i)
	_draw_now()

func _draw_point(i: int) -> void:
	var e := _entry(i)
	var at := Vector2(_spot(i).x, MID)
	var r := _spot(i).y
	var fade := 0.42 + 0.58 * i / 9.0
	if e.is_empty():
		draw_circle(at, r, Color(0, 0, 0, 0.30), true, -1.0, true)
		draw_arc(at, r, 0, TAU, 32, Color(Dress.accent(faction), 0.35), 1.5, true)
		return
	if i == _under:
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
			_stamp(self, Dress.picture(faction, "now"), at, wide * 1.04, Color.WHITE.lerp(Color(1.5, 1.05, 0.85), hot * hot * (0.75 + 0.25 * beat)))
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
	var hot := _spent()
	var beat := 0.5 + 0.5 * sin(_clock * (14.0 if _hurried() else 3.0))
	var glow := Dress.glow(faction)
	if not finished:  # the light of the beam on the edge it leaves
		_glow(at - Vector2(RIM - 6.0, 0), 74.0, Color(_shade, 0.42 * _strength()))
	match faction:
		"Iron Sovereignty":  # the furnace behind the plate
			_glow(at, 112.0, Color(glow, 0.10 + 0.60 * hot * hot * (0.6 + 0.4 * beat)))
		"Eldritch Pact":
			_glow(at, 150.0, Color(glow, 0.12 + 0.25 * hot * beat))
		"Dragon Soul":
			for i in 8:  # flames licking around the pearl
				var a := TAU * i / 8.0 + _clock * 0.7
				var lick := 0.5 + 0.5 * sin(_clock * 6.0 + i * 2.3)
				_glow(at + Vector2(cos(a), sin(a)) * 40.0 + Vector2(0, -8.0 * lick), 36.0 + 20.0 * lick, Color(1.0, 0.42, 0.10, 0.22 + 0.55 * hot))
			_glow(at, 90.0, Color(1.0, 0.85, 0.55, 0.12 + 0.2 * beat))
		"Aether-Mech":
			_glow(at, 120.0, Color(glow, (0.28 + 0.10 * beat) * (randf_range(0.4, 1.0) if _hurried() else 1.0)))

func _draw_top() -> void:
	_draw_number(place_of(COUNT))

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
	_top.draw_string(plain, from, below, HORIZONTAL_ALIGNMENT_LEFT, -1, high, _shade.lightened(0.25) if time >= 0.0 and not thinking else Dress.accent(faction))
