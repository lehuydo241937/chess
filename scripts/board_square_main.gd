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
	"select": Color("ffffff"), "last": Color("ffe9a8"), "hover": Color("ffe9a8"), "threat": Color("ff2a1a"), "range": Color("e8a24a"),
	# What the mouse asks about: a move on the timeline, or a line in the piece panel.
	"past": Color("ffe08a"), "reach": Color("ff8a5c"), "step": Color("6fd3ff"), "friend": Color("7dff9a"), "foe": Color("ff5a3d"), "new": Color("c58bff"), "scrap": Color("53f0ff"),
}
const SHAPES := {"move": 0.0, "attack": 1.0, "skill": 2.0, "card": 2.0, "select": 3.0, "last": 4.0, "hover": 5.0, "threat": 3.0, "range": 0.0,
	"past": 3.0, "reach": 0.0, "step": 0.0, "friend": 2.0, "foe": 1.0, "new": 2.0, "scrap": 2.0}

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
	_model = Models.make("res://scr/model/environment/%s.glb" % file)
	add_child(_model)
	# Turn the decorations a little differently on every square.
	_model.rotation.y = PI / 2 * posmod(cell.x * 7 + cell.y * 3, 4)
	for m: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false):
		m.set_instance_shader_parameter("side_color", TOPS[env][posmod(cell.x + cell.y, 2)])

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
