## Takes the pictures of the units and lands for the cards and panels, with the models and the
## look of the game. Needs a window:
##   godot --path . -s tools/portraits.gd -- [part of a name] [folder]
extends SceneTree

const ROOM := 900    ## pixels the picture is taken with
const SIZE := 320    ## and what is left of them
const BASES := ["Pawn", "Rook", "Knight", "Bishop", "Queen", "King"]
const ROLES := ["Supporter", "Archer", "Fighter", "Tanker"]

var _stage := SubViewport.new()
var _camera := Camera3D.new()

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var filter := args[0] if args.size() > 0 else ""
	var folder := args[1] if args.size() > 1 else "res://scr/ui/portraits"
	_build_stage()
	var taken := 0
	for job in _jobs():
		if filter != "" and not job[0].contains(filter):
			continue
		var model: Node3D = job[1].call()
		_stage.add_child(model)
		for a: AnimationPlayer in Models.players(model):
			a.play("idle")
			a.seek(0.0, true)
			a.pause()
		var picture := await _take(model, job[2])
		picture.save_png("%s/%s.png" % [folder, job[0]])
		model.free()
		taken += 1
	print("PORTRAITS ", taken)
	quit()

## [name, how to make the model, degrees it is turned]
func _jobs() -> Array:
	var all := []
	var factions: Dictionary = load("res://scripts/ui/look.gd").FACTIONS  # needs the autoloads, so not by its class name
	for f in factions:
		for b in BASES:
			for r in ROLES:
				all.append(["%s_%s_%s" % [factions[f].key, b.to_lower(), r.to_lower()], _unit.bind({"form": "hero", "faction": f, "base": b, "role": r}), -28.0])
	for b in BASES:
		all.append(["normal_" + b.to_lower(), _unit.bind({"base": b}), -28.0])
	for form in ["egg", "dragon", "dragoneye", "helling", "husk"]:
		all.append([form, _unit.bind({"form": form, "base": "King"}), -28.0])
	all.append(["megamech", _unit.bind({"form": "megamech", "base": "King"}), -28.0])
	all.append(["scrap", Models.make.bind("res://scr/model/character/special/scrap.glb"), -28.0])
	for land in ["plain", "iron", "eldritch", "eldritch2", "dragon", "aether"]:
		all.append(["tile_" + land, _tile.bind(land), 38.0])
	return all

func _unit(what: Dictionary) -> Node3D:
	var u := UnitState.new()
	for k in what:
		u.set(k, what[k])
	if u.form == "hero":
		u.offsets = GameData.shape(u.faction, u.base, u.role, 0)
	elif u.form == "dragon":
		u.offsets = GameData.dragon_shape(0)
	elif u.form == "megamech":
		u.offsets = [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]
		u.parts = ROLES.map(func(r): return {"role": r, "hp": 3, "max": 3, "trap": false})
	var p: Node3D = load("res://scripts/piece.gd").new()
	p.show_unit(u)
	return p

func _tile(land: String) -> Node3D:
	var t := Models.make("res://scr/model/environment/tile_%s.glb" % land)
	for m: MeshInstance3D in t.find_children("*", "MeshInstance3D", true, false):
		m.set_instance_shader_parameter("side_color", Color("b9b4a6"))
	return t

func _build_stage() -> void:
	_stage.size = Vector2i.ONE * ROOM
	_stage.own_world_3d = true
	_stage.transparent_bg = true
	_stage.msaa_3d = Viewport.MSAA_8X
	_stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_stage)
	_camera.fov = 16.0
	_stage.add_child(_camera)
	var e := Environment.new()
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color(0.30, 0.36, 0.50)
	sky.sky_horizon_color = Color(0.95, 0.90, 0.84)
	sky.ground_horizon_color = Color(0.55, 0.48, 0.44)
	sky.ground_bottom_color = Color(0.12, 0.10, 0.10)
	e.sky = Sky.new()
	e.sky.sky_material = sky
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.72, 0.75, 0.86)
	e.ambient_light_energy = 0.75
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 2.6
	e.ssao_enabled = true
	e.ssao_radius = 0.5
	e.ssao_intensity = 2.0
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.06
	e.adjustment_saturation = 1.12
	var world := WorldEnvironment.new()
	world.environment = e
	_stage.add_child(world)
	for l in [[Vector3(-42, -38, 0), 1.9, Color(1.0, 0.95, 0.87), true], [Vector3(-14, 62, 0), 0.65, Color(0.72, 0.82, 1.0), false], [Vector3(-34, 158, 0), 1.7, Color(0.85, 0.92, 1.0), false]]:
		var d := DirectionalLight3D.new()
		d.rotation_degrees = l[0]
		d.light_energy = l[1]
		d.light_color = l[2]
		d.shadow_enabled = l[3]
		_stage.add_child(d)

func _take(model: Node3D, turn: float) -> Image:
	var box := AABB()
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = m.global_transform * m.get_aabb()
		box = b if box.size == Vector3.ZERO else box.merge(b)
	var mid := box.get_center()
	var a := deg_to_rad(turn)
	var up := deg_to_rad(15.0)
	var way := Vector3(sin(a) * cos(up), sin(up), cos(a) * cos(up))
	_camera.position = mid + way * (box.size.length() * 0.60 / tan(deg_to_rad(8.0)))
	_camera.look_at(mid)
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var im := _stage.get_texture().get_image()
	im.convert(Image.FORMAT_RGBA8)
	var used := im.get_used_rect()
	var side := maxi(used.size.x, used.size.y) + 16
	var out := Image.create(side, side, false, Image.FORMAT_RGBA8)
	out.blit_rect(im, used, (Vector2i.ONE * side - used.size) / 2)
	out.resize(SIZE, SIZE, Image.INTERPOLATE_LANCZOS)
	return out
