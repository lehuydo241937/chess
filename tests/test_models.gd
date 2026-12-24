extends ViewCase
## Checks the exported models themselves: size, pictures, moves and the data the
## transformation scene needs to take a model apart.

const DIR := "res://scr/model/character/"
const SPECIAL := ["egg", "dragon", "dragoneye", "mech_core", "mech_tanker", "mech_fighter", "mech_archer", "mech_supporter", "helling", "husk"]

func _heroes() -> Array:
	var all := []
	for f in Look.FACTIONS:
		for b in ["Pawn", "Rook", "Knight", "Bishop", "Queen", "King"]:
			for r in ["Supporter", "Archer", "Fighter", "Tanker"]:
				all.append([f, b, r])
	return all

func _meshes(file: String) -> Array:
	var m: Node3D = load(file).instantiate()
	var found := []
	for mesh: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		found.append(mesh.mesh)
	m.free()
	return found

func _box(file: String) -> AABB:
	var box: AABB = _meshes(file)[0].get_aabb()
	for m: Mesh in _meshes(file):
		box = box.merge(m.get_aabb())
	return box

func test_every_hero_fills_its_squares_and_no_more() -> void:
	for h in _heroes():
		var shape := GameData.shape(h[0], h[1], h[2], 0)
		var size := Vector2.ONE
		for o in shape:
			size = size.max(Vector2(absi(o.x) + 1, absi(o.y) + 1))
		var file: String = GameData.hero(h[0], h[1], h[2]).model
		var box := _box(file)
		for axis in [["wide", box.position.x, box.end.x, size.x], ["long", box.position.z, box.end.z, size.y]]:
			var half := maxf(-axis[1], axis[2])
			yes(half <= axis[3] + 0.36, "%s is %.2f too %s" % [file.trim_prefix(DIR), half - axis[3], axis[0]])
			yes(axis[2] - axis[1] >= axis[3] * 1.18, "%s: only %.2f of %d %s" % [file.trim_prefix(DIR), axis[2] - axis[1], axis[3] * 2, axis[0]])
		yes(absf(box.position.y) < 0.03, "%s stands on the floor, not at %.2f" % [file.trim_prefix(DIR), box.position.y])

func test_every_model_can_be_taken_apart() -> void:
	var files := _heroes().map(func(h): return GameData.hero(h[0], h[1], h[2]).model)
	files.append_array(SPECIAL.map(func(n): return DIR + "special/%s.glb" % n))
	for file: String in files:
		var box := _box(file).grow(0.12)
		var parts := {}
		for m: Mesh in _meshes(file):
			for i in m.get_surface_count():
				var a := m.surface_get_arrays(i)
				if a[Mesh.ARRAY_TEX_UV2] == null or a[Mesh.ARRAY_CUSTOM0] == null:
					parts.clear()
					break
				var here: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
				var more: PackedFloat32Array = a[Mesh.ARRAY_CUSTOM0]
				for j in here.size():
					parts[Vector3(snappedf(here[j].x, 0.01), snappedf(here[j].y, 0.01), snappedf(more[j * 4], 0.01))] = more[j * 4 + 1]
		yes(parts.size() >= 8, "%s has %d parts" % [file.trim_prefix(DIR), parts.size()])
		for at in parts:
			if not box.has_point(at) or parts[at] < -0.01 or parts[at] > 1.01:
				yes(false, "%s: a part centred on %s, luck %.2f, is outside %s" % [file.trim_prefix(DIR), at, parts[at], box])
				break

const CHESS := ["pawn", "rook", "knight", "bishop", "queen", "king"]
const ALIVE := ["special/egg", "special/dragon", "special/dragoneye", "special/dragon_wings", "special/mech_core", "special/mech_tanker", "special/mech_fighter",
	"special/mech_archer", "special/mech_supporter", "special/helling", "special/husk", "special/infection"]
const LAND := ["tile_plain", "tile_iron", "tile_eldritch", "tile_eldritch2", "tile_dragon", "tile_aether", "island_full"]
const MARKS := ["mark_iron", "mark_eldritch", "mark_dragon", "mark_aether"]

## Everything that stands on the board and breathes.
func _living() -> Array:
	var files := _heroes().map(func(h): return GameData.hero(h[0], h[1], h[2]).model)
	files.append_array(CHESS.map(func(n): return DIR + "normal/%s.glb" % n))
	files.append_array(ALIVE.map(func(n): return DIR + n + ".glb"))
	files.append_array(MARKS.map(func(n): return Board.DIR + n + ".glb"))
	return files

func test_every_model_wears_its_own_pictures() -> void:
	var files := _living()
	files.append_array(LAND.map(func(n): return Board.DIR + n + ".glb"))
	files.append_array([DIR + "special/scrap.glb", DIR + "props/serpent.glb", DIR + "props/tentacle.glb", DIR + "props/stones.glb"])
	for file: String in files:
		var m := Models.make(file)
		var meshes := m.find_children("*", "MeshInstance3D", true, false)
		eq(meshes.size(), 1, file + " is one mesh")
		var mat := (meshes[0] as MeshInstance3D).get_active_material(0) as ShaderMaterial
		yes(mat != null and mat.shader == Models.LOOK, file + " has the look of the game")
		for map in Models.MAPS:
			var t: Texture2D = null if mat == null else mat.get_shader_parameter(map + "_map")
			yes(t != null and t.resource_path == "%s_%s.webp" % [file.get_basename(), map] and t.get_width() >= 1024, "%s: its %s" % [file, map])
		m.free()

func test_shards_look_like_the_piece_they_were() -> void:
	for n in CHESS:
		var whole := Models.make(DIR + "normal/%s.glb" % n)
		var shards := Models.make(DIR + "shards/%s.glb" % n)
		var look := func(m: Node3D) -> Material: return (m.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).get_active_material(0)
		yes(look.call(whole) != null, n + " has a look")
		eq(look.call(shards), look.call(whole), n)
		whole.free()
		shards.free()

func test_pictures_are_made_for_the_graphics_card() -> void:
	for file: String in _living():
		for map in Models.MAPS:
			var c := ConfigFile.new()
			var path := "%s_%s.webp" % [file.get_basename(), map]
			eq(c.load(path + ".import"), OK, path)
			eq(c.get_value("params", "compress/mode"), 2, path + " stays compressed")
			eq(c.get_value("params", "mipmaps/generate"), true, path + " has smaller versions")
			eq(c.get_value("params", "compress/normal_map"), 1 if map == "normal" else 0, path + ": normal map")

func test_a_match_gets_its_heroes_ready_beforehand() -> void:
	Models.prepare(["Iron Sovereignty", "Dragon Soul"])
	var from := Time.get_ticks_msec()
	while Models.is_loading() and Time.get_ticks_msec() - from < 60000:
		Models.poll()
		await tree().process_frame
	no(Models.is_loading(), "everything has come")
	for h in _heroes():
		var file: String = GameData.hero(h[0], h[1], h[2]).model
		eq(Models.has(file), h[0] in ["Iron Sovereignty", "Dragon Soul"], file.trim_prefix(DIR))
	Models.prepare(["Iron Sovereignty", "Aether-Mech"])
	yes(Models.has(DIR + "iron/pawn_archer.glb"), "what is needed again stays")
	no(Models.has(DIR + "dragon/pawn_archer.glb"), "the others make room")
	Models.prepare([])

func test_a_hero_can_come_on_stage_while_the_others_still_load() -> void:
	Models.prepare([])
	for i in 6:  # a race: once is not enough
		Models.prepare(["Iron Sovereignty", "Eldritch Pact"])
		for role in ["supporter", "archer", "fighter"]:
			var from := Time.get_ticks_msec()
			var n := Models.make(DIR + "iron/bishop_%s.glb" % role)
			yes(n.find_children("*", "MeshInstance3D", true, false).size() == 1, role)
			yes(Time.get_ticks_msec() - from < 3000, "%s is there at once" % role)
			n.free()
		Models.prepare([])

func test_loading_leaves_the_workers_of_the_engine_free() -> void:
	# With a hundred files at once every worker is taken, and the first new effect on screen
	# waits for one forever.
	Models.prepare([])
	Models.prepare(["Iron Sovereignty", "Eldritch Pact"])
	var most := 0
	while Models.is_loading():
		most = maxi(most, Models._coming.size())
		Models.poll()
		await tree().process_frame
	yes(most <= 2, "%d files at once" % most)
	Models.prepare([])

func test_changing_the_factions_does_not_wait_for_the_old_ones() -> void:
	Models.prepare([])
	Models.prepare(["Iron Sovereignty", "Eldritch Pact"])
	var from := Time.get_ticks_msec()
	Models.prepare(["Dragon Soul"])
	var took := Time.get_ticks_msec() - from
	yes(took < 100, "took %d ms" % took)
	while Models.is_loading() and Time.get_ticks_msec() - from < 60000:
		Models.poll()
		await tree().process_frame
	yes(Models.has(DIR + "dragon/king_archer.glb"), "the new ones come")
	no(Models.has(DIR + "iron/king_archer.glb"), "the old ones are let go")
	Models.prepare([])

func test_every_model_stands_strikes_and_casts() -> void:
	for file: String in _living():
		var m := Models.make(file)
		var name := file.get_file()
		var players := Models.players(m)
		eq(players.size(), 1, name + " can move")
		if players.size() == 1:
			var a: AnimationPlayer = players[0]
			for what in ["idle", "attack", "skill"]:
				yes(a.has_animation(what), "%s: %s" % [name, what])
				if not a.has_animation(what):
					continue
				var move := a.get_animation(what)
				eq(move.loop_mode, Animation.LOOP_LINEAR if what == "idle" else Animation.LOOP_NONE, "%s: %s repeats" % [name, what])
				yes(move.get_track_count() > 0, "%s: %s moves something" % [name, what])
				yes(move.length >= {"idle": 2.0, "attack": Models.STRIKE + 0.2, "skill": Models.CAST + 0.2}[what], "%s: %s is %.2f long" % [name, what, move.length])
		m.free()

## What the parts of a hero are, as {kind: how many}.
func _kinds(file: String) -> Dictionary:
	var n := {}
	for m: Mesh in _meshes(file):
		for part in ModelParts.of(m):
			n[part.kind] = n.get(part.kind, 0) + 1
	return n

func test_every_part_knows_what_it_is() -> void:
	var files := _heroes().map(func(h): return GameData.hero(h[0], h[1], h[2]).model)
	files.append_array(SPECIAL.map(func(n): return DIR + "special/%s.glb" % n))
	for file: String in files:
		var box := _box(file).grow(0.4)
		var name := file.trim_prefix(DIR)
		for m: Mesh in _meshes(file):
			var parts := ModelParts.of(m)
			yes(not parts.is_empty(), name + " has parts with a kind and a joint")
			for part in parts:
				if not part.kind in ModelParts.KINDS or not box.has_point(part.joint):
					yes(false, "%s: %s with its joint at %s" % [name, part.kind, part.joint])
					break
		if name.begins_with("special/mech") or name in ["special/helling.glb", "special/husk.glb"]:
			continue
		yes(_kinds(file).has("base"), name + " has a base")

func test_warriors_carry_what_their_scene_puts_on() -> void:
	for f in [Look.FACTIONS.keys()[0], "Dragon Soul"]:
		for b in ["Pawn", "Bishop", "Queen", "King", "Knight"]:
			for r in ["Supporter", "Archer", "Fighter", "Tanker"]:
				var file: String = GameData.hero(f, b, r).model
				var n := _kinds(file)
				for kind in ["head", "torso", "shoulder", "arm", "weapon"]:
					# The sages of the dragons wear robes, and some throw nothing but fire.
					var instead: String = {"torso": "cloth", "weapon": "sac"}.get(kind, "")
					yes(n.has(kind) or (f == "Dragon Soul" and n.has(instead)), "%s has a %s: %s" % [file.trim_prefix(DIR), kind, n])
	for r in ["Supporter", "Archer", "Fighter", "Tanker"]:
		var points := {}
		for m: Mesh in _meshes(GameData.hero("Dragon Soul", "Knight", r).model):
			for part in ModelParts.of(m):
				points[part.kind] = points.get(part.kind, 0) + part.points
		yes(points.get("mount", 0) > 12000, "%s: the dragon can come flying on its own: %s" % [r, points])
		no(points.has("wing"), r + ": with its wings")
	for file in ["dragon/queen_archer.glb", "special/dragon.glb"]:
		yes(_kinds(DIR + file).has("wing"), file + " has wings")

func test_the_chess_set_can_be_broken_and_folded() -> void:
	for b in ["pawn", "rook", "knight", "bishop", "queen", "king"]:
		var whole := _box(DIR + "normal/%s.glb" % b)
		var shards := _box(DIR + "shards/%s.glb" % b)
		yes(whole.position.distance_to(shards.position) < 0.03 and whole.end.distance_to(shards.end) < 0.03, "%s: shards make up the piece, %s and %s" % [b, whole, shards])
		var n := 0
		for m: Mesh in _meshes(DIR + "shards/%s.glb" % b):
			n += ModelParts.of(m).size()
		yes(n >= 30 and n <= 120, "%s breaks into %d shards" % [b, n])
