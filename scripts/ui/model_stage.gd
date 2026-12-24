## A little stage with one piece on it, to look at from all sides.
class_name ModelStage
extends SubViewportContainer

const TILE := {"": "tile_plain", "Iron Sovereignty": "tile_iron", "Eldritch Pact": "tile_eldritch", "Dragon Soul": "tile_dragon", "Aether-Mech": "tile_aether"}

## The pedestal goes down into the dark instead of ending at the edge.
const FADE := """shader_type canvas_item;
void fragment() {
	COLOR = texture(TEXTURE, UV);
	COLOR.a *= smoothstep(1.0, 0.80, UV.y) * smoothstep(0.0, 0.05, UV.x) * smoothstep(1.0, 0.95, UV.x) * smoothstep(0.0, 0.03, UV.y);
}"""
const VIEW := 30.0  ## degrees from top to bottom

var piece: ChessPiece
var _view := SubViewport.new()
var _table := Node3D.new()   ## turns under the mouse
var _camera := Camera3D.new()
var _angle := 0.45
var _tilt := 0.30
var _far := 1.0
var _held := false
var _wide := 1.5   ## from the middle to the farthest corner
var _tall := 2.0

func _init() -> void:
	stretch = true
	var fade := Shader.new()
	fade.code = FADE
	material = ShaderMaterial.new()
	material.shader = fade
	mouse_default_cursor_shape = Control.CURSOR_DRAG
	_view.own_world_3d = true
	_view.transparent_bg = true
	_view.msaa_3d = Viewport.MSAA_4X
	add_child(_view)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0, 0, 0, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("8f97b8")
	env.ambient_light_energy = 0.75
	var sky := Sky.new()
	var paint := ProceduralSkyMaterial.new()
	paint.sky_top_color = Color("aab4d8")
	paint.sky_horizon_color = Color("e6d9c6")
	paint.ground_bottom_color = Color("2a2838")
	paint.ground_horizon_color = Color("6b6478")
	sky.sky_material = paint
	env.sky = sky
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_white = 5.0
	env.glow_enabled = true
	env.glow_intensity = 0.5
	var world := WorldEnvironment.new()
	world.environment = env
	_view.add_child(world)
	for l in [[Vector3(-46, -38, 0), Color("fff0dc"), 1.7, true], [Vector3(-20, 150, 0), Color("9db8ff"), 1.0, false]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = l[0]
		sun.light_color = l[1]
		sun.light_energy = l[2]
		sun.shadow_enabled = l[3]
		_view.add_child(sun)
	_view.add_child(_table)
	_camera.fov = VIEW
	_view.add_child(_camera)

func show_unit(u: UnitState) -> void:
	for c in _table.get_children():
		_table.remove_child(c)
		c.queue_free()
	piece = ChessPiece.new()
	_table.add_child(piece)
	piece.show_unit(u)
	var mid := piece.middle()
	piece.position = -mid
	for o in u.offsets:
		var tile := Models.make("res://scr/model/environment/%s.glb" % TILE[u.faction if u.form != "normal" else ""])
		tile.position = Vector3(-2 * o.x, -2, 2 * o.y) - mid
		for m: MeshInstance3D in tile.find_children("*", "MeshInstance3D", true, false):
			m.set_instance_shader_parameter("side_color", Square.TOPS[u.faction if u.form != "normal" else ""][posmod(o.x + o.y, 2)])
		_table.add_child(tile)
	var wide := 0.0
	for o in u.offsets:
		wide = maxf(wide, Vector2(-2 * o.x - mid.x, 2 * o.y - mid.z).length() + 1.3)
	_tall = piece.height
	_wide = wide
	_far = 1.0

func play(move: String) -> void:
	if move == "idle":
		for a: AnimationPlayer in piece.players():
			a.play("idle", 0.2)
	else:
		piece.act(move)

func _process(delta: float) -> void:
	if not _held:
		_angle += delta * 0.25
	var half := tan(deg_to_rad(VIEW / 2.0))
	var away := maxf(_wide * 0.84 / (half * size.x / maxf(size.y, 1.0)), _tall * 0.72 / half) * _far
	var at := Vector3(0, _tall * 0.36, 0)
	_camera.position = at + Vector3(sin(_angle) * cos(_tilt), sin(_tilt), cos(_angle) * cos(_tilt)) * away
	_camera.basis = Basis.looking_at(at - _camera.position)

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		match event.button_index:
			MOUSE_BUTTON_LEFT: _held = event.pressed
			MOUSE_BUTTON_WHEEL_UP: _far = maxf(0.55, _far * 0.92)
			MOUSE_BUTTON_WHEEL_DOWN: _far = minf(1.6, _far * 1.08)
		accept_event()
	elif event is InputEventMouseMotion and _held:
		_angle -= event.relative.x * 0.009
		_tilt = clampf(_tilt + event.relative.y * 0.006, -0.15, 1.2)
