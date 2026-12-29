class_name Wording
extends RichTextLabel

var said := "":
	set(value):
		said = value
		_write()
var letters := 20:
	set(value):
		letters = value
		add_theme_font_size_override("normal_font_size", value)
		add_theme_font_size_override("bold_font_size", value)

func _init(words := "", size_of_letters := 20, color := Look.IVORY, wraps := true) -> void:
	bbcode_enabled = true
	fit_content = true
	scroll_active = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if wraps else TextServer.AUTOWRAP_OFF
	if wraps:
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_theme_color_override("default_color", color)
	letters = size_of_letters
	said = words

static func line(words: String, size_of_letters := 20, color := Look.IVORY) -> Wording:
	return Wording.new(words, size_of_letters, color, false)

static func title(words: String, size_of_letters: int, color: Color, wraps := false) -> Wording:
	var w := Wording.new(words, size_of_letters, color, wraps)
	w.add_theme_font_override("normal_font", Look.title_font())
	return w

static func tip(words: String) -> Wording:
	var w := line(words, 19)
	var font := Look.theme().default_font
	for row in words.split("\n"):
		var wide := font.get_string_size(row, HORIZONTAL_ALIGNMENT_LEFT, -1, w.letters).x + Keywords.of(row).size() * w.letters * 1.4
		w.custom_minimum_size = Vector2(maxf(w.custom_minimum_size.x, ceilf(wide)), w.custom_minimum_size.y + font.get_height(w.letters) + 2.0)
	return w

static func all_in(n: Node, only_visible := false) -> Array:
	return n.find_children("*", "Control", true, false).filter(func(c): return (c is Label or c is Wording) and (not only_visible or c.is_visible_in_tree())).map(func(c): return c.said if c is Wording else c.text)

func height_at(size_of_letters: int) -> int:
	letters = size_of_letters
	return get_content_height()

func _write() -> void:
	text = Keywords.dressed(said.replace("[", "[lb]"))
