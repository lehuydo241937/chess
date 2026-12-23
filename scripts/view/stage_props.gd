## What joins a hero on stage: the dragon that brings the armour, the tentacles, stones and
## living ground of an Eldritch rite. Everything follows from the progress of the scene.
class_name StageProps
extends Node3D

const DIR := "res://scr/model/character/props/"
const SERPENT := preload("res://scr/shader/serpent.gdshader")
const TENTACLE := preload("res://scr/shader/tentacle.gdshader")
const CREEP := preload("res://scr/shader/creep.gdshader")
const FIRE := Color("ff7a24")
const BILE := Color("a6ff3c")
const ARMS := 7
const FAR := -13.0  ## where the dragon's flight begins, before the coil

var _serpent: Node3D
var _serpent_look: Array[ShaderMaterial] = []
var _tentacles: Array[Node3D] = []
var _arms: Array[MeshInstance3D] = []
var _stones: Node3D
var _ground := MeshInstance3D.new()
var _way := ""
var _reach := 1.0
var _length := 0.0  ## of the dragon's whole flight

## Gives every surface of a mesh its own material of a scene shader.
static func dress(mesh: MeshInstance3D, shader: Shader, glow: Color) -> Array[ShaderMaterial]:
	var made: Array[ShaderMaterial] = []
	for i in mesh.mesh.get_surface_count():
		var was := mesh.get_active_material(i) as BaseMaterial3D
		if was == null or mesh.material_override != null:
			continue
		var m := ShaderMaterial.new()
		m.shader = shader
		m.set_shader_parameter("albedo", was.albedo_color)
		m.set_shader_parameter("metallic", was.metallic)
		m.set_shader_parameter("roughness", was.roughness)
		if was.emission_enabled:
			m.set_shader_parameter("emission", was.emission)
			m.set_shader_parameter("emission_power", was.emission_energy_multiplier)
		m.set_shader_parameter("glow", glow)
		mesh.set_surface_override_material(i, m)
		made.append(m)
	return made

func _init() -> void:
	_serpent = _load("serpent")
	for mesh: MeshInstance3D in _meshes(_serpent):
		mesh.extra_cull_margin = 40.0
		_serpent_look.append_array(dress(mesh, SERPENT, FIRE))
	var look := {}
	for i in ARMS:
		var t := _load("tentacle")
		_tentacles.append(t)
		for mesh: MeshInstance3D in _meshes(t):
			mesh.extra_cull_margin = 4.0
			_arms.append(mesh)
			if look.is_empty():
				dress(mesh, TENTACLE, BILE)
				for j in mesh.mesh.get_surface_count():
					look[j] = mesh.get_surface_override_material(j)
			for j in look:
				mesh.set_surface_override_material(j, look[j])
	_stones = _load("stones")
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2.ONE * 2.0
	_ground.mesh = floor_mesh
	_ground.material_override = ShaderMaterial.new()
	_ground.material_override.shader = CREEP
	_ground.material_override.set_shader_parameter("glow", BILE)
	_ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ground)
	clear()

func _load(what: String) -> Node3D:
	var n: Node3D = load(DIR + what + ".glb").instantiate()
	add_child(n)
	return n

func _meshes(n: Node) -> Array:
	return n.find_children("*", "MeshInstance3D", true, false)

func clear() -> void:
	_way = ""
	for n: Node3D in [_serpent, _stones, _ground] + _tentacles:
		n.visible = false

## Gets everything ready around `mid`. `reach` is half the width of the hero in squares.
func set_up(way: String, mid: Vector3, facing: float, reach: float, height: float) -> void:
	clear()
	_way = way
	_reach = reach
	position = mid
	rotation.y = facing
	match way:
		"warrior":
			_serpent.visible = true
			var radius := 1.22 * lerpf(1.0, reach, 0.85)
			var coil := radius * TAU * 1.45
			_length = coil + 3.4 + 7.6
			for m in _serpent_look:
				m.set_shader_parameter("radius", radius)
				m.set_shader_parameter("coil", coil)
				m.set_shader_parameter("top", height + 0.15)
				m.set_shader_parameter("girth", lerpf(1.0, reach, 0.55))
		"infest", "ritual":
			_ground.visible = true
			_ground.position.y = 0.035
			_ground.scale = Vector3.ONE * (1.75 if way == "infest" else 1.95) * reach
			_ground.material_override.set_shader_parameter("ritual", way == "ritual")
			if way == "ritual":
				_stones.visible = true
				_stones.scale = Vector3.ONE * lerpf(1.0, reach, 0.6)
				_stones.scale.x = 1.5 * reach
				_stones.scale.z = 1.5 * reach
				for i in ARMS:
					var a := TAU * (i + 0.25) / ARMS
					_tentacles[i].visible = true
					_tentacles[i].position = Vector3(sin(a), 0, cos(a)) * 1.02 * reach
					_tentacles[i].rotation.y = a + PI
					_tentacles[i].scale = Vector3.ONE * lerpf(0.95, reach, 0.6)
	show_at(-0.3, 0.0)

## Where the dragon's head is on its way: 0 to 1 around the piece, more once it dives.
func flight(p: float) -> float:
	return lerpf(FAR, _length, clampf((p + 0.16) / 1.14, 0.0, 1.0))

func show_at(p: float, t: float) -> void:
	match _way:
		"warrior":
			for m in _serpent_look:
				m.set_shader_parameter("at", flight(p))
		"infest":
			_ground_at(smoothstep(-0.25, 0.5, p) * (1.0 - smoothstep(1.12, 1.45, p)), t, 0.0)
		"ritual":
			var open := smoothstep(-0.25, 0.0, p) * (1.0 - smoothstep(1.10, 1.40, p))
			_ground_at(open, t, smoothstep(0.34, 0.41, p) * (1.0 - smoothstep(0.52, 0.60, p)))
			_stones.position.y = -1.0 + 1.0 * smoothstep(-0.24, -0.02, p) * (1.0 - smoothstep(1.15, 1.4, p))
			for i in ARMS:
				var late := 0.03 * (i * 3 % ARMS)
				# Up, over the piece, down with it; then out of the way of what comes up instead.
				var rise := smoothstep(-0.14, 0.06, p - late)
				rise -= 0.55 * smoothstep(0.20, 0.42, p)
				rise += 0.35 * smoothstep(0.50, 0.66, p - late)
				rise -= 0.85 * smoothstep(0.88, 1.14, p - late)
				var curl := lerpf(-0.5, 2.7, smoothstep(0.04, 0.20, p - late))
				curl = lerpf(curl, -1.5 - 0.4 * (i % 2), smoothstep(0.48, 0.70, p - late))
				_arms[i].set_instance_shader_parameter("rise", clampf(rise, 0.0, 1.0))
				_arms[i].set_instance_shader_parameter("curl", curl)
				_arms[i].set_instance_shader_parameter("wave", t * 1.6 + i * 1.9)

func _ground_at(open: float, t: float, lid: float) -> void:
	_ground.material_override.set_shader_parameter("open", open)
	_ground.material_override.set_shader_parameter("turned", t)
	_ground.material_override.set_shader_parameter("lid", clampf(lid, 0.0, 1.0))
