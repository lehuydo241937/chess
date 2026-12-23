## Short-lived visual effects. Every call cleans up after itself.
class_name Effects
extends Node3D

static var _cube: BoxMesh

func _glow(color: Color, power := 2.5) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = color * power
	m.albedo_color.a = 1.0
	return m

## Small cubes flying out.
func burst(at: Vector3, color: Color, amount := 18, force := 4.0, rise := 0.0) -> void:
	if Session.instant:
		return
	if _cube == null:
		_cube = BoxMesh.new()
		_cube.size = Vector3.ONE * 0.13
	var p := CPUParticles3D.new()
	p.mesh = _cube
	p.material_override = _glow(color, 1.8)
	p.amount = amount
	p.one_shot = true
	p.explosiveness = 0.95
	p.lifetime = 0.75
	p.speed_scale = Session.speed
	p.direction = Vector3.UP
	p.spread = 180.0 if rise == 0.0 else 35.0
	p.initial_velocity_min = force * 0.4
	p.initial_velocity_max = force
	p.gravity = Vector3(0, -9.0 if rise == 0.0 else rise, 0)
	p.scale_amount_min = 0.4
	p.scale_amount_max = 1.2
	var fade := Curve.new()
	fade.add_point(Vector2(0, 1))
	fade.add_point(Vector2(1, 0))
	p.scale_amount_curve = fade
	p.angular_velocity_max = 300.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 0.35
	p.position = at
	add_child(p)
	p.emitting = true
	_free_later(p, 1.2)

## Flat ring that spreads over the ground.
func ring(at: Vector3, color: Color, size := 1.6) -> void:
	if Session.instant:
		return
	var r := MeshInstance3D.new()
	var t := TorusMesh.new()
	t.inner_radius = 0.86
	t.outer_radius = 1.0
	t.rings = 28
	t.ring_segments = 4
	r.mesh = t
	var m := _glow(color, 2.0)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	r.material_override = m
	r.position = at
	r.scale = Vector3(0.2, 0.3, 0.2)
	add_child(r)
	var tw := create_tween().set_parallel().set_speed_scale(Session.speed)
	tw.tween_property(r, "scale", Vector3(size, 0.1, size), 0.45).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUART)
	tw.tween_property(m, "albedo_color:a", 0.0, 0.45)
	tw.chain().tween_callback(r.queue_free)

## Half a bubble that swells over a piece and fades.
func dome(at: Vector3, color: Color, size := 1.8) -> void:
	if Session.instant:
		return
	var d := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 1.0
	s.height = 2.0
	s.radial_segments = 24
	s.rings = 12
	d.mesh = s
	var m := _glow(color, 1.4)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.cull_mode = BaseMaterial3D.CULL_FRONT
	m.albedo_color.a = 0.34
	d.material_override = m
	d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	d.position = at
	d.scale = Vector3.ONE * 0.3
	add_child(d)
	var tw := create_tween().set_parallel().set_speed_scale(Session.speed)
	tw.tween_property(d, "scale", Vector3.ONE * size, 0.30).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tw.tween_property(m, "albedo_color:a", 0.0, 0.45).set_delay(0.30)
	tw.chain().tween_callback(d.queue_free)

func beam(from: Vector3, to: Vector3, color: Color, width := 0.12) -> void:
	if Session.instant:
		return
	var b := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 1.0
	c.bottom_radius = 1.0
	c.height = 1.0
	c.radial_segments = 8
	b.mesh = c
	b.material_override = _glow(color, 3.0)
	b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(b)
	var way := to - from
	var up := way.normalized()
	var side := up.cross(Vector3.UP if absf(up.y) < 0.95 else Vector3.RIGHT).normalized()
	b.transform = Transform3D(Basis(side * width, up * way.length(), side.cross(up) * width), (from + to) / 2)
	var tw := create_tween().set_speed_scale(Session.speed)
	tw.tween_method(func(k: float): b.transform.basis = Basis(side * width * k, up * way.length(), side.cross(up) * width * k), 1.0, 0.02, 0.32).set_ease(Tween.EASE_IN)
	tw.tween_callback(b.queue_free)

## A bolt that flies in an arc. Await it to know when it lands.
func shoot(from: Vector3, to: Vector3, color: Color, arc := 0.4, size := 0.17) -> void:
	if Session.instant:
		return
	var b := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = size
	s.height = size * 2.0
	s.radial_segments = 8
	s.rings = 4
	b.mesh = s
	b.material_override = _glow(color, 3.0)
	b.position = from
	add_child(b)
	var tw := create_tween().set_speed_scale(Session.speed)
	tw.tween_method(func(k: float): b.position = from.lerp(to, k) + Vector3(0, sin(k * PI) * arc, 0), 0.0, 1.0, clampf(from.distance_to(to) * 0.028, 0.1, 0.4))
	await tw.finished
	b.queue_free()

func _free_later(n: Node, seconds: float) -> void:
	get_tree().create_timer(seconds / Session.speed).timeout.connect(n.queue_free)
