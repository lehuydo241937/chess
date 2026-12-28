class_name Archive
extends RefCounted

const FULL := "full"
const LARGEST := 1 << 21
const LONGEST := 200
const MOST := 4000
const ACTION := {"t": "", "id": 0, "to": [0], "skill": "", "card": "", "section": ""}
const PIECE := {"piece": "", "name": "", "at": "", "squares": [""], "hp": 0, "max_hp": 0, "shield": 0, "scales": 0, "infection": 0, "items": [""]}
const MOVE := {"turn": 0, "side": "", "kind": "", "piece": "", "from": "", "to": "", "card": "", "ability": "", "text": "", "results": [""], "do": ACTION}
const SHAPE := {
	"format": 0, "id": "", "game": "", "rules": "", "build": "", "mode": "", "level": "", "turn_time": 0, "seed": 0, "started": 0, "seconds": 0, "turns": 0, "undos": 0,
	"sides": [{"color": "", "faction": "", "deck": "", "by": ""}],
	"result": {"finished": false, "winner": "", "how": ""},
	"moves": [MOVE], "pieces": {"White": [PIECE], "Black": [PIECE]},
}

var room := 1 << 30
var per_hour := 1000
var count := 0
var _folder := ""
var _hour := 0
var _new := 0

func _init(folder: String) -> void:
	_folder = folder
	DirAccess.make_dir_recursive_absolute(folder)
	for f in DirAccess.get_files_at(folder):
		if f.ends_with(".json"):
			count += 1
			room -= FileAccess.get_size(folder.path_join(f))

static func packed(report: Dictionary) -> PackedByteArray:
	return JSON.stringify(report).to_utf8_buffer().compress(FileAccess.COMPRESSION_DEFLATE)

static func unpacked(data: PackedByteArray) -> Variant:
	var text := data.decompress_dynamic(LARGEST, FileAccess.COMPRESSION_DEFLATE) if data.size() > 8 else PackedByteArray()
	var json := JSON.new()
	return json.data if not text.is_empty() and json.parse(text.get_string_from_utf8()) == OK else null

static func fit(value: Variant, shape: Variant) -> Variant:
	if shape is Dictionary:
		var out := {}
		for key in shape:
			if value is Dictionary and value.has(key):
				out[key] = fit(value[key], shape[key])
		return out
	if shape is Array:
		return value.slice(0, MOST).map(func(v): return fit(v, shape[0])) if value is Array else []
	if shape is String:
		return value.left(LONGEST) if value is String else ""
	if shape is bool:
		return value if value is bool else false
	return int(value) if (value is float or value is int) and absf(value) < 1e15 else 0

func answer(m: Dictionary) -> Dictionary:
	var id: Variant = m.get("id")
	var no := {"t": "no", "why": "report", "id": id if id is String else ""}
	if not id is String or not _is_id(id) or not m.get("data") is PackedByteArray:
		return no
	var raw: Variant = unpacked(m.data)
	if not raw is Dictionary or raw.get("id") != id or raw.get("mode") == "online":
		return no
	return {"t": "got", "id": id} if keep(fit(raw, SHAPE)) else no.merged({"why": FULL}, true)

func keep(report: Dictionary) -> bool:
	var file := _folder.path_join(report.id + ".json")
	var before := FileAccess.get_size(file) if FileAccess.file_exists(file) else -1
	var text := JSON.stringify(report.merged({"received": int(Time.get_unix_time_from_system())}))
	if text.length() > room or before < 0 and not _may_come():
		return false
	var f := FileAccess.open(file, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(text)
	f.close()
	room -= text.length() - maxi(before, 0)
	count += int(before < 0)
	return true

func _may_come() -> bool:
	var hour := int(Time.get_unix_time_from_system()) / 3600
	if hour != _hour:
		_hour = hour
		_new = 0
	_new += 1
	return _new <= per_hour

static func _is_id(id: String) -> bool:
	return id.length() == 32 and id.is_valid_hex_number() and id == id.to_lower()
