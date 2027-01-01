class_name Notes
extends RefCounted

const FUNCTIONS := "res://docs/FUNCTIONS.md"
const MANDATORY := "res://docs/MANDATORY.md"
const YELLOW := "res://quality/yellow-card.md"
const RED := "res://quality/red-card.md"

static func lines(file: String) -> PackedStringArray:
	return FileAccess.get_file_as_string(file).replace("\r", "").split("\n")

static func quoted(line: String) -> Array:
	var parts := line.split("`")
	return range(1, parts.size(), 2).map(func(i): return parts[i])

static func tests_in(line: String) -> Array:
	var out: Array = []
	var file := ""
	for word in quoted(line):
		if word.begins_with("test_") and (word.ends_with(".gd") or word.ends_with(".py")):
			file = word
			out.append([file, ""])
		elif word.begins_with("test_") and file != "":
			out.append([file, word])
	return out.filter(func(t): return t[1] != "" or not out.any(func(o): return o[0] == t[0] and o[1] != ""))

static func section(file: String, title: String) -> Array:
	var out: Array = []
	var inside := false
	for line in lines(file):
		if line.begins_with("## "):
			inside = line == "## " + title
		elif inside and line.begins_with("| ") and not line.begins_with("| No."):
			out.append(line)
	return out

static func mandatory() -> Array:
	var out: Array = []
	for title in ["Mandatory functions", "Mandatory tests from red cards"]:
		for line in section(MANDATORY, title):
			out.append_array(tests_in(line))
	return out

static func number(row: String) -> String:
	return row.split("|")[1].strip_edges()

static func has_test(t: Array) -> bool:
	var file := String(t[0])
	var path := "res://tests/" + file
	var kind := "def" if file.ends_with(".py") else "func"
	return FileAccess.file_exists(path) and (t[1] == "" or FileAccess.get_file_as_string(path).contains("%s %s(" % [kind, t[1]]))

static func cards_from_text(text: String) -> Dictionary:
	var out: Array = []
	var errors: Array[String] = []
	var heading := RegEx.create_from_string("^## (B\\d+): (.+)$")
	var in_fence := false
	var current := {}
	for raw in text.replace("\r", "").split("\n"):
		if raw.strip_edges().begins_with("```"):
			in_fence = not in_fence
			continue
		if in_fence:
			continue
		if raw.strip_edges().begins_with("##"):
			current = {}
			var m := heading.search(raw)
			if m == null or m.get_string(2).strip_edges() == "":
				errors.append("bad card heading: %s" % raw)
				continue
			current = {
				"number": m.get_string(1),
				"title": m.get_string(2).strip_edges(),
				"fields": {},
			}
			out.append(current)
		elif raw.begins_with("#"):
			current = {}
		elif not current.is_empty() and raw.begins_with("- "):
			var body := raw.trim_prefix("- ")
			var colon := body.find(":")
			if colon > 0:
				var key := body.substr(0, colon).strip_edges()
				var value := body.substr(colon + 1).strip_edges()
				current.fields[key] = value
	if in_fence:
		errors.append("unclosed code fence")
	return {"cards": out, "errors": errors}

static func cards(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {"cards": [], "errors": ["missing file: %s" % file]}
	return cards_from_text(FileAccess.get_file_as_string(file))
