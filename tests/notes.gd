class_name Notes
extends RefCounted

const FUNCTIONS := "res://docs/FUNCTIONS.md"
const MANDATORY := "res://docs/MANDATORY.md"
const BUGS := "res://docs/BUGS.md"

static func lines(file: String) -> PackedStringArray:
	return FileAccess.get_file_as_string(file).replace("\r", "").split("\n")

static func quoted(line: String) -> Array:
	var parts := line.split("`")
	return range(1, parts.size(), 2).map(func(i): return parts[i])

static func tests_in(line: String) -> Array:
	var out: Array = []
	var file := ""
	for word in quoted(line):
		if word.begins_with("test_") and word.ends_with(".gd"):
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
	var file := "res://tests/" + String(t[0])
	return FileAccess.file_exists(file) and (t[1] == "" or FileAccess.get_file_as_string(file).contains("func %s(" % t[1]))
