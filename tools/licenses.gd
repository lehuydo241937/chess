## Writes the licences that have to go with the finished game: recordings, fonts, engine.
## godot --headless --path . -s tools/licenses.gd -- build/itch/LICENSES.txt
extends SceneTree
func _initialize() -> void:
	var out := "CHESS WAR\n\nInstrument recordings: Versilian Community Sample Library, CC0 1.0, https://github.com/sgossner/VCSL\n\n"
	for f in ["Cinzel", "AlegreyaSans"]:
		out += "%s\nFONT: %s\n\n%s\n\n" % ["=".repeat(70), f, FileAccess.get_file_as_string("res://scr/ui/fonts/%s-OFL.txt" % f)]
	out += "%s\nMADE WITH GODOT ENGINE, https://godotengine.org\n\n%s\n\n" % ["=".repeat(70), Engine.get_license_text()]
	out += "%s\nPARTS OF GODOT ENGINE BY OTHERS\n\n" % "=".repeat(70)
	for c in Engine.get_copyright_info():
		for p in c.parts:
			out += "%s\n  (c) %s\n  License: %s\n\n" % [c.name, "\n  (c) ".join(p.copyright), p.license]
	var all := Engine.get_license_info()
	for k in all:
		out += "%s\n%s\n\n%s\n\n" % ["-".repeat(70), k, all[k]]
	var f := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	f.store_string(out)
	print("written ", OS.get_cmdline_user_args()[0])
	quit()
