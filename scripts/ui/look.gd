class_name Look
extends RefCounted

const INK := Color("10141f")
const PANEL := Color("171c2b")
const RAISED := Color("232a3f")
const LINE := Color("3d4766")
const IVORY := Color("f3ecdd")
const MUTED := Color("a3abc2")
const GOLD := Color("f0c35e")
const MANA := Color("5b9dff")
const GOOD := Color("7fdb8a")
const BAD := Color("ff6b57")
const SPORE := Color("c58bff")
const SIDE := [Color("6fc8ff"), Color("ff7d4d")]
const SIDE_NAME := ["White", "Black"]

const FACTIONS := {
	"Iron Sovereignty": {"key": "iron", "color": Color("8fa9c4"), "line": "Guns and research that make every hero stronger."},
	"Eldritch Pact": {"key": "eldritch", "color": Color("b478e0"), "line": "Swarms of monsters, and an infection that turns enemy pieces to your side."},
	"Dragon Soul": {"key": "dragon", "color": Color("ec5a4a"), "line": "Guard the King's egg until he hatches as a dragon."},
	"Aether-Mech": {"key": "aether", "color": Color("3fbfbb"), "line": "Collect Scrap, evolve your heroes and build them into a MegaMech."},
}
const TYPE_COLOR := {"Spell": Color("ff9440"), "Item": Color("d3a06a"), "Rune": Color("45c9b8"), "Trap": Color("f06db2"), "Transformation": Color("9fd06a"), "Dimension": Color("b478e0")}
const TYPE_NAME := {"Spell": "Spell", "Item": "Item", "Rune": "Rune", "Trap": "Trap", "Transformation": "Hero rite", "Dimension": "Land"}

static var _theme: Theme
static var _title_font: FontVariation
static var _fonts := {}

static func font(bold := false) -> Font:
	if not _fonts.has(bold):
		var f := FontVariation.new()
		f.base_font = load("res://scr/ui/fonts/AlegreyaSans-%s.ttf" % ("Bold" if bold else "Medium"))
		f.opentype_features = {TextServerManager.get_primary_interface().name_to_tag("lnum"): 1}
		f.fallbacks = [Keywords.signs()]
		_fonts[bold] = f
	return _fonts[bold]

static func title_font() -> Font:
	if _title_font == null:
		_title_font = FontVariation.new()
		_title_font.base_font = load("res://scr/ui/fonts/Cinzel.ttf")
		_title_font.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 700}
		_title_font.fallbacks = [Keywords.signs()]
	return _title_font

static func theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = 22
	t.set_color("font_color", "Label", IVORY)
	t.set_color("default_color", "RichTextLabel", IVORY)
	t.set_font("bold_font", "RichTextLabel", font(true))
	t.set_stylebox("panel", "PanelContainer", box(Color(PANEL, 0.93), LINE, 1, 10, 16))
	t.set_stylebox("normal", "Button", box(RAISED, LINE, 1, 8, 12))
	t.set_stylebox("hover", "Button", box(RAISED.lightened(0.10), GOLD, 1, 8, 12))
	t.set_stylebox("pressed", "Button", box(RAISED.darkened(0.25), GOLD, 2, 8, 12))
	t.set_stylebox("disabled", "Button", box(Color(PANEL, 0.75), Color(LINE, 0.5), 1, 8, 12))
	t.set_stylebox("focus", "Button", box(Color.TRANSPARENT, GOLD, 2, 8, 12))
	t.set_color("font_color", "Button", IVORY)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_pressed_color", "Button", GOLD)
	t.set_color("font_disabled_color", "Button", Color(MUTED, 0.7))
	t.set_stylebox("panel", "TooltipPanel", box(INK, GOLD, 1, 6, 8))
	for kind in ["slider"]:
		t.set_stylebox(kind, "HSlider", box(INK, LINE, 1, 4, 3))
	t.set_stylebox("grabber_area", "HSlider", box(GOLD.darkened(0.3), GOLD, 0, 4, 3))
	t.set_stylebox("grabber_area_highlight", "HSlider", box(GOLD, GOLD, 0, 4, 3))
	_theme = t
	return t

static func box(fill: Color, edge: Color, width := 1, radius := 8, pad := 10) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = edge
	s.set_border_width_all(width)
	s.set_corner_radius_all(radius)
	s.set_content_margin_all(pad)
	s.anti_aliasing = true
	return s

static func label(text: String, size := 22, color := IVORY, title := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if title:
		l.add_theme_font_override("font", title_font())
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

static func paragraph(text: String, size := 20, color := IVORY) -> Label:
	var l := label(text, size, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l

static func way_of(text: String) -> String:
	if text in ["Play", "Start", "Find match", "End turn", "Open a room", "Join a room", "Join anyway", "Play again", "Restart", "Give up"]:
		return "heavy"
	return "back" if text in ["Back", "Cancel", "Close", "Got it", "Continue", "Keep playing", "Look at the board", "Undo last turn"] else "tap"

static func button(text: String, pressed: Callable, size := 24, wide := 0.0) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", size)
	b.custom_minimum_size = Vector2(wide, 0)
	b.pressed.connect(func():
		Sound.press(way_of(b.text), b)
		pressed.call())
	return touchable(b)

static func touchable(c: Control) -> Control:
	c.mouse_entered.connect(Sound.enter.bind(c))
	return c

static func picture(path: String, side: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(side, side)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t

static func hero_art(faction: String, base: String, role: String) -> String:
	return "res://scr/ui/portraits/%s_%s_%s.png" % [FACTIONS[faction].key, base.to_lower(), role.to_lower()]

static func splash(_faction: String, style: String) -> String:
	return "res://scr/ui/decks/%s.webp" % style.to_lower().replace(" ", "_")

static func deck_art(faction: String, style: String) -> String:
	return "res://scr/ui/portraits/%s.png" % GameData.decks[faction][style].hero

static func card_art(card: String, faction: String) -> String:
	var d: Dictionary = GameData.cards[card]
	match d.type:
		"Transformation":
			return hero_art(faction, "Knight", d.role)
		"Dimension":
			return "res://scr/ui/portraits/tile_%s.png" % FACTIONS[faction].key
	return "res://scr/ui/cards/%s.png" % card

static func unit_art(u: UnitState) -> String:
	match u.form:
		"hero":
			return hero_art(u.faction, u.base, u.role)
		"normal", "thrall":
			return "res://scr/ui/portraits/normal_%s.png" % u.base.to_lower()
	return "res://scr/ui/portraits/%s.png" % u.form

static func land_name(faction: String) -> String:
	return faction.replace("-", " ").get_slice(" ", 0) + " land"

static func square_name(c: Vector2i) -> String:
	if c.x >= 0 and c.x < 8 and c.y >= 0 and c.y < 8:
		return String.chr(97 + c.x) + str(c.y + 1)
	if c.x < 0:
		return "west board"
	if c.x > 7:
		return "east board"
	return "outer board"
