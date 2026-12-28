class_name Models

const LOOK := preload("res://scr/shader/piece.gdshader")
const AT_ONCE := 2
const MAPS := ["albedo", "normal", "orm"]
const STRIKE := 0.34
const CAST := 0.45

static var _scenes := {}
static var _looks := {}
static var _queue: Array = []
static var _coming: Array = []
static var _wanted := {}
static var _held := {}

const DIR := "res://scr/model/character/"
const COMMON := ["normal", "shards", "props"]
const SPECIAL := {
	"Eldritch Pact": ["infection", "helling", "husk"],
	"Dragon Soul": ["egg", "dragon", "dragoneye", "dragon_wings"],
	"Aether-Mech": ["mech_core", "mech_tanker", "mech_fighter", "mech_archer", "mech_supporter", "scrap"],
}

static func make(path: String) -> Node3D:
	if not _scenes.has(path):
		var scene: PackedScene = _load(path)
		var first := scene.instantiate()
		for m: MeshInstance3D in first.find_children("*", "MeshInstance3D", true, false):
			m.mesh.surface_set_material(0, _look(path))
		first.free()
		_scenes[path] = scene
	return _scenes[path].instantiate()

static func _load(file: String) -> Resource:
	if _held.has(file):
		return _held[file]
	return ResourceLoader.load(file, "", ResourceLoader.CACHE_MODE_IGNORE if file in _coming else ResourceLoader.CACHE_MODE_REUSE)

static func _look(path: String) -> ShaderMaterial:
	var base := path.get_basename().replace("/shards/", "/normal/")
	if not _looks.has(base):
		var m := ShaderMaterial.new()
		m.shader = LOOK
		for map in MAPS:
			m.set_shader_parameter(map + "_map", _load("%s_%s.webp" % [base, map]))
		_looks[base] = m
	return _looks[base]

static func prepare(factions: Array) -> void:
	_wanted.clear()
	for f in factions:
		for base in GameData.pieces[f]:
			for role in GameData.pieces[f][base]:
				_wanted[GameData.hero(f, base, role).model] = true
		for s in SPECIAL.get(f, []):
			_wanted[DIR + "special/%s.glb" % s] = true
	for path: String in _scenes.keys():
		if not _wanted.has(path) and path.begins_with(DIR) and not path.get_slice("/", 5) in COMMON:
			_scenes.erase(path)
			_looks.erase(path.get_basename())
	_queue.clear()
	for path: String in _wanted:
		if not _scenes.has(path) and not path in _coming:
			for file in MAPS.map(func(map): return "%s_%s.webp" % [path.get_basename(), map]) + [path]:
				_queue.append(file)
	poll()

static func is_loading() -> bool:
	return not (_coming.is_empty() and _queue.is_empty())

static func has(path: String) -> bool:
	return _scenes.has(path)

static func poll() -> void:
	while not _coming.is_empty() and ResourceLoader.load_threaded_get_status(_coming[0]) != ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		var file: String = _coming.pop_front()
		_held[file] = ResourceLoader.load_threaded_get(file)
		if file.ends_with(".glb"):
			if _wanted.has(file):
				make(file).free()
			_held.clear()
			break
	while _coming.size() < AT_ONCE and not _queue.is_empty():
		var file: String = _queue.pop_front()
		if ResourceLoader.load_threaded_request(file) == OK:
			_coming.append(file)

static func players(n: Node) -> Array:
	return n.find_children("*", "AnimationPlayer", true, false)

static func breathe(n: Node, phase := 0.0) -> void:
	for a: AnimationPlayer in players(n):
		a.play("idle", 0.25)
		a.seek(phase * a.current_animation_length, true)
