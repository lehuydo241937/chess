## Reads what the Blender scripts stored about the parts of a model: where each part is,
## what it is, and the joint it turns around. The transformation scene needs this.
class_name ModelParts

## In the order of KINDS in tools/blender/kit.py.
const KINDS := ["base", "body", "legs", "torso", "shoulder", "arm", "head", "gear", "weapon", "mount", "wheel", "wing", "cloth", "spike", "sac"]

static var _known := {}

## [{at, luck, joint, kind, points, team}], one for every part or group that moves as one.
## `points` says how much of the model it is; `team` that it is painted in the side's colour.
static func of(mesh: Mesh) -> Array:
	if not _known.has(mesh):
		_known[mesh] = _read(mesh)
	return _known[mesh]

static func _read(mesh: Mesh) -> Array:
	var found := {}
	for i in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(i)
		if a[Mesh.ARRAY_TEX_UV] == null or a[Mesh.ARRAY_TEX_UV2] == null or a[Mesh.ARRAY_CUSTOM0] == null:
			return []
		var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
		var uv2: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
		var more: PackedFloat32Array = a[Mesh.ARRAY_CUSTOM0]
		var mat := mesh.surface_get_material(i)
		var team := mat != null and mat.resource_name.begins_with("Team")
		for j in uv.size():
			var id := Vector3i(roundi(uv2[j].y * 4096.0), roundi(uv[j].x * 64.0), roundi(uv[j].y * 64.0))
			if not found.has(id):
				found[id] = {"at": Vector3(uv[j].x, uv[j].y, uv2[j].x), "luck": uv2[j].y, "joint": Vector3(more[j * 4], more[j * 4 + 1], more[j * 4 + 2]),
					"kind": KINDS[clampi(roundi(more[j * 4 + 3]), 0, KINDS.size() - 1)], "points": 0, "team": false}
			found[id].points += 1
			found[id].team = found[id].team or team
	return found.values()
