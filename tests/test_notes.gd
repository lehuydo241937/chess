extends TestCase

const SCRIPTS := ["res://scripts", "res://scripts/core", "res://scripts/net", "res://scripts/view", "res://scripts/ui", "res://server"]
const PARTS := ["What", "Does", "Where", "Tests"]

func entries() -> Dictionary:
	var out := {}
	var name := ""
	for line in Notes.lines(Notes.FUNCTIONS):
		if line.begins_with("### "):
			name = line.trim_prefix("### ")
			out[name] = {}
		elif line.begins_with("## "):
			name = ""
		elif name != "" and line.begins_with("- **"):
			out[name][line.get_slice("**", 1).trim_suffix(":")] = line.get_slice(":**", 1).strip_edges()
	return out

func told() -> Dictionary:
	var out := {}
	for e in entries().values():
		var file := ""
		for word in Notes.quoted(e.get("Where", "")):
			if word.contains("/") or word.contains("."):
				file = word
				out.get_or_add(file, [])
			else:
				out.get_or_add(file, []).append(word)
	return out

func functions_of(path: String) -> Array:
	var out: Array = []
	for line in Notes.lines(path):
		var l := line.trim_prefix("static ")
		if l.begins_with("func "):
			out.append(l.trim_prefix("func ").get_slice("(", 0))
	return out

func test_every_entry_says_what_it_is_what_it_does_where_and_who_tests_it() -> void:
	var all := entries()
	yes(all.size() > 60, "the functions of the game: %d" % all.size())
	for name in all:
		for part in PARTS:
			yes(all[name].get(part, "") != "", "%s: %s" % [name, part])
		for t in Notes.tests_in(all[name].get("Tests", "")):
			yes(Notes.has_test(t), "%s: %s exists" % [name, t])

func test_everything_named_is_where_the_note_says() -> void:
	var all := told()
	for file in all:
		var path := "res://" + String(file)
		yes(FileAccess.file_exists(path), "%s exists" % file)
		if file.ends_with(".gd") and FileAccess.file_exists(path):
			var there := functions_of(path)
			eq(all[file].filter(func(f): return not f in there), [], "functions named in the note but missing in %s" % file)

func test_nothing_in_the_code_is_missing_in_the_note() -> void:
	var all := told()
	for folder in SCRIPTS:
		for f in DirAccess.get_files_at(folder):
			if not f.ends_with(".gd"):
				continue
			var file: String = folder.trim_prefix("res://") + "/" + f
			yes(all.has(file), "%s is in docs/FUNCTIONS.md" % file)
			var own := functions_of(folder + "/" + f).filter(func(n): return not n.begins_with("_"))
			eq(own.filter(func(n): return not n in all.get(file, [])), [], "functions of %s that docs/FUNCTIONS.md does not name" % file)

func test_every_mandatory_test_exists() -> void:
	var all := Notes.mandatory()
	yes(all.size() > 20, "there are some: %d" % all.size())
	for t in all:
		yes(Notes.has_test(t), "%s exists" % [t])
	for row in Notes.section(Notes.MANDATORY, "Mandatory functions"):
		yes(not Notes.tests_in(row).is_empty(), "a test guards %s" % Notes.number(row))

func test_every_fixed_bug_has_a_card_and_a_test() -> void:
	var numbers: Array = []
	for title in ["Bug list", "Yellow cards", "Red cards"]:
		for row in Notes.section(Notes.BUGS, title):
			numbers.append(Notes.number(row))
			if title != "Bug list":
				yes(not Notes.tests_in(row).is_empty(), "%s has a test" % Notes.number(row))
				for t in Notes.tests_in(row):
					yes(Notes.has_test(t), "%s: %s exists" % [Notes.number(row), t])
	var once := {}
	for n in numbers:
		yes(n.begins_with("B") and n.trim_prefix("B").is_valid_int(), "a number: %s" % n)
		no(once.has(n), "%s is only in one list" % n)
		once[n] = true

func test_every_picture_of_the_page_can_be_taken_again() -> void:
	var film := FileAccess.get_file_as_string("res://tools/film.gd")
	var names := RegEx.create_from_string("\t\"(\\d\\d_\\w+)\": \\{").search_all(film).map(func(m): return m.get_string(1) + ".jpg")
	eq(Array(DirAccess.get_files_at("res://docs/screenshots")), names, "tools/film.gd takes exactly these pictures")

func test_every_red_card_is_a_mandatory_test() -> void:
	var must := Notes.mandatory()
	var rows := Notes.section(Notes.MANDATORY, "Mandatory tests from red cards").map(Notes.number)
	for row in Notes.section(Notes.BUGS, "Red cards"):
		yes(Notes.number(row) in rows, "%s is in the list" % Notes.number(row))
		for t in Notes.tests_in(row):
			yes(t in must, "%s: %s is mandatory" % [Notes.number(row), t])
