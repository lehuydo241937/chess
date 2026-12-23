extends ViewCase
## Checks the exported models themselves: size, baked shading and the data the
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
				if a[Mesh.ARRAY_TEX_UV] == null or a[Mesh.ARRAY_TEX_UV2] == null:
					parts.clear()
					break
				for j in a[Mesh.ARRAY_TEX_UV].size():
					var uv: Vector2 = a[Mesh.ARRAY_TEX_UV][j]
					var uv2: Vector2 = a[Mesh.ARRAY_TEX_UV2][j]
					parts[Vector3(snappedf(uv.x, 0.01), snappedf(uv.y, 0.01), snappedf(uv2.x, 0.01))] = uv2.y
		yes(parts.size() >= 8, "%s has %d parts" % [file.trim_prefix(DIR), parts.size()])
		for at in parts:
			if not box.has_point(at) or parts[at] < -0.01 or parts[at] > 1.01:
				yes(false, "%s: a part centred on %s, luck %.2f, is outside %s" % [file.trim_prefix(DIR), at, parts[at], box])
				break

func test_baked_shading_reaches_the_screen() -> void:
	for side in 2:
		yes(ChessPiece._team(side).vertex_color_use_as_albedo, "team colour of side %d" % side)
	for file in ["iron/rook_fighter.glb", "eldritch/queen_tanker.glb", "dragon/rook_supporter.glb", "aether/king_archer.glb", "normal/knight.glb"]:
		for m: Mesh in _meshes(DIR + file):
			for i in m.get_surface_count():
				var a := m.surface_get_arrays(i)
				yes(a[Mesh.ARRAY_COLOR] != null, "%s surface %d has colours" % [file, i])
				yes(m.surface_get_material(i).vertex_color_use_as_albedo, "%s: %s shows them" % [file, m.surface_get_material(i).resource_name])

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
					yes(n.has(kind), "%s has a %s: %s" % [file.trim_prefix(DIR), kind, n])
	for r in ["Supporter", "Archer", "Fighter", "Tanker"]:
		eq(_kinds(GameData.hero("Dragon Soul", "Knight", r).model).get("mount", 0), 1, r + ": the riding dragon is one piece")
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
