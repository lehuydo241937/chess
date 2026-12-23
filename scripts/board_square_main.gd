## One square of the board: the land tile, its light or dark top, and the glow on it.
class_name Square
extends Node3D

const TILES := {"": "tile_plain", "Iron Sovereignty": "tile_iron", "Eldritch Pact": "tile_eldritch", "Dragon Soul": "tile_dragon", "Aether-Mech": "tile_aether"}
## Top colours per land: dark square, light square.
const TOPS := {
	"": [Color("4a5168"), Color("aba492")],
	"Iron Sovereignty": [Color("3f4854"), Color("8e99a3")],
	"Eldritch Pact": [Color("3a2a4a"), Color("8d7a9b")],
	"Dragon Soul": [Color("5a2f33"), Color("bba47e")],
	"Aether-Mech": [Color("23474c"), Color("a69375")],
}
const TINTS := {
	"move": Color("6fd3ff"), "attack": Color("ff4a3d"), "skill": Color("c58bff"), "card": Color("ffd257"),
	"select": Color("ffffff"), "last": Color("ffe9a8"), "hover": Color("ffe9a8"),
}
const SHAPES := {"move": 0.0, "attack": 1.0, "skill": 2.0, "card": 2.0, "select": 3.0, "last": 4.0, "hover": 5.0}

static var _tops := {}
static var _mark_material: ShaderMaterial
static var _mark_mesh: PlaneMesh

var cell := Vector2i.ZERO
var board_type := ""
var level := 0
var mark := "":
	set(value):
		if value != mark:
			mark = value
			_show_mark()

var _model: Node3D
var _glow: MeshInstance3D

func set_board_position(c: Vector2i) -> void:
	cell = c
	position = Board.world(c) - Vector3(0, 2, 0)

func set_land(env: String, land_level: int) -> void:
	if _model != null and env == board_type and land_level == level:
		return
	board_type = env
	level = land_level
	if _model != null:
		_model.queue_free()
	var file: String = TILES[env] + ("2" if env == "Eldritch Pact" and land_level > 1 else "")
	_model = load("res://scr/model/environment/%s.glb" % file).instantiate()
	add_child(_model)
	# Turn the decorations a little differently on every square.
	_model.rotation.y = PI / 2 * posmod(cell.x * 7 + cell.y * 3, 4)
	for m: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			if mat != null and mat.resource_name.begins_with("TileTop"):
				m.set_surface_override_material(i, _top_material(env, posmod(cell.x + cell.y, 2)))

static func _top_material(env: String, light: int) -> Material:
	var key := [env, light]
	if not _tops.has(key):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = TOPS[env][light]
		mat.roughness = 0.72
		_tops[key] = mat
	return _tops[key]

func _show_mark() -> void:
	if mark == "":
		if _glow != null:
			_glow.visible = false
		return
	if _glow == null:
		_glow = make_glow()
		_glow.position.y = 2.05
		add_child(_glow)
	_glow.visible = true
	_glow.set_instance_shader_parameter("tint", TINTS[mark])
	_glow.set_instance_shader_parameter("shape", SHAPES[mark])

static func make_glow() -> MeshInstance3D:
	if _mark_material == null:
		_mark_material = ShaderMaterial.new()
		_mark_material.shader = load("res://scr/shader/square_mark.gdshader")
		_mark_mesh = PlaneMesh.new()
		_mark_mesh.size = Vector2(1.94, 1.94)
	var g := MeshInstance3D.new()
	g.mesh = _mark_mesh
	g.material_override = _mark_material
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return g
