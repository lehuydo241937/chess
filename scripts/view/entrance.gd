## The scene in which a chess piece turns into a hero (or an egg, a dragon, a MegaMech).
## The first time in a match it is played in full, and the piece itself is transformed in the
## way of its faction: armour flies in and slams on (Iron), something breaks out of it or drags
## it down and takes its place (Eldritch), a dragon dresses it, carries it or grows out of it
## (Dragon), its panels turn and fold into a robot (Aether). After that only a quick version is
## shown. A click or key skips it.
class_name Entrance
extends Node3D

signal shown(title: String, full: bool)

const PARTS := preload("res://scr/shader/transform.gdshader")
const OLD := preload("res://scr/shader/old_piece.gdshader")
const SIGIL := preload("res://scr/shader/sigil.gdshader")
const PILLAR := preload("res://scr/shader/pillar.gdshader")
const STYLE := {"Iron Sovereignty": 0, "Eldritch Pact": 1, "Dragon Soul": 2, "Aether-Mech": 3}
const GLOW := [Color("ff9a3a"), Color("a6ff3c"), Color("ff6a1e"), Color("4fe9ff")]
const GORE := Color("4a1430")
const DIM := 0.62  ## how much of the daylight goes away

## The shaders know them by their number.
const WAYS := ["armoury", "infest", "ritual", "warrior", "rider", "become", "unfold"]
## Eldritch heroes that are not born but called.
const CALLED := ["Rook Archer", "Rook Tanker", "Queen Tanker"]
## Dragon heroes that are dragons, or half of one.
const DRAGONS := ["Rook Tanker", "Rook Fighter"]

## When each kind of part arrives: its beginning and length as a share of the transformation.
const TIMES := {
	"armoury": {"base": Vector2(0.00, 0.22), "body": Vector2(0.04, 0.34), "wheel": Vector2(0.08, 0.40), "mount": Vector2(0.06, 0.52), "legs": Vector2(0.08, 0.40),
		"torso": Vector2(0.22, 0.42), "arm": Vector2(0.34, 0.30), "shoulder": Vector2(0.38, 0.36), "gear": Vector2(0.46, 0.34), "wing": Vector2(0.55, 0.30),
		"cloth": Vector2(0.62, 0.22), "head": Vector2(0.52, 0.36), "weapon": Vector2(0.58, 0.42), "spike": Vector2(0.50, 0.30), "sac": Vector2(0.60, 0.30)},
	"infest": {"base": Vector2(0.00, 0.30), "spike": Vector2(0.12, 0.44), "legs": Vector2(0.26, 0.32), "arm": Vector2(0.20, 0.36), "body": Vector2(0.28, 0.44),
		"torso": Vector2(0.28, 0.40), "mount": Vector2(0.26, 0.40), "wheel": Vector2(0.28, 0.40), "shoulder": Vector2(0.40, 0.30), "gear": Vector2(0.46, 0.34),
		"wing": Vector2(0.50, 0.34), "head": Vector2(0.48, 0.32), "weapon": Vector2(0.52, 0.36), "sac": Vector2(0.60, 0.38), "cloth": Vector2(0.70, 0.28)},
	"ritual": {"base": Vector2(0.40, 0.55), "body": Vector2(0.40, 0.55), "legs": Vector2(0.40, 0.55), "torso": Vector2(0.40, 0.55), "shoulder": Vector2(0.40, 0.55),
		"arm": Vector2(0.40, 0.55), "head": Vector2(0.40, 0.55), "gear": Vector2(0.40, 0.55), "weapon": Vector2(0.40, 0.55), "mount": Vector2(0.40, 0.55),
		"wheel": Vector2(0.40, 0.55), "wing": Vector2(0.40, 0.55), "cloth": Vector2(0.40, 0.55), "spike": Vector2(0.40, 0.55), "sac": Vector2(0.40, 0.55)},
	"warrior": {"base": Vector2(0.10, 0.24), "legs": Vector2(0.20, 0.40), "body": Vector2(0.24, 0.34), "torso": Vector2(0.30, 0.42), "arm": Vector2(0.36, 0.30),
		"shoulder": Vector2(0.42, 0.34), "gear": Vector2(0.48, 0.32), "cloth": Vector2(0.56, 0.28), "head": Vector2(0.52, 0.30), "weapon": Vector2(0.60, 0.36),
		"wing": Vector2(0.62, 0.36), "mount": Vector2(0.00, 0.40), "wheel": Vector2(0.20, 0.40), "spike": Vector2(0.44, 0.34), "sac": Vector2(0.60, 0.34)},
	"rider": {"base": Vector2(0.10, 0.26), "mount": Vector2(0.00, 0.44), "legs": Vector2(0.44, 0.28), "body": Vector2(0.44, 0.28), "torso": Vector2(0.48, 0.30),
		"arm": Vector2(0.52, 0.26), "shoulder": Vector2(0.56, 0.28), "gear": Vector2(0.60, 0.28), "cloth": Vector2(0.62, 0.28), "head": Vector2(0.62, 0.26),
		"weapon": Vector2(0.66, 0.32), "wing": Vector2(0.64, 0.34), "wheel": Vector2(0.44, 0.30), "spike": Vector2(0.56, 0.30), "sac": Vector2(0.64, 0.30)},
	"become": {"base": Vector2(0.00, 0.30), "body": Vector2(0.14, 0.82), "torso": Vector2(0.14, 0.82), "legs": Vector2(0.14, 0.80), "arm": Vector2(0.18, 0.76),
		"shoulder": Vector2(0.20, 0.76), "head": Vector2(0.24, 0.74), "gear": Vector2(0.30, 0.68), "spike": Vector2(0.24, 0.74), "weapon": Vector2(0.60, 0.38),
		"wing": Vector2(0.56, 0.44), "mount": Vector2(0.18, 0.60), "wheel": Vector2(0.18, 0.60), "cloth": Vector2(0.60, 0.34), "sac": Vector2(0.60, 0.34)},
	"unfold": {"base": Vector2(0.28, 0.20), "torso": Vector2(0.26, 0.36), "body": Vector2(0.24, 0.36), "legs": Vector2(0.36, 0.34), "wheel": Vector2(0.36, 0.34),
		"mount": Vector2(0.26, 0.40), "shoulder": Vector2(0.44, 0.30), "arm": Vector2(0.46, 0.36), "gear": Vector2(0.54, 0.34), "head": Vector2(0.60, 0.30),
		"wing": Vector2(0.52, 0.36), "weapon": Vector2(0.62, 0.38), "cloth": Vector2(0.62, 0.30), "spike": Vector2(0.52, 0.30), "sac": Vector2(0.56, 0.30)},
}

# Seconds into the full scene.
const START := 0.45  ## the transformation begins
const BUILT := 2.40  ## the last part is in place
const HIT := 2.52
const AWAY := 3.10
const FULL := 3.55
const SHORT := 0.62
const LONGER := {"become": 0.6}  ## growing into a dragon takes its time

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
var _way := ""
# The moments of this scene in seconds
var _built := BUILT
var _hit := HIT
var _away := AWAY
var _end := FULL
var _orbit := Vector2(-30, 22)  ## the camera goes around from here to there, in degrees
var _facing := 0.0  ## the direction of the audience
var _ghost: ChessPiece  ## what stood here before
var _ghost_way := Vector3.ZERO  ## from its square to the middle of the stage
var _surfaces: Array[ShaderMaterial] = []
var _shell: Array[ShaderMaterial] = []
var _rings: Array = []  ## of an evolved unit: not a part of its model
var _dressed: Array = []  ## [mesh, surface, material it had]
var _cues: Array = []  ## [time, call, runs even when skipped]
var _crowd: Array = []  ## pieces standing in front of the stage
var _daylight := {}
var _spot := SpotLight3D.new()
var _lamp := OmniLight3D.new()
var _sigil := MeshInstance3D.new()
var _pillar := MeshInstance3D.new()
var _props := StageProps.new()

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
	add_child(_props)

func _exit_tree() -> void:
	_set_daylight(0.0)

## What counts as the same transformation.
static func key(u: UnitState) -> String:
	return "%s %s %s %s" % [u.form, u.faction, u.base, u.role] if u.form in ["hero", "normal"] else u.form

## How this unit comes into being.
static func way(u: UnitState) -> String:
	if u.form in ["dragon", "megamech"]:
		return "become" if u.form == "dragon" else "unfold"
	var who := "%s %s" % [u.base, u.role]
	match u.faction:
		"Eldritch Pact":
			return "ritual" if u.base in ["Bishop", "King"] or who in CALLED else "infest"
		"Dragon Soul":
			if u.form == "hero":
				return "rider" if u.base == "Knight" else "become" if who in DRAGONS else "warrior"
			return "warrior"
		"Aether-Mech":
			return "unfold"
	return "armoury"

## The piece that is being transformed, while it is still on stage.
func old_piece() -> ChessPiece:
	return _ghost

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
	_way = way(u)
	var longer: float = LONGER.get(_way, 0.0)
	_built = BUILT + longer
	_hit = HIT + longer
	_away = AWAY + longer
	_end = FULL + longer
	_glow = GLOW[_style]
	_skipping = false
	_mid = Board.world(u.pos)
	for o in u.offsets:
		_mid += Vector3(-2 * o.x, 0, 2 * o.y) / u.offsets.size()
	_reach = [1.0, 1.0, 1.7, 1.7, 2.1][mini(u.offsets.size(), 4)]
	var to_camera := _world.camera.camera.global_position - _mid
	var ahead := 1.0 if u.side == 0 else -1.0
	_turned = PI if _full and to_camera.z * ahead < 0.0 else 0.0
	_facing = atan2(to_camera.x, to_camera.z)
	p.posing = true
	if _full:
		_keep_old()
	_switch()
	_plan(sound, color)
	if _full:
		_set_stage()
	shown.emit(u.title(), _full)
	var length := _end if _full else SHORT
	_at(0.0)
	_tween = create_tween().set_speed_scale(Session.speed)
	_tween.tween_method(_at, 0.0, length, length)
	await _tween.finished
	_clear_stage()

# --- What happens when ----------------------------------------------------

func _cue(time: float, what: Callable) -> void:
	_cues.append([time, what])

## A moment of the transformation in seconds.
func _when(p: float) -> float:
	return lerpf(START, _built, p) if _full else p * 0.5

func _plan(sound: String, color: Color) -> void:
	_cues.clear()
	var fx := _world.effects
	var at := _mid + Vector3(0, 0.15, 0)
	if _full:
		_cue(0.0, func(): Sound.play("turn", 0.7))
		_plan_way(at)
		_cue(_hit, _finish)
		_cue(_hit - 0.06, func(): Sound.play(sound))
	else:
		_cue(0.0, func(): Sound.play(sound))
		_cue(0.40, func(): fx.ring(at, _glow if _glow != Color.WHITE else color, 1.8 * _reach))
	_plan_arrivals()
	_cues.sort_custom(func(a, b): return a[0] < b[0])

## The noises and sparks that belong to the way the piece is transformed.
func _plan_way(at: Vector3) -> void:
	var fx := _world.effects
	var chest := _mid + Vector3(0, 0.9, 0)
	match _way:
		"armoury":
			_cue(0.25, func(): Sound.play("mech", 0.7))
			_cue(_when(0.02), func(): fx.burst(at, _glow, 16, 3.0, 3.0))
			for i in 3:
				_cue(_when(0.10 + 0.2 * i), func(): Sound.play("shoot", 0.55 + 0.05 * i))
		"infest":
			_cue(0.10, func(): Sound.play("infect", 0.6))
			_cue(_when(0.10), func(): Sound.play("infect", 0.75))
			_cue(_when(0.22), func(): Sound.play("hit", 0.9))
			_cue(_when(0.39), func():
				Sound.play("death", 0.8)
				Sound.play("hit", 0.7)
				_world.camera.shake(0.7)
				fx.burst(chest, _glow, 46, 6.5)
				fx.burst(chest, GORE, 40, 5.0))
			_cue(_when(0.50), func(): fx.burst(chest, GORE, 24, 5.5))
		"ritual":
			_cue(0.10, func(): Sound.play("infect", 0.45))
			_cue(_when(0.02), func(): Sound.play("roar", 0.5))
			_cue(_when(0.18), func():
				Sound.play("hit", 0.55)
				_world.camera.shake(0.4)
				fx.burst(chest, _glow, 20, 3.5))
			_cue(_when(0.40), func():
				Sound.play("death", 0.55)
				fx.ring(at, _glow, 2.2 * _reach)
				fx.burst(at, _glow, 30, 4.5, 2.0))
			_cue(_when(0.56), func(): Sound.play("spawn", 0.5))
			_cue(_when(0.70), func(): fx.burst(at, _glow, 24, 3.0, 3.0))
		"warrior":
			_cue(0.12, func(): Sound.play("roar", 1.15))
			for i in 4:
				_cue(_when(0.24 + 0.12 * i), func():
					Sound.play("spawn", 0.8 + 0.12 * i)
					fx.burst(at + Vector3(0, 0.5 * i, 0), _glow, 14, 3.0, 3.5))
			_cue(_when(0.86), func():
				Sound.play("beam", 0.8)
				fx.burst(chest, _glow, 30, 5.0))
		"rider":
			_cue(0.10, func(): Sound.play("roar", 1.0))
			_cue(_when(0.12), func(): Sound.play("move", 0.6))
			_cue(_when(0.43), func():
				Sound.play("land", 0.8)
				_world.camera.shake(0.8)
				fx.ring(at, Color("d8c9a8"), 2.6 * _reach)
				fx.burst(at, Color("d8c9a8"), 30, 4.5))
			_cue(_when(0.50), func(): Sound.play("spawn", 0.9))
		"become":
			for i in 3:
				_cue(0.12 + 0.24 * i, func():
					Sound.play("hit", 0.45)
					_world.camera.shake(0.2 + 0.1 * i))
			_cue(_when(0.30), func():
				Sound.play("spawn", 0.55)
				_world.camera.shake(0.9)
				fx.burst(chest, _glow, 50, 6.5)
				fx.ring(at, _glow, 2.6 * _reach))
			_cue(_when(0.62), func(): Sound.play("move", 0.5))
			_cue(_when(0.80), func(): Sound.play("roar", 0.75))
		"unfold":
			for i in 3:
				_cue(_when(-0.06 + 0.11 * i), func(): Sound.play("click", 0.7 + 0.1 * i))
			for i in 3:
				_cue(_when(0.29 + 0.08 * i), func(): Sound.play("block", 0.9 + 0.1 * i))
			_cue(_when(0.17), func():
				Sound.play("mech", 1.1)
				fx.burst(chest, _glow, 22, 3.5))
			_cue(_when(0.60), func(): Sound.play("mech", 0.85))

## Every kind of part makes itself heard when it arrives.
func _plan_arrivals() -> void:
	if _way == "ritual":
		return
	var groups := {}
	for m in _parts():
		var when: Vector2 = TIMES[_way][m.kind]
		var late := 0.65 if _way == "become" else 0.4
		var landed: float = when.x + when.y * (late * m.order + 1.0 - late)
		if not groups.has(m.kind):
			groups[m.kind] = []
		groups[m.kind].append([landed, m.at])
	var i := 0
	for kind in groups:
		var spots: Array = groups[kind]
		if kind in ["base", "body", "mount"]:
			continue
		spots.sort_custom(func(a, b): return a[0] < b[0])
		i += 1
		var step := maxi(1, spots.size() / 3)
		for j in range(0, spots.size(), step):
			_cue(_when(spots[j][0]), _arrive.bind(kind, spots[j][1], j == 0, i))

func _arrive(kind: String, at: Vector3, first: bool, n: int) -> void:
	var fx := _world.effects
	match _way:
		"armoury":
			fx.burst(at, Color("ffb45a"), 5, 4.6)
			if first:
				Sound.play("hit" if kind in ["weapon", "torso"] else "block", 0.75 + 0.07 * (n % 5))
				if _full:
					_world.camera.shake(0.35 if kind in ["weapon", "torso"] else 0.18)
		"infest":
			fx.burst(at, GORE if n % 2 else _glow, 8, 3.6)
			if first:
				Sound.play("infect", 0.8 + 0.09 * (n % 6))
		"unfold":
			if first:
				Sound.play("click" if n % 2 else "block", 1.0 + 0.12 * (n % 5))
				fx.burst(at, _glow, 7, 3.0)
		_:
			fx.burst(at, _glow, 7, 2.8, 2.2)
			if first:
				Sound.play("block", 1.1 + 0.08 * (n % 5))

## The parts of the new model with their places in the world.
func _parts() -> Array:
	var all := []
	for mesh: MeshInstance3D in _piece.meshes():
		for part in ModelParts.of(mesh.mesh):
			var up: float = clampf(part.at.y / _piece.height, 0.0, 1.0)
			var order: float = 0.6 * up + 0.4 * part.luck
			if _way == "become":
				order = clampf(((part.at - Vector3(0, _piece.height * 0.36, 0)) / Vector3(_reach, _piece.height * 0.6, _reach)).length() * 0.62, 0.0, 1.0)
			all.append({"kind": part.kind, "order": order, "at": mesh.global_transform * part.at, "team": part.team, "points": part.points})
	return all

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
		if not _skipping:
			cue[1].call()
	if _skipping:
		return
	if not _full:
		_build(t / 0.50)
		return
	# A dragon needs room to fly in, so the camera takes its time.
	var near := smoothstep(0.0, 1.05 if _way in ["warrior", "rider"] else 0.55, t) * (1.0 - smoothstep(_away, _end, t))
	_set_daylight(near)
	_set_lamps(t, near)
	_fade_crowd(smoothstep(0.25, 0.75, near))
	_world.camera.focus = near
	_world.camera.focus_turn = lerpf(_orbit.x, _orbit.y, smoothstep(0.0, _end, t))
	_world.ui.show_title(near)
	var p := (t - START) / (_built - START)
	_build(p)
	_take_apart(t, p)
	_props.show_at(p, t)
	_present(t, p)

## The old piece stays on stage as a model of its own.
func _keep_old() -> void:
	_ghost = ChessPiece.new()
	_ghost.posing = true
	_ghost.in_shards = _way in ["infest", "become", "unfold"]
	add_child(_ghost)
	_ghost.show_unit(_old)
	_ghost.position = _piece.position
	_ghost_way = _mid - _ghost.foot()
	_shell.clear()
	for mesh: MeshInstance3D in _ghost.meshes():
		if mesh.material_override != null:
			mesh.visible = false
			continue
		mesh.extra_cull_margin = 8.0
		for m in StageProps.dress(mesh, OLD, _glow):
			m.set_shader_parameter("way", WAYS.find(_way))
			m.set_shader_parameter("height", _ghost.height)
			_shell.append(m)
		for i in mesh.mesh.get_surface_count():
			if mesh.mesh.surface_get_material(i).resource_name.begins_with("Core"):
				(mesh.get_surface_override_material(i) as ShaderMaterial).set_shader_parameter("core", true)

## The model of the unit is replaced by the new one, with nothing of it to be seen yet.
func _switch() -> void:
	_piece.show_unit(_new, _world.state.players[_new.side].dragon_eye)
	_piece.place(_new.pos)
	_piece.pose(Vector3.ZERO, Vector3(0, _turned, 0))
	var times := PackedVector2Array()
	for kind in ModelParts.KINDS:
		times.append(TIMES[_way][kind])
	for mesh: MeshInstance3D in _piece.meshes():
		if mesh.material_override != null:
			mesh.visible = false
			_rings.append(mesh)
			continue
		mesh.extra_cull_margin = 16.0
		for i in mesh.mesh.get_surface_count():
			_dressed.append([mesh, i, mesh.get_surface_override_material(i)])
		for m in StageProps.dress(mesh, PARTS, _glow):
			m.set_shader_parameter("way", WAYS.find(_way))
			m.set_shader_parameter("times", times)
			m.set_shader_parameter("height", _piece.height)
			m.set_shader_parameter("reach", _reach)
			_surfaces.append(m)
	if _ghost != null and _way == "unfold":
		_choose_targets()

## Every panel of the old piece folds into a plate of the robot.
func _choose_targets() -> void:
	var back := Basis(Vector3.UP, -_turned if _ghost.info.side == 0 else PI - _turned)
	var plates := PackedVector3Array()
	for part in _parts():
		if part.team and not part.kind in ["base", "weapon"]:
			plates.append(back * (part.at - _mid))
	# Six petals of the crown, two doors, two halves of the foot; each takes the nearest plate.
	var spots := PackedVector3Array()
	for i in 10:
		var side := Vector3(cos(i * TAU / 6), 0, sin(i * TAU / 6)) if i < 6 else Vector3(1 if i % 2 else -1, 0, 0)
		var want := side * 0.4 * _reach + Vector3(0, _piece.height * (0.75 if i < 6 else 0.5 if i < 8 else 0.2), 0)
		var best := want
		for plate in plates:
			if best == want or plate.distance_to(want) < best.distance_to(want):
				best = plate
		spots.append(best)
	for m in _shell:
		m.set_shader_parameter("targets", spots)

## p runs from 0 to 1 while the parts come together, and on while they cool down.
func _build(p: float) -> void:
	var flight := _landing(p) if _way == "rider" else Transform3D.IDENTITY
	var swim := 1.0 - smoothstep(0.30, 0.43, p)
	for ring in _rings:
		if is_instance_valid(ring):
			ring.visible = p >= 1.0
	for m in _surfaces:
		m.set_shader_parameter("progress", maxf(p, 0.0))
		m.set_shader_parameter("flash", exp(-absf(p - 1.06) * 14.0) if _full else 0.0)
		if _way == "rider":
			m.set_shader_parameter("mount", flight)
			m.set_shader_parameter("swim", swim)

## Where the riding dragon is: down from the sky behind, in a curve, onto its square.
func _landing(p: float) -> Transform3D:
	var k := clampf(p / 0.43, 0.0, 1.0)
	k = 1.0 - pow(1.0 - k, 1.5)
	var a := Vector3(-6.0, 6.0, -13.0)
	var b := Vector3(5.5, 4.2, -8.0)
	var c := Vector3(0.0, 0.15, -3.6)
	var at := a.bezier_interpolate(b, c, Vector3.ZERO, k)
	var way_ := a.bezier_derivative(b, c, Vector3.ZERO, k)
	var level := 1.0 - smoothstep(0.75, 1.0, k)
	var yaw := atan2(way_.x, way_.z) * level
	var pitch := -atan2(way_.y, Vector2(way_.x, way_.z).length()) * level
	return Transform3D(Basis.from_euler(Vector3(pitch, yaw, -way_.x / maxf(way_.length(), 0.1) * 0.9 * level)), at)

## What happens to the old piece meanwhile.
func _take_apart(t: float, p: float) -> void:
	if _ghost == null:
		return
	var gone := p > (0.80 if _way in ["rider", "infest", "become", "warrior"] else 0.90)
	_ghost.visible = not gone
	if gone:
		return
	var wake := clampf(t / START, 0.0, 1.0)
	var tall := _ghost.height
	var line := 0.0
	var shift := _ghost_way * smoothstep(0.0, 0.9, wake)
	var turn := Vector3(0, _turned * smoothstep(0.0, 1.0, wake), 0)
	var size := Vector3.ONE
	var rattle := Vector3(sin(t * 83.0), 0, cos(t * 71.0))
	match _way:
		"armoury":  # it stands to attention while the armour closes over it from the feet up
			for step in [[0.26, 0.44, 0.42], [0.46, 0.62, 0.30], [0.80, 0.86, 0.60]]:
				line += tall * step[2] * smoothstep(step[0], step[1], p)
			shift += rattle * 0.02 * wake
		"infest":
			shift += rattle * (0.02 + 0.06 * smoothstep(0.0, 0.3, p)) * wake
			turn += Vector3(rattle.z, 0, rattle.x) * 0.07 * smoothstep(-0.05, 0.3, p)
		"ritual":  # it is lifted, held and pulled under
			var lift := smoothstep(-0.10, 0.14, p) * 0.45
			var pull := pow(clampf((p - 0.20) / 0.22, 0.0, 1.0), 2.0)
			shift += Vector3(0, lift - pull * (tall + 0.9), 0) + rattle * 0.03 * smoothstep(0.1, 0.2, p)
			turn += Vector3(sin(t * 5.0) * 0.12 * lift, pull * 5.0, cos(t * 4.0) * 0.12 * lift)
			_ghost.visible = pull < 1.0
		"warrior":
			line = (tall + 0.75) * smoothstep(0.24, 0.66, p)
			shift.y += 0.16 * smoothstep(0.0, 0.3, p)
		"rider":  # up, and into the saddle of the dragon that slides in below
			var jump := clampf((p - 0.14) / 0.29, 0.0, 1.0)
			var seat := 1.05
			shift.y += seat * smoothstep(0.0, 1.0, jump) + 1.9 * sin(jump * PI)
			shift += Basis(Vector3.UP, turn.y + (0.0 if _new.side == 0 else PI)) * Vector3(0, 0, -0.15 * jump)
			size = Vector3.ONE * lerpf(1.0, 0.72, jump)
			turn.x = 0.5 * sin(jump * TAU) * (1.0 if _new.side == 0 else -1.0)
			line = (tall + 0.75) * smoothstep(0.46, 0.74, p)
		"become":
			var beat := maxf(sin(t * 13.0), 0.0) * wake
			size = Vector3(1.0 + 0.07 * beat, 1.0 + 0.03 * beat, 1.0 + 0.07 * beat) * (1.0 + 0.12 * smoothstep(0.0, 0.3, p))
			shift += rattle * 0.05 * smoothstep(0.05, 0.3, p)
		"unfold":
			shift.y += 0.10 * wake
	_ghost.pose(shift, turn, size)
	for m in _shell:
		m.set_shader_parameter("wake", wake)
		m.set_shader_parameter("progress", p)
		m.set_shader_parameter("line", line)
		m.set_shader_parameter("thin", lerpf(1.0, 0.66, smoothstep(0.10, 0.42, p)))

## The hero lands, and turns from the audience to the enemy.
func _present(t: float, p: float) -> void:
	var up := 0.0
	if _way == "ritual":  # it climbs out of the hole the piece went down
		up = -(_piece.height + 0.5) * (1.0 - _climb(p))
	elif _new.role == "Tanker" or _new.form in ["megamech", "dragon"]:
		up = 0.45 * smoothstep(_built - 0.12, _built + 0.02, t) * (1.0 - smoothstep(_built + 0.04, _hit, t))
	var push := sin(clampf((t - _hit) / 0.30, 0.0, 1.0) * PI) * (0.16 if _new.role != "Tanker" else -0.12)
	var about := _turned * (1.0 - smoothstep(_hit + 0.30, _away + 0.20, t))
	_piece.pose(Vector3(0, up, 0), Vector3(0, about, 0), Vector3(1.0 - push * 0.5, 1.0 + push, 1.0 - push * 0.5))

func _climb(p: float) -> float:
	var k := clampf((p - 0.50) / 0.44, 0.0, 1.0)
	return clampf(k + 0.045 * sin(k * TAU * 3.0) * (1.0 - k), 0.0, 1.0)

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
	# As close as the taller of the two, and the ground it covers, allow.
	var tall := maxf(_piece.height, _ghost.height)
	cam.focus_at = _mid + Vector3(0, clampf(tall * 0.5, 0.95, 1.9), 0)
	cam.focus_zoom = maxf((tall + 1.9) * 0.049, [0.0, 0.0, 0.28, 0.28, 0.36][mini(_new.offsets.size(), 4)])
	if _way == "warrior":
		cam.focus_zoom = maxf(cam.focus_zoom, 0.215 * lerpf(1.0, _reach, 0.75))
	# Long heroes are seen from the side, everyone else from the front.
	_orbit = Vector2(-72, -34) if GameData.size_text(_new.offsets) == "1x2" else Vector2(-30, 22)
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
	_sigil.visible = _style != 1  # Eldritch ground is alive instead
	_props.set_up(_way, _mid, _facing, _reach, _piece.height)

func _set_lamps(t: float, near: float) -> void:
	_spot.light_energy = 7.0 * near
	_lamp.light_energy = 3.0 * near
	_sigil.material_override.set_shader_parameter("open", ease(clampf(t / 0.7, 0.0, 1.0), 0.35) * near)
	_sigil.material_override.set_shader_parameter("turned", t * 0.9)
	var light := (0.35 if _style in [0, 1] else 0.8) * exp(-pow((t - _hit) / 0.16, 2.0))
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
	_shell.clear()
	for ring in _rings:
		if is_instance_valid(ring):
			ring.visible = true
	_rings.clear()
	if _ghost != null:
		_ghost.queue_free()
		_ghost = null
	_props.clear()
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
