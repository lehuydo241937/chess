## The drawn picture behind the menu. Every time the title opens it draws one of those the
## player has unlocked, by chance, and that one stays until the title opens again.
## The pictures are made by tools/cover.
class_name Cover
extends Control

const OF := {"Iron Sovereignty": "iron", "Eldritch Pact": "eldritch", "Dragon Soul": "dragon", "Aether-Mech": "aether"}
const ALL_FOUR := "war"  ## comes with the last faction
const FADE := 0.6

var _name := ""
var _above: TextureRect

static func path(which: String) -> String:
	return "res://scr/ui/cover/%s.webp" % which

## What can turn up for somebody who has these factions.
static func choices(factions: Array) -> Array:
	var out := factions.map(func(f): return OF[f])
	if factions.size() == OF.size():
		out.append(ALL_FOUR)
	return out

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)

func change() -> void:
	_show(choices(Session.unlocked).pick_random())

func shown() -> String:
	return _name

func _show(which: String) -> void:
	if which == _name:
		return
	_name = which
	var t := TextureRect.new()
	t.texture = load(path(which))
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(t)
	var old := _above
	_above = t
	if old == null:
		return
	if Session.instant or not is_inside_tree():
		old.queue_free()
		return
	t.modulate.a = 0.0
	var tween := t.create_tween()
	tween.tween_property(t, "modulate:a", 1.0, FADE).set_trans(Tween.TRANS_SINE)
	tween.tween_callback(old.queue_free)
