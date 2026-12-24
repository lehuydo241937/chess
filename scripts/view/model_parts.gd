## Reads what the Blender scripts stored about the parts of a model: where each part is,
## what it is, and the joint it turns around. The transformation scene needs this.
class_name ModelParts

## In the order of KINDS in tools/blender/kit.py. The one after the last is the inside of a
## shard, which belongs to the part around it.
const KINDS := ["base", "body", "legs", "torso", "shoulder", "arm", "head", "gear", "weapon", "mount", "wheel", "wing", "cloth", "spike", "sac"]

## [{at, luck, joint, kind, points}], one for every part or group that moves as one.
## `points` says how much of the model it is.
static func of(mesh: Mesh) -> Array:
	if not mesh.has_meta("parts"):
		mesh.set_meta("parts", _read(mesh))
	return mesh.get_meta("parts")

static func _read(mesh: Mesh) -> Array:
	var found := {}
	for i in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(i)
		if a[Mesh.ARRAY_TEX_UV2] == null or a[Mesh.ARRAY_CUSTOM0] == null or a[Mesh.ARRAY_CUSTOM1] == null:
			return []
		var here: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
		var more: PackedFloat32Array = a[Mesh.ARRAY_CUSTOM0]
		var last: PackedFloat32Array = a[Mesh.ARRAY_CUSTOM1]
		var part := {}
		var luck := -1.0
		var x := 0.0
		for j in here.size():
			# Neighbours mostly belong to the same part.
			if more[j * 4 + 1] != luck or here[j].x != x:
				luck = more[j * 4 + 1]
				x = here[j].x
				var id := Vector3i(roundi(luck * 4096.0), roundi(x * 64.0), roundi(here[j].y * 64.0))
				if not found.has(id):
					var kind := roundi(last[j * 2 + 1])
					found[id] = {"at": Vector3(x, here[j].y, more[j * 4]), "luck": luck, "joint": Vector3(more[j * 4 + 2], more[j * 4 + 3], last[j * 2]),
						"kind": KINDS[kind] if kind < KINDS.size() else "body", "points": 0}
				part = found[id]
			part.points += 1
	return found.values()
