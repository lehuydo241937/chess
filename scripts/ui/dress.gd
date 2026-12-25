## The look of the interface: every faction has its own frames, buttons, cards and mana. The
## pictures are rendered by tools/blender/interface.py, twice as large as they are shown.
class_name Dress
extends RefCounted

const DIR := "res://scr/ui/skin/"
const NONE := ""  ## the menu, and cards that belong to no faction
## fill: inside of panels. accent: numbers and headings. glow: whatever is lit.
const SETS := {
	NONE: {"key": "normal", "fill": Color("14141f"), "accent": Color("f0c35e"), "glow": Color("7fc4ff"), "mana": "Mana"},
	"Iron Sovereignty": {"key": "iron", "fill": Color("0f141b"), "accent": Color("eab676"), "glow": Color("ff8a3a"), "mana": "Bolts"},
	"Eldritch Pact": {"key": "eldritch", "fill": Color("150c1a"), "accent": Color("c6e88a"), "glow": Color("9dff3c"), "mana": "Slime eggs"},
	"Dragon Soul": {"key": "dragon", "fill": Color("1a0b0d"), "accent": Color("f2bf5c"), "glow": Color("ff7a2a"), "mana": "Dragon scales"},
	"Aether-Mech": {"key": "aether", "fill": Color("091619"), "accent": Color("8fe3ee"), "glow": Color("46d8ff"), "mana": "Spark bulbs"},
}

const KNOB := 72
const TRACK := '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="72"><rect x="8" y="16" width="112" height="40" rx="20" fill="#%s" stroke="#%s" stroke-width="4"/></svg>'

static var _themes := {}
## Pictures that are drawn by hand have to be held by somebody, or they vanish at once.
static var _held := {}
static var _halo: GradientTexture2D

static func path(faction: String, part: String) -> String:
	return DIR + "%s/%s.png" % [SETS[faction].key, part]

static func picture(faction: String, part: String) -> Texture2D:
	return keep(path(faction, part))

static func keep(file: String) -> Texture2D:
	if not _held.has(file):
		_held[file] = load(file)
	return _held[file]

static func fill(faction: String) -> Color:
	return SETS[faction].fill

static func accent(faction: String) -> Color:
	return SETS[faction].accent

static func glow(faction: String) -> Color:
	return SETS[faction].glow

## The border of a panel. `zoom` 0.5 is its full size; small panels want a thinner one.
static func frame(faction: String, zoom := 0.36, pad := 20.0, opaque := 0.95) -> SkinBox:
	return SkinBox.new(picture(faction, "frame"), 128, zoom, Color(fill(faction), opaque), 40, pad)

static func button(faction: String, tint := Color.WHITE, zoom := 0.36) -> SkinBox:
	var b := SkinBox.new(picture(faction, "button"), 64, zoom, Color.TRANSPARENT, 0, 12)
	b.tint = tint
	b.whole = true
	return b

## Everything that is not drawn by hand takes its look from here.
static func theme(faction: String) -> Theme:
	if not _themes.has(faction):
		var t: Theme = Look.theme().duplicate()
		t.set_stylebox("panel", "PanelContainer", frame(faction))
		t.set_stylebox("normal", "Button", button(faction))
		t.set_stylebox("hover", "Button", button(faction, Color(1.35, 1.35, 1.35)))
		t.set_stylebox("pressed", "Button", button(faction, Color(0.75, 0.75, 0.75)))
		t.set_stylebox("disabled", "Button", button(faction, Color(0.62, 0.62, 0.66, 0.8)))
		for look in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
			var wide: SkinBox = button(faction, t.get_stylebox(look if look != "hover_pressed" else "hover", "Button").tint)
			wide.content_margin_left = 34  # its text stands at the side, where the ornaments are
			t.set_stylebox(look, "CheckButton", wide)
		t.set_color("font_pressed_color", "Button", accent(faction))
		t.set_meta("faction", faction)
		t.set_stylebox("panel", "TooltipPanel", Look.box(fill(faction), accent(faction), 1, 6, 10))
		t.set_stylebox("grabber_area", "HSlider", Look.box(accent(faction).darkened(0.35), accent(faction), 0, 4, 3))
		t.set_stylebox("grabber_area_highlight", "HSlider", Look.box(accent(faction), accent(faction), 0, 4, 3))
		for look in ["grabber", "grabber_highlight", "grabber_disabled"]:
			t.set_icon(look, "HSlider", _drawn(faction, "", 0))
		for look in [["checked", true], ["unchecked", false]]:
			t.set_icon(look[0], "CheckButton", _drawn(faction, TRACK % [(accent(faction).darkened(0.35) if look[1] else Color("0b0b12")).to_html(false), accent(faction).darkened(0.45).to_html(false)], 56 if look[1] else 0))
		_themes[faction] = t
	return _themes[faction]

## What this is drawn as: the nearest thing above it that wears something decides.
static func of(n: Node) -> String:
	while n != null:
		if n.has_meta("faction"):
			return n.get_meta("faction")
		if n is Control and n.theme != null and n.theme.has_meta("faction"):
			return n.theme.get_meta("faction")
		n = n.get_parent()
	return NONE

## The sign of the faction as the button of a line or a switch, twice as large as it is shown.
## `track` is the drawing of what it slides in, `x` where in it the sign is.
static func _drawn(faction: String, track: String, x: int) -> Texture2D:
	var sign := picture(faction, "emblem").get_image()
	if sign.is_compressed():
		sign.decompress()
	sign.convert(Image.FORMAT_RGBA8)
	sign.resize(KNOB, KNOB, Image.INTERPOLATE_LANCZOS)
	var all := sign
	if track != "":
		all = Image.new()
		all.load_svg_from_string(track)
		all.convert(Image.FORMAT_RGBA8)
		all.blend_rect(sign, Rect2i(0, 0, KNOB, KNOB), Vector2i(x, 0))
	var t := ImageTexture.create_from_image(all)
	t.set_size_override(all.get_size() / 2)
	return t

## A soft round light, white in the middle.
static func halo() -> Texture2D:
	if _halo == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.25, 0.55, 1.0])
		g.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.14), Color(1, 1, 1, 0)])
		_halo = GradientTexture2D.new()
		_halo.gradient = g
		_halo.fill = GradientTexture2D.FILL_RADIAL
		_halo.fill_from = Vector2(0.5, 0.5)
		_halo.fill_to = Vector2(1.0, 0.5)
		_halo.width = 128
		_halo.height = 128
	return _halo
