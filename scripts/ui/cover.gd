## The drawn cover pictures behind the menu. On the title they take turns; elsewhere one stays.
## They are made by tools/cover.
class_name Cover
extends Control

const TITLE := ["war", "iron", "eldritch", "dragon", "aether"]
const OF := {"Iron Sovereignty": "iron", "Eldritch Pact": "eldritch", "Dragon Soul": "dragon", "Aether-Mech": "aether"}
const HOLD := 14.0  ## seconds before the next one
const FADE := 1.6

var _name := ""
var _time := 0.0
var _turning := false
var _above: TextureRect

static func path(which: String) -> String:
	return "res://scr/ui/cover/%s.webp" % which

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)

## Lets the pictures of the title follow each other.
func take_turns() -> void:
	_turning = true
	_time = 0.0
	if _name == "":
		_show(TITLE[0])

## Shows one picture and keeps it.
func hold(which: String) -> void:
	_turning = false
	_show(which)

func shown() -> String:
	return _name

func pass_time(seconds: float) -> void:
	if not _turning:
		return
	_time += seconds
	if _time >= HOLD:
		_time = 0.0
		_show(TITLE[(TITLE.find(_name) + 1) % TITLE.size()])

func _process(delta: float) -> void:
	pass_time(delta)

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
