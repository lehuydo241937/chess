## The scene in which a chess piece turns into a hero (or an egg, a dragon, a MegaMech).
## The first time in a match it is played in full: the camera moves in, the old piece leaves
## the stage, the new model is put together in the way of its faction, and its class shows
## what it does. After that only the assembly is shown. A click or key skips it.
class_name Entrance
extends Node3D

signal shown(title: String, full: bool)

const PARTS := preload("res://scr/shader/transform.gdshader")
const SIGIL := preload("res://scr/shader/sigil.gdshader")
const PILLAR := preload("res://scr/shader/pillar.gdshader")
const STYLE := {"Iron Sovereignty": 0, "Eldritch Pact": 1, "Dragon Soul": 2, "Aether-Mech": 3}
const GLOW := [Color("ff9a3a"), Color("a6ff3c"), Color("ff6a1e"), Color("4fe9ff")]
const DIM := 0.62  ## how much of the daylight goes away

# Seconds into the full scene.
const LEAVE := 0.30
const SWITCH := 0.85
const BUILT := 1.95
const HIT := 1.75
const AWAY := 2.65
const FULL := 3.10
const SHORT := 0.62

var _world: MatchMonitor
var _seen := {}
var _tween: Tween
var _skipping := false
var _full := false
var _piece: ChessPiece
var _old: UnitState
var _new: UnitState
var _style := 0
var _glow := Color.WHITE
var _turned := 0.0
var _mid := Vector3.ZERO
var _reach := 1.0
var _surfaces: Array[ShaderMaterial] = []
var _dressed: Array = []  ## [mesh, surface, material it had]
var _cues: Array = []  ## [time, call, runs even when skipped]
var _crowd: Array = []  ## pieces standing in front of the stage
var _daylight := {}
var _spot := SpotLight3D.new()
var _lamp := OmniLight3D.new()
var _sigil := MeshInstance3D.new()
var _pillar := MeshInstance3D.new()

func setup(world: MatchMonitor) -> void:
	_world = world
	for n in ["Sun", "Fill"]:
		var l: Light3D = world.get_node("Surroundings/" + n)
		_daylight[l] = l.light_energy
	var env := _environment()
	_daylight[env] = [env.ambient_light_energy, env.background_energy_multiplier]
	_spot.spot_angle = 34.0
	_spot.spot_range = 24.0
	_spot.shadow_enabled = true
	_lamp.omni_range = 9.0
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2.ONE * 2.0
	_sigil.mesh = floor_mesh
	_sigil.material_override = ShaderMaterial.new()
	_sigil.material_override.shader = SIGIL
	var tube := CylinderMesh.new()
	tube.cap_bottom = false
	tube.cap_top = false
	tube.height = 9.0
	tube.top_radius = 1.0
	tube.bottom_radius = 1.0
	tube.radial_segments = 28
	_pillar.mesh = tube
	_pillar.material_override = ShaderMaterial.new()
	_pillar.material_override.shader = PILLAR
	for n: Node3D in [_spot, _lamp, _sigil, _pillar]:
		n.visible = false
		add_child(n)
	for n: GeometryInstance3D in [_sigil, _pillar]:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _exit_tree() -> void:
	_set_daylight(0.0)

## What counts as the same transformation.
static func key(u: UnitState) -> String:
	return "%s %s %s %s" % [u.form, u.faction, u.base, u.role] if u.form in ["hero", "normal"] else u.form

## A new match: everything is new again.
func forget() -> void:
	_seen.clear()

func is_playing() -> bool:
	return _tween != null and _tween.is_valid()

func skip() -> void:
	if is_playing():
		_skipping = true
		_tween.custom_step(99.0)

func _input(event: InputEvent) -> void:
	if not is_playing() or not _full or _world.ui.is_blocking():
		return
	var click: bool = event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed
	if click or (event is InputEventKey and event.pressed and not event.echo):
		get_viewport().set_input_as_handled()
		skip()

## Turns the piece on screen into `u`. Returns when the stage is clear again.
func play(p: ChessPiece, u: UnitState, sound: String, color: Color) -> void:
	_piece = p
	_old = p.info.copy()
	_new = u.copy()
	_full = Session.scenes and not _seen.has(key(u))
	_seen[key(u)] = true
	_style = STYLE.get(u.faction, 0)
	_glow = GLOW[_style]
	_skipping = false
	_mid = Board.world(u.pos)
	for o in u.offsets:
		_mid += Vector3(-2 * o.x, 0, 2 * o.y) / u.offsets.size()
	_reach = [1.0, 1.0, 1.7, 1.7, 2.1][mini(u.offsets.size(), 4)]
	var to_camera := _world.camera.camera.global_position - _mid
	var ahead := 1.0 if u.side == 0 else -1.0
	_turned = PI if _full and to_camera.z * ahead < 0.0 else 0.0
	p.posing = true
	_plan(sound, color)
	if _full:
		_set_stage()
	shown.emit(u.title(), _full)
	var length := FULL if _full else SHORT
	_tween = create_tween().set_speed_scale(Session.speed)
	_tween.tween_method(_at, 0.0, length, length)
	await _tween.finished
	_clear_stage()

# --- What happens when ----------------------------------------------------

func _cue(time: float, what: Callable, always := false) -> void:
	_cues.append([time, what, always])

func _plan(sound: String, color: Color) -> void:
	_cues.clear()
	var fx := _world.effects
	var at := _mid + Vector3(0, 0.15, 0)
	var switch := SWITCH if _full else 0.0
	var built := BUILT if _full else 0.50
	if _full:
		_cue(0.0, func(): Sound.play("turn", 0.7))
		_cue(LEAVE, func(): Sound.play(["spawn", "infect", "shoot", "mech"][_style], 0.8))
	_cue(switch, _switch, true)
	_cue(switch, func():
		Sound.play(sound)
		fx.burst(_mid + Vector3(0, 1.0, 0), _glow if _full else color, 34, 5.0)
		fx.ring(at, _glow, 2.2 * _reach))
	# Little sounds and sparks while the parts arrive.
	var steps := 5 if _full else 2
	for i in steps:
		var k := (i + 0.6) / steps
		_cue(lerpf(switch, built, k * 0.85), func():
			Sound.play(["block", "infect", "spawn", "click"][_style], [0.8, 0.9, 1.3, 1.5][_style] + 0.09 * i)
			var a := i * 2.4
			var spot := _mid + Vector3(cos(a) * 0.7 * _reach, 0.3 + 1.7 * k, sin(a) * 0.7 * _reach)
			fx.burst(spot, _glow, 12, 3.4, 2.4 if _style in [1, 2] else 0.0))
	if _full:
		_cue(HIT, _finish)
	else:
		_cue(0.40, func(): fx.ring(at, _glow, 1.8 * _reach))

## The class of the hero shows itself.
func _finish() -> void:
	var fx := _world.effects
	var floor_at := _mid + Vector3(0, 0.2, 0)
	var top := _mid + Vector3(0, _piece.height, 0)
	var act: String = _new.role if _new.form == "hero" else {"dragon": "Fighter", "dragoneye": "Fighter", "megamech": "Tanker"}.get(_new.form, "Supporter")
	match act:
		"Supporter":
			Sound.play("heal", 0.85)
			for i in 3:
				_later(0.13 * i, func(): fx.ring(floor_at + Vector3(0, 0.5 * i, 0), Color("8dffb0"), (3.4 - 0.7 * i) * _reach))
			fx.burst(floor_at, Color("8dffb0"), 30, 3.0, 4.0)
		"Archer":
			Sound.play("beam", 1.1)
			fx.beam(top, top + Vector3(0, 12, 0), _glow, 0.16 * _reach)
			for i in 5:
				var a := TAU * i / 5.0 + 0.4
				_later(0.05 * i, func():
					Sound.play("shoot", 1.0 + 0.07 * i)
					fx.shoot(top, floor_at + Vector3(cos(a), 0, sin(a)) * 2.6 * _reach, _glow, 2.2, 0.12))
		"Fighter":
			Sound.play("roar" if _new.form != "hero" or _style == 2 else "hit", 0.8)
			_world.camera.shake(1.1 if _new.form != "hero" else 0.6)
			fx.ring(floor_at, _glow.lightened(0.4), 2.7 * _reach)
			fx.ring(floor_at + Vector3(0, 0.9, 0), _glow, 1.8 * _reach)
			for i in 6:
				var a := TAU * i / 6.0
				fx.burst(floor_at + Vector3(cos(a), 0, sin(a)) * _reach, _glow, 8, 5.0)
		"Tanker":
			Sound.play("land", 1.1)
			_later(0.12, func(): Sound.play("shield"))
			_world.camera.shake(0.8)
			fx.dome(_mid, _glow.lerp(Color("cfefff"), 0.5), 1.6 * _reach + 0.3)
			fx.ring(floor_at, Color("cfefff"), 2.4 * _reach)
			fx.burst(floor_at, Color("b9b2a6"), 24, 4.5)

func _later(seconds: float, what: Callable) -> void:
	var t := create_tween().set_speed_scale(Session.speed)
	t.tween_interval(maxf(seconds, 0.001))
	t.tween_callback(what)

## Everything on screen follows from the time in the scene.
func _at(t: float) -> void:
	while not _cues.is_empty() and _cues[0][0] <= t:
		var cue: Array = _cues.pop_front()
		if cue[2] or not _skipping:
			cue[1].call()
	if _skipping:
		return
	if not _full:
		_build(t / 0.50)
		return
	var near := smoothstep(0.0, 0.55, t) * (1.0 - smoothstep(AWAY, FULL, t))
	_set_daylight(near)
	_set_lamps(t, near)
	_fade_crowd(smoothstep(0.25, 0.75, near))
	_world.camera.focus = near
	_world.camera.focus_turn = lerpf(-30.0, 22.0, smoothstep(0.0, FULL, t))
	_world.ui.show_title(near)
	if t < SWITCH:
		_leave(clampf((t - LEAVE) / (SWITCH - LEAVE), 0.0, 1.0))
	else:
		_build((t - SWITCH) / (BUILT - SWITCH))
		_present(t)

## The chess piece leaves in its own way.
func _leave(k: float) -> void:
	var tall := _piece.height
	var side := 1.0 if _old.side == 0 else -1.0
	var gone := Vector3.ONE * (1.0 - smoothstep(0.75, 1.0, k))
	match _old.form if _old.form != "normal" else _old.base:
		"Pawn":  # hops up, spinning
			_piece.pose(Vector3(0, sin(k * PI * 0.6) * 1.5, 0), Vector3(0, k * k * 14.0, 0), gone)
		"Rook":  # sinks, shaking
			var rattle := Vector3(sin(k * 90.0), 0, cos(k * 77.0)) * 0.06 * (1.0 - k)
			_piece.pose(rattle + Vector3(0, -k * k * tall * 1.1, 0), Vector3.ZERO, Vector3(1.0 + 0.1 * k, 1, 1.0 + 0.1 * k))
		"Knight":  # rears and leaps
			_piece.pose(Vector3(0, sin(k * PI * 0.55) * 2.0, side * k * 0.5), Vector3(-side * sin(minf(k * 1.3, 1.0) * PI * 0.5) * 0.9, 0, 0), gone)
		"Bishop":  # rises and thins out into light
			_piece.pose(Vector3(0, ease(k, 2.0) * 1.4, 0), Vector3(0, k * 2.0, 0), Vector3(1.0 - 0.96 * ease(k, 2.4), 1.0 + 0.9 * k, 1.0 - 0.96 * ease(k, 2.4)))
		"Queen":  # one long pirouette
			var slim := 1.0 - 0.9 * ease(k, 3.0)
			_piece.pose(Vector3(0, 0.5 * ease(k, 2.0), 0), Vector3(0, ease(k, 2.2) * 24.0, 0), Vector3(slim, 1.0 + 0.35 * k, slim))
		"King":  # bows, then goes up in light
			var bow := sin(minf(k * 1.8, 1.0) * PI) * 0.35
			_piece.pose(Vector3(0, ease(maxf(k - 0.5, 0.0) * 2.0, 2.0) * 1.2, 0), Vector3(side * bow, 0, 0), Vector3.ONE.lerp(Vector3(0.1, 1.5, 0.1), ease(maxf(k - 0.5, 0.0) * 2.0, 2.0)))
		"egg":  # something inside wants out
			var knock := absf(sin(k * 19.0)) * k
			_piece.pose(Vector3(0, knock * 0.12, 0), Vector3(sin(k * 41.0), 0, cos(k * 33.0)) * 0.16 * k, Vector3.ONE * (1.0 + 0.22 * k * k))
		_:
			_piece.pose(Vector3(0, ease(k, 2.0) * 0.8, 0), Vector3(0, k * 5.0, 0), gone)

## The model on stage is replaced by the new one, with every surface ready to be taken apart.
func _switch() -> void:
	_piece.show_unit(_new, _world.state.players[_new.side].dragon_eye)
	_piece.place(_new.pos)
	_piece.pose(Vector3.ZERO, Vector3(0, _turned, 0))
	if _skipping:
		return
	for mesh: MeshInstance3D in _piece.meshes():
		mesh.extra_cull_margin = 8.0
		for i in mesh.mesh.get_surface_count():
			var was := mesh.get_active_material(i) as BaseMaterial3D
			if was == null or mesh.material_override != null:
				continue
			_dressed.append([mesh, i, mesh.get_surface_override_material(i)])
			var m := ShaderMaterial.new()
			m.shader = PARTS
			m.set_shader_parameter("albedo", was.albedo_color)
			m.set_shader_parameter("metallic", was.metallic)
			m.set_shader_parameter("roughness", was.roughness)
			if was.emission_enabled:
				m.set_shader_parameter("emission", was.emission)
				m.set_shader_parameter("emission_power", was.emission_energy_multiplier)
			m.set_shader_parameter("glow", _glow)
			m.set_shader_parameter("style", _style)
			m.set_shader_parameter("height", _piece.height)
			mesh.set_surface_override_material(i, m)
			_surfaces.append(m)
	_build(0.0)

## k runs from 0 to 1 while the parts come together, and on while they cool down.
func _build(k: float) -> void:
	for m in _surfaces:
		m.set_shader_parameter("progress", k * (1.02 if _full else 1.35))
		m.set_shader_parameter("flash", exp(-absf(k - 0.93) * 11.0) if _full else 0.0)

## The hero lands, and turns from the audience to the enemy.
func _present(t: float) -> void:
	var stomp := 0.0
	if _new.role == "Tanker" or _new.form in ["megamech", "dragon"]:
		stomp = 0.55 * smoothstep(1.35, 1.58, t) * (1.0 - smoothstep(1.60, HIT, t))
	var push := sin(clampf((t - HIT) / 0.30, 0.0, 1.0) * PI) * (0.16 if _new.role != "Tanker" else -0.12)
	var about := _turned * (1.0 - smoothstep(HIT + 0.38, AWAY + 0.15, t))
	_piece.pose(Vector3(0, stomp, 0), Vector3(0, about, 0), Vector3(1.0 - push * 0.5, 1.0 + push, 1.0 - push * 0.5))

# --- The stage ------------------------------------------------------------

func _environment() -> Environment:
	return (_world.get_node("Surroundings/WorldEnvironment") as WorldEnvironment).environment

func _set_daylight(near: float) -> void:
	var left := 1.0 - DIM * near
	for l in _daylight:
		if l is Environment:
			l.ambient_light_energy = _daylight[l][0] * left
			l.background_energy_multiplier = _daylight[l][1] * (1.0 - 0.75 * near)
		elif is_instance_valid(l):
			l.light_energy = _daylight[l] * (1.0 - (DIM + 0.18) * near)

## Pieces between the camera and the hero disappear for the time being.
func _find_crowd(way: Vector3) -> void:
	_crowd.clear()
	for p: ChessPiece in _world.pieces.values():
		var from := p.foot() - _mid
		from.y = 0.0
		var ahead := from.dot(way)
		if p != _piece and ahead > 0.5 and from.length() < 13.0 and absf(from.cross(way).y) < 1.2 + 0.7 * _reach + 0.42 * ahead:
			_crowd.append(p)

func _fade_crowd(gone: float) -> void:
	for p in _crowd:
		if is_instance_valid(p):
			p.visible = gone < 1.0
			for m: MeshInstance3D in p.meshes():
				m.transparency = gone

func _set_stage() -> void:
	var cam := _world.camera
	cam.focus_at = _mid + Vector3(0, {"dragon": 1.9, "megamech": 1.9}.get(_new.form, 1.1 + 0.3 * (_reach - 1.0)), 0)
	cam.focus_zoom = {"dragon": 0.50, "megamech": 0.50}.get(_new.form, [0.215, 0.215, 0.31, 0.31, 0.39][mini(_new.offsets.size(), 4)])
	_world.ui.title_card.set_unit(_new, _glow)
	var way := cam.camera.global_position - _mid
	way.y = 0.0
	_find_crowd(way.normalized())
	_spot.position = _mid + way.normalized() * 6.0 + Vector3(0, 9.0, 0)
	_spot.look_at_from_position(_spot.position, _mid + Vector3(0, 1, 0))
	_lamp.position = _mid - way.normalized() * 2.2 * _reach + Vector3(0, 2.4, 0)
	_lamp.light_color = _glow
	_sigil.position = _mid + Vector3(0, 0.03, 0)
	_sigil.scale = Vector3(1, 1, 1) * (1.75 * _reach)
	_pillar.position = _mid + Vector3(0, 4.5, 0)
	_sigil.material_override.set_shader_parameter("glow", _glow)
	_sigil.material_override.set_shader_parameter("style", _style)
	_pillar.material_override.set_shader_parameter("glow", _glow)
	for n: Node3D in [_spot, _lamp, _sigil, _pillar]:
		n.visible = true

func _set_lamps(t: float, near: float) -> void:
	_spot.light_energy = 7.0 * near
	_lamp.light_energy = 3.0 * near
	_sigil.material_override.set_shader_parameter("open", ease(clampf(t / 0.7, 0.0, 1.0), 0.35) * near)
	_sigil.material_override.set_shader_parameter("turned", t * 0.9)
	var light := exp(-pow((t - SWITCH) / 0.20, 2.0)) + 0.45 * exp(-pow((t - HIT) / 0.16, 2.0))
	_pillar.scale = Vector3(1, 1, 1) * Vector3(0.95 * _reach * (0.35 + 0.65 * light), 1, 0.95 * _reach * (0.35 + 0.65 * light))
	_pillar.material_override.set_shader_parameter("power", light * 1.6)
	_pillar.material_override.set_shader_parameter("run", t)

func _clear_stage() -> void:
	_tween = null
	_cues.clear()
	for d in _dressed:
		if is_instance_valid(d[0]):
			d[0].set_surface_override_material(d[1], d[2])
			d[0].extra_cull_margin = 0.0
	_dressed.clear()
	_surfaces.clear()
	for n: Node3D in [_spot, _lamp, _sigil, _pillar]:
		n.visible = false
	_set_daylight(0.0)
	_fade_crowd(0.0)
	_crowd.clear()
	_world.camera.focus = 0.0
	_world.ui.show_title(0.0)
	if is_instance_valid(_piece):
		_piece.stop_posing()
	_piece = null
