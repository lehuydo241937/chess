## Colours, fonts, pictures and small building blocks shared by every screen.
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
	"Iron Sovereignty": {"key": "iron", "color": Color("8fa9c4"), "line": "Artillery, stims and technology that makes every hero better."},
	"Eldritch Pact": {"key": "eldritch", "color": Color("b478e0"), "line": "Living structures, swarms, and hosts that infect whoever kills them."},
	"Dragon Soul": {"key": "dragon", "color": Color("ec5a4a"), "line": "Protect the King's egg until something terrible hatches."},
	"Aether-Mech": {"key": "aether", "color": Color("3fbfbb"), "line": "Feed on scrap, evolve, and climb into a four-square MegaMech."},
}
const TYPE_COLOR := {"Spell": Color("5b9dff"), "Item": Color("d9a441"), "Rune": Color("4fc3c7"), "Trap": Color("e0584f"), "Transformation": Color("9fd06a"), "Dimension": Color("b478e0")}
const TYPE_NAME := {"Spell": "Spell", "Item": "Item", "Rune": "Rune", "Trap": "Trap", "Transformation": "Hero rite", "Dimension": "Dimension"}

const ROLE_PERK := {
	"Supporter": "Inspire: 1 extra mana at the start of your turn.",
	"Archer": "Strikes along its lines without leaving its square.",
	"Fighter": "Hits hard.",
	"Tanker": "Bodyguard: once per enemy turn, takes a hit for an ally beside it.",
}
const KING_PERK := {
	"Supporter": "King's aura: your heroes heal 1 each turn.",
	"Archer": "King's aura: you draw 1 more card each turn.",
	"Fighter": "King's aura: your heroes deal +1 damage.",
	"Tanker": "King's aura: your heroes start each turn with 1 shield.",
}
const BASE_PERK := {
	"Pawn": "Hero pawns step one square in any direction.",
	"Knight": "A capture gives 1 AP back, once per turn.",
	"Bishop": "Its ability recharges 1 turn faster.",
	"Rook": "Rooks have 1 extra HP.",
	"Queen": "Its ability is stronger by 1.",
	"King": "Always 1 HP. Only an attack can take it.",
}

static var _theme: Theme
static var _title_font: FontVariation

static func title_font() -> Font:
	if _title_font == null:
		_title_font = FontVariation.new()
		_title_font.base_font = load("res://scr/ui/fonts/Cinzel.ttf")
		_title_font.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 700}
	return _title_font

static func theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	t.default_font = load("res://scr/ui/fonts/AlegreyaSans-Medium.ttf")
	t.default_font_size = 22
	t.set_color("font_color", "Label", IVORY)
	t.set_color("default_color", "RichTextLabel", IVORY)
	t.set_font("bold_font", "RichTextLabel", load("res://scr/ui/fonts/AlegreyaSans-Bold.ttf"))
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

static func button(text: String, pressed: Callable, size := 24, wide := 0.0) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", size)
	b.custom_minimum_size = Vector2(wide, 0)
	b.pressed.connect(func():
		Sound.play("click")
		pressed.call())
	return b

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

static func square_name(c: Vector2i) -> String:
	if c.x >= 0 and c.x < 8 and c.y >= 0 and c.y < 8:
		return String.chr(97 + c.x) + str(c.y + 1)
	if c.x < 0:
		return "west board"
	if c.x > 7:
		return "east board"
	return "outer board"
