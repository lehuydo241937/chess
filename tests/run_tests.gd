extends SceneTree

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	root.get_node("Session").file = ""
	var filter := ""
	var args := OS.get_cmdline_user_args()
	if args.size() > 0 and args[0] != "mandatory":
		filter = args[0]
	var passed := 0
	var failed := 0
	var must := Notes.mandatory() if args.has("mandatory") else []
	for t in must:
		if String(t[0]).contains(filter) and not Notes.has_test(t):
			failed += 1
			print("FAIL mandatory test is missing: ", t)
	for file in DirAccess.get_files_at("res://tests"):
		if not (file.begins_with("test_") and file.ends_with(".gd")) or not file.contains(filter):
			continue
		var script: GDScript = load("res://tests/" + file)
		for m in script.get_script_method_list():
			if not m.name.begins_with("test_") or args.has("mandatory") and not ([file, m.name] in must or [file, ""] in must):
				continue
			var t = script.new()
			await t.call(m.name)
			if t.failures.is_empty() and t.checks > 0:
				passed += 1
			else:
				failed += 1
				print("FAIL ", file, " ", m.name)
				for f in t.failures:
					print("     ", f)
				if t.checks == 0:
					print("     made no checks (it probably crashed)")
	print("RESULT %s passed=%d failed=%d" % [filter if filter != "" else "all", passed, failed])
	quit(1 if failed > 0 or passed == 0 else 0)
