class_name Keywords
extends RefCounted

const WORDS := [
	{"name": "Attack", "sign": "normal/damage", "color": Color("ff5b4c"), "find": "(?:\\+?\\d+ )?[Aa]ttack damage|[Aa]ttack(?:s|ed|ing)?"},
	{"name": "Ability", "sign": "word/ability", "color": Color("5fa4ff"), "find": "(?:\\+?\\d+ )?[Aa]bility power|[Aa]bility|[Aa]bilities"},
	{"name": "Spell", "sign": "word/spell", "color": Color("ff9440"), "find": "[Ss]pells?"},
	{"name": "HP", "sign": "normal/hp", "color": Color("5fd672"), "find": "(?:\\+?\\d+(?:/\\d+)? )?HP|[Hh]ealth"},
	{"name": "Shield", "sign": "word/shield", "color": Color("a5afc0"), "find": "(?:\\+?\\d+ (?:new )?)?[Ss]hields?"},
	{"name": "Damage", "sign": "word/damage", "color": Color("ffab8c"), "find": "(?:\\+?\\d+ )?[Dd]amage"},
	{"name": "Mana", "sign": "normal/mana", "color": Color("a5dcee"), "find": "(?:\\+?\\d+ (?:more )?)?[Mm]ana"},
	{"name": "Action", "sign": "normal/ap", "color": Color("f0c35e"), "find": "(?:\\+?\\d+ )?[Aa]ctions?"},
	{"name": "Item", "sign": "word/item", "color": Color("d3a06a"), "find": "[Ii]tems?"},
	{"name": "Rune", "sign": "word/rune", "color": Color("45c9b8"), "find": "[Rr]unes?"},
	{"name": "Trap", "sign": "word/trap", "color": Color("f06db2"), "find": "[Tt]raps?"},
	{"name": "Infection", "sign": "word/infection", "color": Color("c58bff"), "find": "[Ii]nfect(?:s|ed|ion)?(?: by \\d+)?"},
	{"name": "Scales", "sign": "word/scales", "color": Color("ffe14d"), "find": "\\d+ [Ss]cales?|[Ss]cales"},
	{"name": "Scrap", "sign": "word/scrap", "color": Color("6fb9c6"), "find": "(?:\\+?\\d+ )?Scrap"},
	{"name": "Research", "sign": "word/research", "color": Color("e6eda0"), "find": "(?:\\+?\\d+ )?[Rr]esearch"},
]
const FIRST_SIGN := 0xE000
const TALL := 64
const IN_A_ROW := 8
const SPACE := "\u00a0"

static var _finder: RegEx
static var _signs: FontFile
static var _marks := RegEx.create_from_string("\\[[^\\]]*\\]")

static func find(name: String) -> Dictionary:
	for w in WORDS:
		if w.name == name:
			return w
	return {}

static func sign_of(name: String) -> String:
	return "%s%s.png" % [Dress.DIR, find(name).sign]

static func letter_of(name: String) -> String:
	return String.chr(FIRST_SIGN + WORDS.find(find(name)))

static func of(text: String) -> Array:
	if _finder == null:
		_finder = RegEx.create_from_string("(?<![\\w+])(?:%s)(?!\\w)" % "|".join(WORDS.map(func(w): return "(%s)" % w.find)))
	return _finder.search_all(text).map(func(m: RegExMatch):
		var i := range(1, WORDS.size() + 1).filter(func(g): return m.get_string(g) != "")[0] as int
		return {"name": WORDS[i - 1].name, "sign": sign_of(WORDS[i - 1].name), "color": WORDS[i - 1].color, "at": m.get_start(), "text": m.get_string()})

static func dressed(text: String) -> String:
	var out := ""
	var from := 0
	for m in _marks.search_all(text):
		out += _dress(text.substr(from, m.get_start() - from)) + m.get_string()
		from = m.get_end()
	return out + _dress(text.substr(from))

static func _dress(text: String) -> String:
	var out := ""
	var from := 0
	for k in of(text):
		out += text.substr(from, k.at - from) + "[color=#%s]%s[/color][color=white]%s[/color]" % [k.color.to_html(false), k.text.replace(" ", SPACE), letter_of(k.name)]
		from = k.at + k.text.length()
	return out + text.substr(from)

static func signs() -> FontFile:
	if _signs != null:
		return _signs
	_signs = FontFile.new()
	_signs.fixed_size = TALL
	_signs.fixed_size_scale_mode = TextServer.FIXED_SIZE_SCALE_ENABLED
	_signs.generate_mipmaps = true
	_signs.set_cache_ascent(0, TALL, TALL * 0.5)
	_signs.set_cache_descent(0, TALL, TALL * 0.1)
	var size := Vector2i(TALL, 0)
	var sheet := Image.create_empty(TALL * IN_A_ROW, TALL * IN_A_ROW, false, Image.FORMAT_RGBA8)
	for i in WORDS.size():
		var art := _cut_out(sign_of(WORDS[i].name))
		var at := Vector2i(i % IN_A_ROW, i / IN_A_ROW) * TALL + Vector2i.ONE
		sheet.blit_rect(art, Rect2i(Vector2i.ZERO, art.get_size()), at)
		_signs.set_glyph_advance(0, TALL, FIRST_SIGN + i, Vector2(art.get_width() + TALL * 0.20, 0))
		_signs.set_glyph_offset(0, size, FIRST_SIGN + i, Vector2(TALL * 0.17, -TALL * 0.34 - art.get_height() * 0.5))
		_signs.set_glyph_size(0, size, FIRST_SIGN + i, art.get_size())
		_signs.set_glyph_uv_rect(0, size, FIRST_SIGN + i, Rect2(at, art.get_size()))
		_signs.set_glyph_texture_idx(0, size, FIRST_SIGN + i, 0)
	sheet.generate_mipmaps()
	_signs.set_texture_image(0, size, 0, sheet)
	return _signs

static func _cut_out(file: String) -> Image:
	var art: Image = load(file).get_image()
	art.clear_mipmaps()
	art.convert(Image.FORMAT_RGBA8)
	art = art.get_region(art.get_used_rect())
	var grow := (TALL - 4.0) / maxi(art.get_width(), art.get_height())
	art.resize(roundi(art.get_width() * grow), roundi(art.get_height() * grow), Image.INTERPOLATE_LANCZOS)
	return art
