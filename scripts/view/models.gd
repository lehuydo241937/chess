## Loads the models of the game, puts their pictures on and finds what makes them move.
## tools/blender/build.py makes each of them as <name>.glb (mesh, skeleton and the moves idle,
## attack and skill) with three pictures beside it, see scr/shader/surface.gdshaderinc.
class_name Models

const LOOK := preload("res://scr/shader/piece.gdshader")
## Files loaded at once. Every one takes a worker of the engine, and when all of them are
## taken the game freezes as soon as it has a shader to compile.
const AT_ONCE := 2
const MAPS := ["albedo", "normal", "orm"]
## Seconds into the moves "attack" and "skill" until the weapon lands and the spell leaves the
## hand. The same numbers are in tools/blender/rig.py.
const STRIKE := 0.34
const CAST := 0.45

static var _scenes := {}  ## path -> PackedScene whose mesh wears its look
static var _looks := {}   ## path of the pictures -> ShaderMaterial
static var _queue: Array = []   ## files that are still to be loaded
static var _coming: Array = []  ## the ones that are being loaded in the background
static var _wanted := {}  ## files of the models this match needs
static var _held := {}  ## the ones that have arrived: nothing else keeps them yet

const DIR := "res://scr/model/character/"
const COMMON := ["normal", "shards", "props"]  ## folders that every match needs
## What a faction can bring into a match besides its heroes.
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

## What is still on its way in the background is loaded a second time. Waiting for it would
## freeze the game: the background needs this thread to hand pictures to the graphics card.
static func _load(file: String) -> Resource:
	if _held.has(file):
		return _held[file]
	return ResourceLoader.load(file, "", ResourceLoader.CACHE_MODE_IGNORE if file in _coming else ResourceLoader.CACHE_MODE_REUSE)

## Shards have the pictures of the piece they were cut from.
static func _look(path: String) -> ShaderMaterial:
	var base := path.get_basename().replace("/shards/", "/normal/")
	if not _looks.has(base):
		var m := ShaderMaterial.new()
		m.shader = LOOK
		for map in MAPS:
			m.set_shader_parameter(map + "_map", _load("%s_%s.webp" % [base, map]))
		_looks[base] = m
	return _looks[base]

## Starts to load what a match between these factions can show, and lets go of the others.
## Call poll() every frame until is_loading() says no; make() works at any time.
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

## Takes in what has arrived, one model at a time, and sends for more.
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

## Lets a model breathe, starting at `phase` (0 to 1) of its idle move.
static func breathe(n: Node, phase := 0.0) -> void:
	for a: AnimationPlayer in players(n):
		a.play("idle", 0.25)
		a.seek(phase * a.current_animation_length, true)
