## What the end of a match has opened: the cover of the faction, its sign and its name.
class_name UnlockView
extends PanelContainer

const SIZE := Vector2(576, 324)

func _init(faction: String) -> void:
	size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	add_theme_stylebox_override("panel", Dress.frame(faction, 0.30, 12.0))
	var cover := TextureRect.new()
	cover.texture = load(Cover.path(Cover.OF[faction]))
	cover.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	cover.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	cover.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	cover.custom_minimum_size = SIZE
	add_child(cover)
	var shade := TextureRect.new()
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.colors = PackedColorArray([Color(0.03, 0.03, 0.06, 0.0), Color(0.03, 0.03, 0.06, 0.92)])
	g.fill_from = Vector2(0, 0.55)
	g.fill_to = Vector2(0, 1)
	shade.texture = g
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	add_child(shade)
	var open := Look.picture(Dress.path(Dress.NONE, "unlock"), 104)
	open.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	open.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	add_child(open)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.size_flags_vertical = Control.SIZE_SHRINK_END
	row.add_theme_constant_override("separation", 14)
	row.add_child(Look.picture(Dress.path(faction, "emblem"), 74))
	var name_label := Look.label(faction, 38, Dress.accent(faction), true)
	name_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(name_label)
	add_child(row)
