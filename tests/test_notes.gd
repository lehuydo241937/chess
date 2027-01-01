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
		yes(String(t[0]).ends_with(".gd"), "%s is a Godot test" % [t])
		yes(Notes.has_test(t), "%s exists" % [t])
	for row in Notes.section(Notes.MANDATORY, "Mandatory functions"):
		yes(not Notes.tests_in(row).is_empty(), "a test guards %s" % Notes.number(row))

func card_problems(texts: Array) -> Array[String]:
	var problems: Array[String] = []
	var seen := {}
	for text in texts:
		var parsed := Notes.cards_from_text(String(text))
		for err in parsed.errors:
			problems.append(String(err))
		for card in parsed.cards:
			var n: String = card.number
			if not (n.begins_with("B") and n.trim_prefix("B").is_valid_int()):
				problems.append("bad number: %s" % n)
			if seen.has(n):
				problems.append("%s is used twice" % n)
			seen[n] = true
			var status: String = card.fields.get("Status", "")
			if not status in ["open", "fixed"]:
				problems.append("%s has invalid status: %s" % [n, status])
			var tests := Notes.tests_in(card.fields.get("Tests", ""))
			if status == "fixed" and tests.is_empty():
				problems.append("%s is fixed without tests" % n)
			for t in tests:
				if not Notes.has_test(t):
					problems.append("%s: %s does not exist" % [n, t])
	return problems

func test_every_fixed_bug_has_a_card_and_a_test() -> void:
	yes(FileAccess.file_exists(Notes.YELLOW), "yellow card list exists")
	yes(FileAccess.file_exists(Notes.RED), "red card list exists")
	var texts := [FileAccess.get_file_as_string(Notes.YELLOW), FileAccess.get_file_as_string(Notes.RED)]
	eq(card_problems(texts), [], "all cards in both lists are valid")

func test_both_card_lists_are_read_without_gaps() -> void:
	var yellow := Notes.cards(Notes.YELLOW)
	var red := Notes.cards(Notes.RED)
	eq(yellow.errors, [], "yellow cards can be read")
	eq(red.errors, [], "red cards can be read")
	var all: Array = yellow.cards + red.cards
	yes(all.size() >= 48, "at least 48 cards in both lists together: %d" % all.size())
	var nums: Array[int] = []
	var by_num := {}
	for card in all:
		var num := int(String(card.number).trim_prefix("B"))
		nums.append(num)
		by_num[num] = String(card.number)
	nums.sort()
	var got: Array[String] = []
	for num in nums:
		got.append(String(by_num[num]))
	var highest: int = nums.back() if not nums.is_empty() else 0
	var want: Array[String] = []
	for i in range(1, highest + 1):
		want.append("B%03d" % i)
	eq(got, want, "card numbers run from B001 to B%03d without a gap" % highest)

func test_broken_card_lists_are_rejected() -> void:
	var unclosed := "```\n## B001: template\n"
	yes(not card_problems([unclosed]).is_empty(), "unclosed code fence is rejected")
	var bad_heading := "##B001: x\n\n- Status: open\n"
	yes(not card_problems([bad_heading]).is_empty(), "bad heading is rejected")
	var no_tests := "## B001: x\n\n- Status: fixed\n"
	yes(not card_problems([no_tests]).is_empty(), "fixed card without tests is rejected")
	var open_card := "## B001: x\n\n- Status: open\n"
	yes(not card_problems([open_card, open_card]).is_empty(), "duplicate card number is rejected")
	var bad_status := "## B001: x\n\n- Status: done\n"
	yes(not card_problems([bad_status]).is_empty(), "unknown status is rejected")
	var missing_test := "## B001: x\n\n- Status: fixed\n- Tests: `test_notes.gd` `test_does_not_exist`\n"
	yes(not card_problems([missing_test]).is_empty(), "missing test is rejected")
	var valid := "```\n## B001: template\n```\n\n## B001: x\n\n- Status: open\n\n## B002: y\n\n- Status: fixed\n- Tests: `test_notes.gd` `test_every_mandatory_test_exists`\n"
	eq(card_problems([valid]), [], "valid card list passes")

func test_python_tests_in_notes_are_checked() -> void:
	var mixed_py_first := "- Tests: `test_balance.py` `test_goal_constant`, `test_notes.gd` `test_every_mandatory_test_exists`"
	eq(
		Notes.tests_in(mixed_py_first),
		[["test_balance.py", "test_goal_constant"], ["test_notes.gd", "test_every_mandatory_test_exists"]],
		"a line with a Python test and a Godot test gives both with the right file",
	)
	var mixed_gd_first := "- Tests: `test_notes.gd` `test_every_mandatory_test_exists`, `test_balance.py`"
	eq(
		Notes.tests_in(mixed_gd_first),
		[["test_notes.gd", "test_every_mandatory_test_exists"], ["test_balance.py", ""]],
		"a line with a Godot test and a Python file gives both with the right file",
	)
	var existing_py_file := "## B001: x\n\n- Status: fixed\n- Tests: `test_balance.py`\n"
	eq(card_problems([existing_py_file]), [], "fixed card with existing Python file passes")
	var existing_py_test := "## B001: x\n\n- Status: fixed\n- Tests: `test_balance.py` `test_goal_constant`\n"
	eq(card_problems([existing_py_test]), [], "fixed card with existing Python test passes")
	var missing_py_file := "## B001: x\n\n- Status: fixed\n- Tests: `test_no_such_file.py`\n"
	yes(
		card_problems([missing_py_file]).any(func(p): return p.contains("does not exist")),
		"fixed card with missing Python file is rejected",
	)
	var missing_py_test := "## B001: x\n\n- Status: fixed\n- Tests: `test_balance.py` `test_does_not_exist`\n"
	yes(
		card_problems([missing_py_test]).any(func(p): return p.contains("does not exist")),
		"fixed card with missing Python test is rejected",
	)

func test_every_picture_of_the_page_can_be_taken_again() -> void:
	var film := FileAccess.get_file_as_string("res://tools/film.gd")
	var names := RegEx.create_from_string("\t\"(\\d\\d_\\w+)\": \\{").search_all(film).map(func(m): return m.get_string(1) + ".jpg")
	eq(Array(DirAccess.get_files_at("res://docs/screenshots")), names, "tools/film.gd takes exactly these pictures")

func test_every_red_card_is_a_mandatory_test() -> void:
	var parsed := Notes.cards(Notes.RED)
	eq(parsed.errors, [], "red cards can be read")
	yes(not parsed.cards.is_empty(), "red card list is not empty")
	var must := Notes.mandatory()
	var rows := Notes.section(Notes.MANDATORY, "Mandatory tests from red cards").map(Notes.number)
	for card in parsed.cards:
		yes(card.number in rows, "%s is in the list" % card.number)
		var tests := Notes.tests_in(card.fields.get("Tests", ""))
		yes(not tests.is_empty(), "%s names tests" % card.number)
		for t in tests:
			yes(t in must, "%s: %s is mandatory" % [card.number, t])
