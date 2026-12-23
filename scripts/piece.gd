## Shows one unit. It keeps its own copy of the unit's data (`info`), which the match
## scene updates as each event is played back, so numbers change when the hit lands.
class_name ChessPiece
extends Node3D

const DIR := "res://scr/model/character/"
const TEAM := [Color("e6dcc6"), Color("53525c")]
const RING := [Color("38b6ff"), Color("ff5a26")]

static var _materials := {}
## Mesh -> TriangleMesh, for picking with the mouse.
static var _shapes := {}

var info: UnitState
var height := 2.0
var selected := false
## The transformation scene moves the body itself while this is on.
var posing := false
## Use the chess pieces that are cut into shards.
var in_shards := false
var _look := ""
var _body := Node3D.new()
var _spin: Array[Node3D] = []
var _bright := true
var _time := randf() * 6.0

func _init() -> void:
	add_child(_body)

func _process(delta: float) -> void:
	_time += delta
	if posing:
		return
	_body.position.y = 0.10 + 0.07 * sin(_time * 4.0) if selected else move_toward(_body.position.y, 0.0, delta)
	for n in _spin:
		n.rotation.y += delta * 1.4

## Takes over the unit's data and rebuilds the model if it looks different now.
func show_unit(u: UnitState, dragon_eye := false) -> void:
	info = u.copy()
	var parts: Array = info.parts.map(func(p): return p.role)
	var wings := dragon_eye and info.form == "hero" and info.faction == "Dragon Soul"
	var look := str([info.form, info.faction, info.base, info.role, info.side, info.offsets, parts, info.evolved, wings])
	if look != _look:
		_look = look
		_build(wings)

func place(c: Vector2i) -> void:
	position = Board.world(c)

## Point above the unit's head, for bars and floating text.
func head() -> Vector3:
	return global_position + middle() + Vector3(0, height + 0.25, 0)

func chest() -> Vector3:
	return global_position + middle() + Vector3(0, height * 0.55, 0)

func foot() -> Vector3:
	return global_position + middle()

## From the anchor square to the middle of the whole body.
func middle() -> Vector3:
	var sum := Vector3.ZERO
	for o in info.offsets:
		sum += Vector3(-2 * o.x, 0, 2 * o.y)
	return sum / info.offsets.size()

## Moves the model around its own middle, away from its resting place.
func pose(shift: Vector3, turn := Vector3.ZERO, size := Vector3.ONE) -> void:
	var mid := middle()
	var b := Basis.from_euler(turn) * Basis.from_scale(size.max(Vector3.ONE * 0.001))
	_body.transform = Transform3D(b, mid + shift - b * mid)

func stop_posing() -> void:
	posing = false
	_body.transform = Transform3D.IDENTITY

## Every visible part of the model.
func meshes() -> Array:
	return _body.find_children("*", "MeshInstance3D", true, false).filter(func(m): return m.mesh != null and not m.is_queued_for_deletion())

## Where a ray touches the model itself, or null if it passes by.
func touched_by(from: Vector3, way: Vector3) -> Variant:
	var best: Variant = null
	for mesh: MeshInstance3D in _body.find_children("*", "MeshInstance3D", true, false):
		if mesh.is_queued_for_deletion() or not mesh.mesh is ArrayMesh:
			continue
		var back := mesh.global_transform.affine_inverse()
		if mesh.get_aabb().grow(0.05).intersects_ray(back * from, (back.basis * way).normalized()) == null:
			continue
		if not _shapes.has(mesh.mesh):
			_shapes[mesh.mesh] = mesh.mesh.generate_triangle_mesh()
		var hit: Dictionary = _shapes[mesh.mesh].intersect_ray(back * from, (back.basis * way).normalized())
		if hit.is_empty():
			continue
		var at: Vector3 = mesh.global_transform * hit.position
		if best == null or from.distance_to(at) < from.distance_to(best):
			best = at
	return best

## The unit's own square closest to a point on its body.
func cell_near(at: Vector3) -> Vector2i:
	var best: Vector2i = info.pos
	for o in info.offsets:
		var c: Vector2i = info.pos + o
		if Board.world(c).distance_squared_to(at) < Board.world(best).distance_squared_to(at):
			best = c
	return best

## The ring in the plinth goes dark once the piece has nothing left to do.
func set_ready(on: bool) -> void:
	if on != _bright:
		_bright = on
		_paint()

func _build(wings: bool) -> void:
	for c in _body.get_children():
		c.queue_free()
	_spin.clear()
	height = 0.0
	match info.form:
		"normal", "thrall":
			_add(("shards/%s.glb" if in_shards else "normal/%s.glb") % info.base.to_lower())
			if info.form == "thrall":
				_add("special/infection.glb")
		"hero":
			var big := _add_big(info.config().model.trim_prefix(DIR), GameData.shape(info.faction, info.base, info.role, info.side).size())
			if wings:
				var w := _add("special/dragon_wings.glb", middle())
				var size: float = [1.0, 1.0, 1.25, 1.25, 1.7][mini(info.offsets.size(), 4)]
				w.position += w.basis.z * -0.18 * size + Vector3(0, 1.15 * big.scale.y * size, 0)
				w.scale = Vector3.ONE * size
			if info.evolved:
				_add_halo()
		"helling":
			for o in info.offsets:
				_add("special/helling.glb", Vector3(-2 * o.x, 0, 2 * o.y))
		"megamech":
			var mid := middle()
			_add("special/mech_core.glb", mid)
			for part in info.parts:
				var o: Vector2i = info.offsets[GameState.PART_ORDER.find(part.role)]
				var at := Vector3(-2 * o.x, 0, 2 * o.y)
				var leg := _add("special/mech_%s.glb" % part.role.to_lower(), at)
				leg.rotation.y = atan2(at.x - mid.x, at.z - mid.z)
		"dragon":
			_add_big("special/dragon.glb", GameData.dragon_shape(info.side).size())
		_:
			_add("special/%s.glb" % info.form)
	_paint()

## Adds a model made for `squares` squares; one that had no room to grow is drawn small.
func _add_big(file: String, squares: int) -> Node3D:
	var m := _add(file, middle())
	if info.offsets.size() < squares:
		m.scale = Vector3.ONE * 0.55
		height *= 0.55
	return m

func _add(file: String, at := Vector3.ZERO) -> Node3D:
	var m: Node3D = load(DIR + file).instantiate()
	m.position = at
	m.rotation.y = 0.0 if info.side == 0 else PI
	_body.add_child(m)
	for mesh: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		var box := mesh.get_aabb()
		height = maxf(height, box.position.y + box.size.y)
	return m

func _add_halo() -> void:
	var ring := MeshInstance3D.new()
	var t := TorusMesh.new()
	t.inner_radius = 0.80
	t.outer_radius = 0.88
	t.rings = 8
	t.ring_segments = 4
	ring.mesh = t
	ring.material_override = _glow(Color("53f0ff"), 2.2)
	ring.position = middle() + Vector3(0, 0.75, 0)
	ring.scale = Vector3.ONE * [1.0, 1.0, 1.45, 1.7, 2.0][mini(info.offsets.size(), 4)]
	_body.add_child(ring)
	_spin.append(ring)

func _paint() -> void:
	for mesh: MeshInstance3D in _body.find_children("*", "MeshInstance3D", true, false):
		if mesh.is_queued_for_deletion() or mesh.mesh == null:
			continue
		for i in mesh.mesh.get_surface_count():
			var mat := mesh.mesh.surface_get_material(i)
			if mat == null:
				continue
			if mat.resource_name.begins_with("Team"):
				mesh.set_surface_override_material(i, _team(info.side))
			elif mat.resource_name.begins_with("Ring"):
				mesh.set_surface_override_material(i, _glow(RING[info.side], 1.7 if _bright else 0.12))

static func _team(side: int) -> Material:
	var key := "team%d" % side
	if not _materials.has(key):
		var m := StandardMaterial3D.new()
		m.albedo_color = TEAM[side]
		m.vertex_color_use_as_albedo = true  # shadows baked by the Blender scripts
		m.roughness = 0.5
		m.metallic = 0.0 if side == 0 else 0.25
		m.rim_enabled = true
		m.rim = 0.25 if side == 0 else 0.7
		_materials[key] = m
	return _materials[key]

static func _glow(color: Color, power: float) -> Material:
	var key := "glow%s%s" % [color.to_html(), power]
	if not _materials.has(key):
		var m := StandardMaterial3D.new()
		m.albedo_color = color.darkened(0.3)
		m.emission_enabled = true
		m.emission = color
		m.emission_energy_multiplier = power
		_materials[key] = m
	return _materials[key]

# --- Animations. All of them can be awaited and are skipped in instant mode. ---

func _tween() -> Tween:
	var t := create_tween()
	t.set_speed_scale(Session.speed)
	return t

func walk_to(c: Vector2i, how := "move") -> void:
	var to := Board.world(c)
	if Session.instant:
		position = to
		return
	var from := position
	var far := from.distance_to(to)
	var hop := 0.25 + minf(far, 8.0) * 0.09
	if info.base == "Knight" and info.form in ["normal", "hero"]:
		hop = 1.7
	if how == "dash":
		hop = 0.15
	var time := 0.14 + minf(far, 14.0) * (0.022 if how == "dash" else 0.034)
	var t := _tween()
	t.tween_method(func(k: float): position = from.lerp(to, k) + Vector3(0, sin(k * PI) * hop, 0), 0.0, 1.0, time).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await t.finished
	position = to

func warp_to(c: Vector2i) -> void:
	if not Session.instant:
		var t := _tween()
		t.tween_property(self, "scale", Vector3(0.05, 1.6, 0.05), 0.16)
		await t.finished
	place(c)
	if not Session.instant:
		var t := _tween()
		t.tween_property(self, "scale", Vector3.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		await t.finished

## Jumps at the target; the match scene plays the hit when this returns.
func lunge(at: Vector3) -> void:
	if Session.instant:
		return
	var home := position
	var way := at - (global_position + middle())
	way.y = 0
	var reach := maxf(way.length() - (1.1 if info.offsets.size() == 1 else 2.2), 0.35)
	var t := _tween()
	t.tween_property(self, "position", home - way.normalized() * 0.25, 0.09)
	t.tween_property(self, "position", home + way.normalized() * reach + Vector3(0, 0.35, 0), 0.10 + reach * 0.018).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	await t.finished

func return_to(c: Vector2i) -> void:
	if Session.instant or not is_inside_tree():
		return
	var t := _tween()
	t.tween_property(self, "position", Board.world(c), 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	await t.finished

func recoil(away: Vector3) -> void:
	if Session.instant:
		return
	away.y = 0
	var t := _tween()
	t.tween_property(self, "position", position - away.normalized() * 0.22, 0.05)
	t.tween_property(self, "position", position, 0.16)

func shake() -> void:
	if Session.instant:
		return
	var t := _tween()
	for i in 4:
		t.tween_property(_body, "position", Vector3(randf_range(-0.13, 0.13), 0, randf_range(-0.13, 0.13)), 0.035)
	t.tween_property(_body, "position", Vector3.ZERO, 0.04)

func grow_in() -> void:
	if Session.instant:
		return
	scale = Vector3.ONE * 0.05
	var t := _tween()
	t.tween_property(self, "scale", Vector3.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await t.finished

func swell() -> void:
	if Session.instant:
		return
	var t := _tween()
	t.tween_property(self, "scale", Vector3(1.18, 0.86, 1.18), 0.09)
	t.tween_property(self, "scale", Vector3.ONE, 0.24).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

## Falls over and sinks, then removes itself.
func die() -> void:
	if not Session.instant:
		var t := _tween().set_parallel()
		t.tween_property(self, "rotation:x", (0.9 if info.side == 0 else -0.9), 0.32).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		t.tween_property(self, "scale", Vector3.ONE * 0.05, 0.22).set_delay(0.2)
		await t.finished
	queue_free()

func fly_into(at: Vector3) -> void:
	if not Session.instant:
		var from := global_position
		var t := _tween()
		t.tween_method(func(k: float):
			global_position = from.lerp(at, k) + Vector3(0, sin(k * PI) * 1.8, 0)
			scale = Vector3.ONE * (1.0 - 0.8 * k), 0.0, 1.0, 0.38)
		await t.finished
	queue_free()
