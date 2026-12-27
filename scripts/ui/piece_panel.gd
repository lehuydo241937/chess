## Shows a Dossier: numbers on top, then one row for every move, ability, perk and item, with
## a map wherever squares matter. Abilities are used by clicking their row.
class_name PiecePanel
extends PanelContainer

signal skill_picked(id: String)
## The mouse is on a row that has this map ({} when it leaves).
signal pointed(entry: Dictionary)

const WIDE := 424.0
const MAP := 96.0
const SMALL_MAP := 66.0  ## when there is a lot to say

var room := 760.0   ## the tallest it may become
var data := {}
var _skin := ""
var _seen_by := 0
var _act := false
var _chosen := ""
var _map := MAP
var _rows := {}     ## title -> [row, entry]
var _scroll := ScrollContainer.new()
var _box := VBoxContainer.new()

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	custom_minimum_size = Vector2(WIDE, 0)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll)
	_box.add_theme_constant_override("separation", 4)
	_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_box)
	visible = false

## `act`: its abilities can be used now. `chosen`: the ability that waits for a target.
func show_piece(d: Dictionary, skin: String, seen_by: int, act: bool, chosen: String) -> void:
	visible = not d.is_empty()
	if d == data and act == _act and chosen == _chosen and seen_by == _seen_by and skin == _skin:
		return
	if d.get("id", 0) != data.get("id", 0):
		_scroll.scroll_vertical = 0
	data = d
	_skin = skin
	_seen_by = seen_by
	_act = act
	_chosen = chosen
	_rows.clear()
	_map = MAP
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	pointed.emit({})
	if d.is_empty():
		return
	add_theme_stylebox_override("panel", Dress.frame(skin, 0.34, 20.0, 0.96))
	_head()
	for part in d.sections:
		_box.add_child(_heading(part.name))
		for e in part.entries:
			_box.add_child(_row(e, part.name == "Moves"))
	if not d.heroes.is_empty():
		_box.add_child(_heading("Transformation"))
		_box.add_child(_heroes())
	_fit()

## The wheel belongs to the text here, even when there is nothing to scroll.
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		accept_event()

func _process(_delta: float) -> void:
	if visible:
		_fit()

## As tall as its text, up to `room`. Beyond that the maps get smaller, and then it scrolls.
func _fit() -> void:
	var frame := get_theme_stylebox("panel").get_minimum_size().y
	var tall := minf(_box.get_combined_minimum_size().y, room - frame)
	if _box.get_combined_minimum_size().y > tall + 0.5 and _map > SMALL_MAP:
		_map = maxf(SMALL_MAP, _map - 10.0)
		for m: AreaMap in _box.find_children("*", "AreaMap", true, false):
			m.custom_minimum_size = Vector2(_map, _map)
	if absf(tall - _scroll.custom_minimum_size.y) > 0.5:
		_scroll.custom_minimum_size.y = tall
	if absf(size.y - tall - frame) > 0.5:
		size.y = tall + frame

## How much of the text can only be read by scrolling.
func hidden_part() -> float:
	return _box.get_combined_minimum_size().y - _scroll.size.y

func _head() -> void:
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	_box.add_child(head)
	head.add_child(portrait(data.art, data.faction, 92.0))
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", -1 if data.types.is_empty() else -4)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(col)
	var title := Look.paragraph(data.title, 24)
	title.add_theme_font_override("font", Look.title_font())
	col.add_child(title)
	if not data.types.is_empty():
		col.add_child(_type(data.role, data.types, 24, 18))
	var who: String = "%s, %s" % [data.kind, Look.SIDE_NAME[data.side]] if data.side >= 0 else data.kind
	col.add_child(Look.label(who, 18, Look.SIDE[data.side].lightened(0.1) if data.side >= 0 else Look.MUTED))
	var hp: String = "%d/%d" % [data.hp, data.max_hp]
	if data.armor + data.shield > 0:
		hp += "+%d" % (data.armor + data.shield)
	col.add_child(_numbers(hp, data.damage, data.offsets, 24, true))

## HP, damage and size, each with its sign instead of a word.
func _numbers(hp: String, damage: int, offsets: Array, letters: int, title := false) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 3)
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	row.tooltip_text = numbers_text(hp, damage, offsets)
	var sign := func(part: String, large := 1.1) -> void: row.add_child(Look.picture(Dress.path(Dress.NONE, part), roundf(letters * large)))
	var gap := func(wide: float) -> void:
		var c := Control.new()
		c.custom_minimum_size.x = wide
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(c)
	row.add_child(Look.label(hp, letters, Look.GOOD.lightened(0.2), title))
	sign.call("hp")
	if title:  # there is a stroke in the HP already
		gap.call(8.0)
	else:
		row.add_child(Look.label("/", letters, Look.MUTED))
	row.add_child(Look.label(str(maxi(0, damage)), letters, Look.BAD.lightened(0.2), title))
	sign.call("damage")
	gap.call(8.0)
	var size_of := GameData.size_name(offsets)
	if size_of == "":  # a flock, so many squares in any shape
		row.add_child(Look.label(str(offsets.size()), letters, Look.IVORY, title))
	sign.call(size_of if size_of != "" else "1x1", 1.2 if title else 1.4)
	return row

## The same in words.
static func numbers_text(hp: String, damage: int, offsets: Array) -> String:
	return "%s HP, %s, fills %s." % [hp, "%d damage" % damage if damage >= 0 else "cannot attack", "%d square%s" % [offsets.size(), "" if offsets.size() == 1 else "s"]]

## A picture in the ring of its faction.
static func portrait(art: String, of: String, wide: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(wide, wide)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	c.draw.connect(func():
		var m := Vector2(wide, wide) / 2.0
		c.draw_circle(m, wide * 0.33, Dress.fill(of).lightened(0.10), true, -1.0, true)
		var pts := PackedVector2Array()
		var uvs := PackedVector2Array()
		for k in 40:
			var way := Vector2.from_angle(TAU * k / 40.0)
			pts.append(m + way * wide * 0.33)
			uvs.append(Vector2(0.5, 0.5) + way * 0.5)
		c.draw_colored_polygon(pts, Color.WHITE, uvs, Dress.keep(art))
		c.draw_texture_rect(Dress.picture(of, "point"), Rect2(Vector2.ONE * wide * -0.04, Vector2.ONE * wide * 1.08), false))
	return c

func _heading(text: String) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(Look.label(text, 16, Dress.accent(_skin), true))
	var line := ColorRect.new()
	line.color = Color(Dress.accent(_skin), 0.35)
	line.custom_minimum_size = Vector2(0, 1)
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(line)
	return row

func _row(e: Dictionary, moves: bool) -> Control:
	var skill: Dictionary = e.skill
	var usable: bool = _act and not skill.is_empty() and skill.why_not == ""
	var picked: bool = not skill.is_empty() and skill.id == _chosen
	var row := PanelContainer.new()
	row.tooltip_text = Glossary.tip(e.title + ". " + e.text)
	var ap := int(skill.get("ap", 0))
	if ap > 0:
		row.tooltip_text = ("Costs %d action%s.%s\n" % [ap, "" if ap == 1 else "s", " Click to use it." if _act and skill.get("why_not", "") == "" else ""] + row.tooltip_text).strip_edges()
	var rest := Look.box(Color(1, 1, 1, 0.045), Color.TRANSPARENT, 0, 6, 7)
	if usable:
		rest = Look.box(Color(Dress.accent(_skin), 0.13), Color(Dress.accent(_skin), 0.65), 1, 6, 7)
	if picked:
		rest = Look.box(Color(Look.SPORE, 0.22), Look.SPORE, 2, 6, 7)
	var lit := Look.box(Color(Dress.accent(_skin), 0.26 if usable else 0.10), Color(Dress.accent(_skin), 0.9 if usable else 0.0), 1, 6, 7)
	row.add_theme_stylebox_override("panel", rest)
	if usable:
		row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		Look.touchable(row)
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	row.mouse_entered.connect(func():
		row.add_theme_stylebox_override("panel", lit)
		pointed.emit(e))
	row.mouse_exited.connect(func():
		row.add_theme_stylebox_override("panel", rest)
		pointed.emit({}))
	row.gui_input.connect(func(event):
		if usable and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			Sound.press("tap", row)
			row.accept_event()  # choosing rebuilds the panel, and the board must not get the click instead
			skill_picked.emit(skill.id))
	_rows[e.title] = [row, e]
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 10)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(line)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 0)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_child(col)
	if not moves:
		var top := HBoxContainer.new()
		top.mouse_filter = Control.MOUSE_FILTER_IGNORE
		top.add_theme_constant_override("separation", 3)
		col.add_child(top)
		var title := Look.paragraph(e.title, 20, e.color)
		title.add_theme_font_override("font", load("res://scr/ui/fonts/AlegreyaSans-Bold.ttf"))
		top.add_child(title)
		for i in int(skill.get("ap", 0)):
			top.add_child(Look.picture(Dress.path(Dress.NONE, "ap"), 20))
		if not skill.is_empty():
			var often := "every turn" if skill.every == 1 else "every %d turns" % skill.every
			top.add_child(Look.label(often if skill.wait == 0 else "ready in %d turn%s" % [skill.wait, "" if skill.wait == 1 else "s"], 16, Look.MUTED if skill.wait == 0 else Look.BAD))
	if e.text != "":
		col.add_child(Look.paragraph(e.text, 18, Color("dcd6c8")))
	if _act and skill.get("why_not", "") != "" and skill.wait == 0:
		col.add_child(Look.paragraph(skill.why_not, 17, Look.BAD))
	if not e.map.is_empty():
		col.add_child(key(e.map, moves, data.side == 1 - _seen_by))
		line.add_child(AreaMap.new(e.map, data.offsets, _seen_by, data.art, _map, Dress.accent(data.faction)))
	return row

## What the colours on a map mean.
static func key(map: Dictionary, moves := false, of_enemy := false) -> Control:
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 5)
	flow.add_theme_constant_override("v_separation", 0)
	flow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for item in AreaMap.legend(map, moves, of_enemy):
		var pair := HBoxContainer.new()
		pair.add_theme_constant_override("separation", 5)
		pair.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var dot := Panel.new()
		var box := StyleBoxFlat.new()
		box.bg_color = AreaMap.COLORS.foe if item[2] == "both" else item[0]  # a move with an attack in it
		box.border_color = item[0]
		box.set_border_width_all(3)
		dot.add_theme_stylebox_override("panel", box)
		dot.custom_minimum_size = Vector2(11, 11)
		dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pair.add_child(dot)
		pair.add_child(Look.label(item[1] + " ", 16, Look.MUTED))
		flow.add_child(pair)
	return flow

## The medal of a class, and to the right of it what kind of hero it is.
func _type(role: String, types: Array, wide: float, letters: int) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	row.tooltip_text = HeroType.texts(types)
	row.add_child(Look.picture(HeroType.art(role), wide))
	var l := Look.label(HeroType.names(types), letters, Look.IVORY)
	l.add_theme_font_override("font", load("res://scr/ui/fonts/AlegreyaSans-Bold.ttf"))
	row.add_child(l)
	return row

## One line for every hero a rite can make of it: how it looks, what kind of hero it is, and
## its numbers.
func _heroes() -> Control:
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 3)
	for h in data.heroes:
		var frame := PanelContainer.new()
		frame.add_theme_stylebox_override("panel", Look.box(Color(1, 1, 1, 0.045), Color.TRANSPARENT, 0, 6, 3))
		frame.mouse_filter = Control.MOUSE_FILTER_PASS
		frame.tooltip_text = "%s, a %s. %s\n%s" % [h.name, h.role, HeroType.texts(h.types), numbers_text(str(h.hp), h.damage, h.offsets)]
		all.add_child(frame)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		frame.add_child(row)
		row.add_child(Look.picture(h.art, 58))
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", 0)
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		col.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(col)
		var type := _type(h.role, h.types, 30, 18)
		type.mouse_filter = Control.MOUSE_FILTER_IGNORE
		col.add_child(type)
		if h.gift != "":  # a King stays as weak as he is
			col.add_child(Look.paragraph(h.gift, 16, Color("dcd6c8")))
			continue
		var numbers := _numbers(str(h.hp), h.damage, h.offsets, 19)
		numbers.mouse_filter = Control.MOUSE_FILTER_IGNORE
		col.add_child(numbers)
	return all

# --- For the tests -------------------------------------------------------

func point_at(title: String) -> void:
	pointed.emit(_rows[title][1] if _rows.has(title) else {})

## The middle of a row, on screen.
func row_spot(title: String) -> Vector2:
	return _rows[title][0].get_global_rect().get_center()

func press(title: String) -> void:
	var skill: Dictionary = _rows[title][1].skill
	if _act and skill.get("why_not", "?") == "":
		skill_picked.emit(skill.id)

func text() -> String:
	var out: Array[String] = []
	for l: Label in _box.find_children("*", "Label", true, false):
		out.append(l.text)
	return "\n".join(out)
