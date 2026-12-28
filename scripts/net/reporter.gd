class_name Reporter
extends Node

const PLACE := "res://data/reports.json"
const FOLDER := "user://reports"
const REST := 3.0
const PAUSE := 60.0
const LONGEST_PAUSE := 900.0
const PATIENCE := 12.0
const KEPT := 1000
const WHOLE := ".json"
const PART := ".part"

var folder := FOLDER
var enabled := func() -> bool: return Session.file != "" and Session.reports and address() != ""
var make_line := func() -> RefCounted: return SocketLine.new(address())

var _waiting := {}
var _running := ""
var _sending := ""
var _line: RefCounted
var _silence := 0.0
var _rest := REST
var _pause := PAUSE
var _looked := false

static func address() -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--reports="):
			return a.trim_prefix("--reports=")
	return JSON.parse_string(FileAccess.get_file_as_string(PLACE)).server if FileAccess.file_exists(PLACE) else ""

func save(report: Dictionary) -> bool:
	if not enabled.call():
		return false
	DirAccess.make_dir_recursive_absolute(folder)
	var part := folder.path_join(report.id + PART)
	var f := FileAccess.open(part, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(report))
	f.close()
	_running = report.id
	return DirAccess.rename_absolute(part, _file(report.id)) == OK

func hold(report: Dictionary) -> void:
	if save(report):
		_waiting[report.id] = true

func finish() -> void:
	_running = ""

func _process(delta: float) -> void:
	step(delta)

func step(delta: float) -> void:
	if _line == null:
		_rest -= delta
		if _rest <= 0.0 and enabled.call():
			_look_for_old_ones()
			if not _waiting.is_empty():
				_line = make_line.call()
				_silence = 0.0
		return
	_silence += delta
	for m in _line.poll():
		if m.get("id") == _sending and _sending != "":
			if m.get("why") == Archive.FULL:
				_failed()
			else:
				_answered()
		if _line == null:
			return
	if _line.is_dead() or _silence > PATIENCE:
		_failed()
	elif _line.is_open() and _sending == "":
		_send_next()

func _send_next() -> void:
	while not _waiting.is_empty():
		var id: String = _waiting.keys()[0]
		_waiting.erase(id)
		var report: Variant = JSON.parse_string(FileAccess.get_file_as_string(_file(id)))
		if report is Dictionary:
			_sending = id
			_silence = 0.0
			_line.send({"t": "report", "id": id, "data": Archive.packed(report)})
			return
		DirAccess.remove_absolute(_file(id))
	_hang_up()

func _answered() -> void:
	if _sending != _running and not _waiting.has(_sending):
		DirAccess.remove_absolute(_file(_sending))
	_sending = ""
	_pause = PAUSE
	if _waiting.is_empty():
		_hang_up()

func _failed() -> void:
	if _sending != "":
		_waiting[_sending] = true
	_sending = ""
	_hang_up()
	_rest = _pause
	_pause = minf(_pause * 2.0, LONGEST_PAUSE)

func _hang_up() -> void:
	_line.close()
	_line = null

func _look_for_old_ones() -> void:
	if _looked:
		return
	_looked = true
	if not DirAccess.dir_exists_absolute(folder):
		return
	_rescue_parts()
	var names := Array(DirAccess.get_files_at(folder)).filter(func(n): return n.ends_with(WHOLE))
	names.sort_custom(func(a, b): return FileAccess.get_modified_time(folder.path_join(a)) > FileAccess.get_modified_time(folder.path_join(b)))
	for i in names.size():
		if i < KEPT:
			_waiting[names[i].get_basename()] = true
		else:
			DirAccess.remove_absolute(folder.path_join(names[i]))

func _rescue_parts() -> void:
	for n in DirAccess.get_files_at(folder):
		if n.ends_with(PART) and n.get_basename() != _running:
			var part := folder.path_join(n)
			var file := _file(n.get_basename())
			if not FileAccess.file_exists(file) and JSON.parse_string(FileAccess.get_file_as_string(part)) is Dictionary:
				DirAccess.rename_absolute(part, file)
			else:
				DirAccess.remove_absolute(part)

func _file(id: String) -> String:
	return folder.path_join(id + WHOLE)
