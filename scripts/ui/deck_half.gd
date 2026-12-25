## One half of the setup screen: the picture of a deck, and below it the four logos. Whoever
## picks one sees them turn over into the two decks of that faction.
class_name DeckHalf
extends Control

const FADE := 0.35
const KEYS := [["A", "D", "W", "S"], ["←", "→", "↑", "↓"]]  ## before, next, open, back

var menu: MainMenu
var right: bool
var guide := KeyGuide.new()
var _tray := FlipTray.new()
var _picture: TextureRect
var _behind := Control.new()  ## where the pictures are
var _who := Look.label("", 38, Look.IVORY, true)
var _side_name := Look.label("", 26, Look.IVORY, true)
var _name := Look.label("", 46, Look.IVORY, true)
var _line := Look.paragraph("", 22, Look.IVORY)
var _open_for := ""   ## the faction whose decks are up
var _laid := []       ## what the tray was laid out for

func _init(m: MainMenu, at_right: bool) -> void:
	menu = m
	right = at_right
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_PASS
	set_anchors_preset(Control.PRESET_FULL_RECT)
	anchor_left = 0.5 if right else 0.0
	anchor_right = 1.0 if right else 0.5
	_behind.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_behind)
	resized.connect(_fit)
	add_child(_shade(0.42, 0.80, 0.94))
	add_child(_shade(0.16, 0.0, 0.55))
	var top := VBoxContainer.new()
	top.set_anchors_preset(Control.PRESET_TOP_RIGHT if right else Control.PRESET_TOP_LEFT)
	top.grow_horizontal = Control.GROW_DIRECTION_BEGIN if right else Control.GROW_DIRECTION_END
	top.offset_left = -44 if right else 44
	top.offset_right = top.offset_left
	top.offset_top = 26
	top.add_theme_constant_override("separation", -6)
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(top)
	for l in [_who, _side_name]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT if right else HORIZONTAL_ALIGNMENT_LEFT
		_outline(l)
		top.add_child(l)
	var foot := VBoxContainer.new()
	foot.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	foot.grow_horizontal = Control.GROW_DIRECTION_BOTH
	foot.grow_vertical = Control.GROW_DIRECTION_BEGIN
	foot.offset_bottom = -24
	foot.custom_minimum_size.x = FlipTray.WIDE
	foot.add_theme_constant_override("separation", 14)
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(foot)
	var said := VBoxContainer.new()
	said.add_theme_constant_override("separation", -2)
	said.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foot.add_child(said)
	for l in [_name, _line]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_outline(l)
		said.add_child(l)
	_line.custom_minimum_size.y = 58  # two lines, so nothing jumps
	foot.add_child(_tray)
	foot.add_child(guide)

func side() -> int:
	return 1 - menu.human_side() if right else menu.human_side()

## What can be picked right now: the factions, or the two decks of one.
func shown() -> Array:
	return GameData.styles(menu.faction_of(side())) if _tray.turned else GameData.FACTIONS

func turning() -> bool:
	return _tray.moving()

## The logo of a faction or the card of a deck.
func option(what: String) -> Button:
	if what in GameData.FACTIONS:
		return _tray.fronts[GameData.FACTIONS.find(what)]
	return _tray.backs[GameData.styles(menu.faction_of(side())).find(what)]

func picture() -> TextureRect:
	return _picture

# --- Picking -------------------------------------------------------------

func pick(what: String) -> void:
	if not what in shown():
		return
	if _tray.turned:
		menu.choose(side(), menu.faction_of(side()), what)
	elif menu.may_play(side(), what):
		if what != menu.faction_of(side()):
			menu.choose(side(), what, "")
		_open_for = what
		_tray.turn(true)
		_tell()

func turn_back() -> void:
	_open_for = ""
	_tray.turn(false)
	_tell()

## Goes on to the next logo or deck that can be picked. The picture goes along.
func step(way: int) -> void:
	var all := shown()
	var now: String = menu.style_of(side()) if _tray.turned else menu.faction_of(side())
	var i := all.find(now)
	for _n in all.size():
		i = posmod(i + way, all.size())
		if _tray.turned or menu.may_play(side(), all[i]):
			break
	if all[i] == now:
		return
	if _tray.turned:
		menu.choose(side(), menu.faction_of(side()), all[i])
	else:
		menu.choose(side(), all[i], "")

func _open() -> void:
	pick(menu.faction_of(side()))

# --- Showing -------------------------------------------------------------

func refresh() -> void:
	var faction: String = menu.faction_of(side())
	var style: String = menu.style_of(side())
	if _tray.turned and faction != _open_for:  # a second player may not have what the computer had
		_open_for = ""
		_tray.turn(false)
	var laid := [faction, style, GameData.FACTIONS.map(func(f): return menu.may_play(side(), f))]
	if laid != _laid:
		_laid = laid
		var fronts: Array[Button] = []
		var backs: Array[Button] = []
		for f in GameData.FACTIONS:
			fronts.append(_logo(f, f == faction))
		for s in GameData.styles(faction):
			backs.append(_deck(faction, s, s == style))
		_tray.lay(fronts, backs)
	_show_picture(Look.splash(faction, style))
	_who.text = ["You", "Computer"][int(right)] if menu.against_computer() or menu.is_online() else ["Player 1", "Player 2"][int(right)]
	_side_name.text = "" if menu.is_online() else Look.SIDE_NAME[side()]  # the server draws lots
	_side_name.add_theme_color_override("font_color", Look.SIDE[side()])
	_tell()

func _tell() -> void:
	var faction: String = menu.faction_of(side())
	_name.text = faction
	_name.add_theme_color_override("font_color", Dress.accent(faction))
	_line.text = GameData.decks[faction][menu.style_of(side())].text if _tray.turned else Look.FACTIONS[faction].line
	var k: Array = KEYS[int(right)]
	var change := [[[k[0], step.bind(-1)], [k[1], step.bind(1)]], "Change"]
	guide.tell([change, [[[k[3], turn_back]], "Back to the factions"]] if _tray.turned else [change, [[[k[2], _open]], "Choose"]])

func _show_picture(file: String) -> void:
	if _picture != null and _picture.texture.resource_path == file:
		return
	var old := _picture
	var t := TextureRect.new()
	t.texture = load(file)
	t.flip_h = right
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.set_anchors_preset(Control.PRESET_FULL_RECT)
	_behind.add_child(t)
	_picture = t
	if old == null:
		return
	if Session.instant or not is_inside_tree():
		old.queue_free()
		return
	t.modulate.a = 0.0
	t.pivot_offset = size / 2
	t.scale = Vector2.ONE * 1.05
	var tween := t.create_tween().set_parallel()
	tween.tween_property(t, "modulate:a", 1.0, FADE).set_trans(Tween.TRANS_SINE)
	tween.tween_property(t, "scale", Vector2.ONE, FADE * 1.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.chain().tween_callback(old.queue_free)

## What a wide screen has no room for is cut off at the foot, never at the head.
func _fit() -> void:
	_behind.size = Vector2(size.x, maxf(size.y, size.x * 9.0 / 8.0))

## Darkness that comes in from the foot (`to` is 0.8) or from the top (`to` is 0).
func _shade(from: float, to: float, much: float) -> TextureRect:
	var t := TextureRect.new()
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.colors = PackedColorArray([Color(0.03, 0.03, 0.06, 0.0), Color(0.03, 0.03, 0.06, much)])
	g.width = 4
	g.height = 256
	g.fill_from = Vector2(0, from + 0.12 if to > from else from)
	g.fill_to = Vector2(0, to)
	t.texture = g
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.set_anchors_preset(Control.PRESET_FULL_RECT)
	return t

func _outline(l: Label) -> void:
	l.add_theme_color_override("font_outline_color", Color(0.04, 0.03, 0.06, 0.85))
	l.add_theme_constant_override("outline_size", 8)

func _logo(faction: String, on: bool) -> Button:
	var info: Dictionary = Look.FACTIONS[faction]
	var b := Look.button("", pick.bind(faction))
	b.set_meta("faction", faction)
	b.tooltip_text = faction
	b.add_theme_stylebox_override("normal", Look.box(Color(info.color.darkened(0.78), 0.92), Dress.accent(faction) if on else Color(info.color, 0.45), 4 if on else 1, 12, 6))
	b.add_theme_stylebox_override("hover", Look.box(Color(info.color.darkened(0.62), 0.95), Dress.accent(faction), 4 if on else 2, 12, 6))
	b.add_theme_stylebox_override("pressed", Look.box(Color(info.color.darkened(0.85), 0.95), Dress.accent(faction), 4, 12, 6))
	var art := Look.picture(Dress.path(faction, "emblem"), 0)
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
	b.add_child(art)
	if not menu.may_play(side(), faction):
		b.disabled = true
		b.tooltip_text = menu.lock_text(faction)
		b.add_theme_stylebox_override("disabled", Look.box(Color(info.color.darkened(0.88), 0.92), Look.LINE, 1, 12, 6))
		art.modulate = Color(0.16, 0.16, 0.20)
		var lock := Look.picture(Dress.path(Dress.NONE, "lock"), 0)
		lock.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 34)
		b.add_child(lock)
	return b

func _deck(faction: String, style: String, on: bool) -> Button:
	var b := Look.button("", pick.bind(style))
	b.set_meta("faction", faction)
	b.add_theme_stylebox_override("normal", Dress.button(faction, Color(1.25, 1.2, 1.1) if on else Color(0.62, 0.62, 0.66), 0.42))
	b.add_theme_stylebox_override("hover", Dress.button(faction, Color(1.4, 1.35, 1.25) if on else Color(0.95, 0.95, 0.95), 0.42))
	b.add_theme_stylebox_override("pressed", Dress.button(faction, Color(0.8, 0.8, 0.8), 0.42))
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 16)
	row.add_theme_constant_override("separation", 6)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(row)
	var art := Look.picture(Look.deck_art(faction, style), 108)
	art.modulate = Color.WHITE if on else Color(0.7, 0.7, 0.74)
	row.add_child(art)
	var l := Look.paragraph(style, 20, Look.IVORY if on else Look.MUTED)
	l.add_theme_font_override("font", Look.title_font())
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_outline(l)
	row.add_child(l)
	if on:
		var edge := Panel.new()
		var line := Look.box(Color.TRANSPARENT, Dress.accent(faction), 4, 12, 0)
		line.draw_center = false
		edge.add_theme_stylebox_override("panel", line)
		edge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		edge.set_anchors_preset(Control.PRESET_FULL_RECT)
		b.add_child(edge)
	return b
