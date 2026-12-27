## The squares, the rocks below them, faction landmarks and Scrap lying around.
class_name Board
extends Node3D

const DIR := "res://scr/model/environment/"
const LANDMARKS := {"Iron Sovereignty": "mark_iron", "Eldritch Pact": "mark_eldritch", "Dragon Soul": "mark_dragon", "Aether-Mech": "mark_aether"}
const KEEP := ["last"]
## Marks that answer the mouse in the interface. They lie on top of all others.
const ASKED := ["past", "reach", "step", "scrap", "new", "friend", "foe"]

var squares: Dictionary = {}  ## cell -> Square
var _marks: Dictionary = {}   ## kind -> cells
var _scrap: Dictionary = {}   ## cell -> {n, node}
var _islands: Dictionary = {} ## corner cell of an 8x8 block -> node
var _landmarks: Array = []    ## [cell, node]
var _names: Dictionary = {}   ## cell -> its letter or number, on two edges of the old board
var _reader := -1             ## the side these are turned to

@onready var _side_nodes: Array = [$P1Board, $P2Board]

## Middle of a square's top. White sits at low z and looks towards high z, so the
## a-file has to be at high x to end up on White's left.
static func world(c: Vector2i) -> Vector3:
	return Vector3(15 - 2 * c.x, 2, 1 + 2 * c.y)

static func cell_at(p: Vector3) -> Vector2i:
	return Vector2i(roundi((15 - p.x) / 2.0), roundi((p.z - 1) / 2.0))

func clear() -> void:
	for c in squares:
		squares[c].queue_free()
	squares.clear()
	for c in _scrap:
		_scrap[c].node.queue_free()
	_scrap.clear()
	for c in _islands:
		_islands[c].queue_free()
	_islands.clear()
	for l in _landmarks:
		l[1].queue_free()
	_landmarks.clear()
	for c in _names:
		for l in _names[c]:
			l.queue_free()
	_names.clear()
	_reader = -1
	_marks.clear()

func sync(s: GameState) -> void:
	for c in s.tiles:
		set_tile(c, s.tiles[c])
	for c in _scrap.keys():
		if not s.scrap.has(c):
			set_scrap(c, 0)
	for c in s.scrap:
		set_scrap(c, s.scrap[c])

func set_tile(c: Vector2i, t: Dictionary) -> Square:
	var q: Square = squares.get(c)
	if q == null:
		q = Square.new()
		q.set_board_position(c)
		_side_nodes[t.owner].add_child(q)
		squares[c] = q
		_add_island(Vector2i(floori(c.x / 8.0), floori(c.y / 8.0)))
		for l in _landmarks:
			if l[0] == c:
				l[1].visible = false
	q.set_land(t.env, t.level)
	return q

func _add_island(block: Vector2i) -> void:
	if _islands.has(block):
		return
	var rock := Models.make(DIR + "island_full.glb")
	rock.position = Vector3(8 - 16 * block.x, 0.05, 8 + 16 * block.y)
	rock.rotation.y = PI / 2 * posmod(block.x + block.y * 2, 4)
	add_child(rock)
	_islands[block] = rock

## Puts the faction's landmark on small rocks beside newly shaped land.
func add_landmarks(faction: String, cells: Array) -> void:
	var low: Vector2i = cells[0]
	var high: Vector2i = cells[-1]
	for c in [Vector2i(low.x - 2, low.y + 1), Vector2i(high.x + 2, high.y - 1), Vector2i(low.x - 2, high.y - 1), Vector2i(high.x + 2, low.y + 1)]:
		if squares.has(c) or _landmarks.any(func(l): return l[0] == c):
			continue
		var n := Models.make(DIR + LANDMARKS[faction] + ".glb")
		n.position = world(c) + Vector3(0, -0.6, 0)
		n.rotation.y = 0.0 if c.y < 4 else PI
		add_child(n)
		Models.breathe(n, randf())
		_landmarks.append([c, n])

## How many landmarks stand around the board.
func landmarks() -> int:
	return _landmarks.size()

# --- Marks ---------------------------------------------------------------

func mark(kind: String, cells: Array) -> void:
	_marks[kind] = cells
	_redraw_marks()

func clear_marks() -> void:
	for kind in _marks.keys():
		if not kind in KEEP:
			_marks.erase(kind)
	_redraw_marks()

func marked(kind: String) -> Array:
	return _marks.get(kind, [])

func _redraw_marks() -> void:
	var shown := {}
	for kind in ["last", "range", "threat", "select", "move", "card", "skill", "hover", "attack"] + ASKED:
		for c in _marks.get(kind, []):
			shown[c] = kind
	for c in squares:
		squares[c].mark = shown.get(c, "")

# --- Names of the squares ------------------------------------------------

## Letters on the row nearest to the reader and numbers at their left, as on a printed board.
func show_names(reader: int) -> void:
	if reader == _reader:
		return
	_reader = reader
	for c in _names:
		for l in _names[c]:
			l.queue_free()
	_names.clear()
	var row := 0 if reader == 0 else 7
	var file := 0 if reader == 0 else 7
	for i in 8:
		_name(Vector2i(i, row), String.chr(97 + i), Vector2(0.78, 0.80))
		_name(Vector2i(file, i), str(i + 1), Vector2(-0.78, 0.76))

## `at` counts from the middle of the square, to the right of the reader and towards them.
func _name(c: Vector2i, text: String, at: Vector2) -> void:
	var l := Label3D.new()
	l.text = text
	l.font = Look.title_font()
	l.font_size = 64
	l.outline_size = 16
	l.pixel_size = 0.0074
	l.modulate = Color(1.0, 0.96, 0.86, 0.95)
	l.outline_modulate = Color(0.03, 0.03, 0.06, 0.85)
	l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var turn := 1.0 if _reader == 0 else -1.0
	# White looks towards high z and has high x on their left.
	l.position = world(c) + Vector3(-at.x * turn, 0.07, -at.y * turn)
	l.rotation = Vector3(-PI / 2, PI if _reader == 0 else 0.0, 0)
	add_child(l)
	if not _names.has(c):
		_names[c] = []
	_names[c].append(l)

## Every letter and number on the board.
func names_shown() -> Array:
	var out: Array = []
	for c in _names:
		out.append_array(_names[c].map(func(l): return l.text))
	return out

## The letter on this square, "" if it has none.
func name_at(c: Vector2i) -> String:
	for l in _names.get(c, []):
		if not l.text.is_valid_int():
			return l.text
	return ""

# --- Scrap ---------------------------------------------------------------

func set_scrap(c: Vector2i, n: int) -> void:
	if _scrap.has(c):
		if _scrap[c].n == n:
			return
		_scrap[c].node.queue_free()
		_scrap.erase(c)
	if n <= 0:
		return
	var pile := Node3D.new()
	pile.position = world(c)
	for i in mini(n, 4):
		var m := Models.make("res://scr/model/character/special/scrap.glb")
		m.position = Vector3(0.32 * (i % 2) * (1 if n > 1 else 0), 0.16 * i, 0.3 * (i / 2))
		m.rotation.y = i * 1.9 + c.x
		m.scale = Vector3.ONE * 0.8
		pile.add_child(m)
	add_child(pile)
	_scrap[c] = {"n": n, "node": pile}

func scrap_shown() -> Dictionary:
	var out := {}
	for c in _scrap:
		out[c] = _scrap[c].n
	return out

## World-space middle and half size of everything built so far.
func bounds() -> Rect2:
	var r := Rect2(0, 0, 16, 16)
	for block in _islands:
		r = r.merge(Rect2(-16 * block.x, 16 * block.y, 16, 16))
	return r
