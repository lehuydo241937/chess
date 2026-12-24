## Headless test runner.
## godot --headless --path . -s tests/run_tests.gd -- [file_name_filter]
extends SceneTree

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	root.get_node("Session").file = ""  # the save belongs to the player
	var filter := ""
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		filter = args[0]
	var passed := 0
	var failed := 0
	for file in DirAccess.get_files_at("res://tests"):
		if not (file.begins_with("test_") and file.ends_with(".gd")) or (filter != "" and not file.contains(filter)):
			continue
		var script: GDScript = load("res://tests/" + file)
		for m in script.get_script_method_list():
			if not m.name.begins_with("test_"):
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
