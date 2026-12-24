## Who plays what: emblem, faction, action points and progress of one side, with its mana set
## into the rim.
class_name SidePlate
extends PanelContainer

const RIM := 40.0

## Action points as cut stones.
class Stones extends Control:
	var filled := 0
	var total := 0

	func show_count(n: int, of: int) -> void:
		filled = n
		total = maxi(n, of)
		custom_minimum_size = Vector2(total * 25 + 4, 32)
		queue_redraw()

	func _draw() -> void:
		for i in total:
			draw_texture_rect(Dress.picture(Dress.NONE, "ap" if i < filled else "ap_empty"), Rect2(i * 25 - 3, 0, 33, 33), false)

var side := 0
## At the bottom of the screen and large, or at the top and small.
var near := true:
	set(value):
		near = value
		_shape()

var _emblem := Look.picture(Dress.path(Dress.NONE, "emblem"), 92)
var _title := Look.label("", 23, Look.IVORY, true)
var _who := Look.label("", 18, Look.MUTED)
var _ap := Stones.new()
var _progress := Look.label("", 18, Look.IVORY)
var _rim := ManaRim.new()
var _skin := ""

func _init(which: int) -> void:
	side = which
	mouse_filter = Control.MOUSE_FILTER_STOP
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	add_child(row)
	row.add_child(_emblem)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", -1)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(col)
	col.add_child(_title)
	col.add_child(_who)
	_ap.tooltip_text = "Action points. Moves, cards and most abilities cost 1."
	_ap.mouse_filter = Control.MOUSE_FILTER_STOP
	_ap.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	col.add_child(_ap)
	col.add_child(_progress)
	# The rim lies on the frame, outside of what the container arranges.
	var free := Control.new()
	free.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(free)
	free.add_child(_rim)
	resized.connect(_shape)

func _shape() -> void:
	custom_minimum_size = Vector2(388 if near else 330, 0)
	var e := 92.0 if near else 66.0
	_emblem.custom_minimum_size = Vector2(e, e)
	_title.add_theme_font_size_override("font_size", 24 if near else 20)
	_who.add_theme_font_size_override("font_size", 18 if near else 17)
	_rim.size = Vector2(size.x - 56.0, RIM)
	_rim.global_position = global_position + Vector2(28.0, 7.0 - RIM / 2.0 if near else size.y - 7.0 - RIM / 2.0)

func refresh(s: GameState, computer: bool) -> void:
	var p := s.players[side]
	var active := s.turn == side and s.winner == -1
	if p.faction != _skin:
		_skin = p.faction
		_emblem.texture = Dress.picture(_skin, "emblem")
		_title.text = _skin
		_title.add_theme_color_override("font_color", Dress.accent(_skin))
	_who.text = Look.SIDE_NAME[side] + (", computer" if computer else "")
	_who.add_theme_color_override("font_color", Look.SIDE[side])
	_ap.show_count(p.ap if active else 0, GameState.AP_PER_TURN)
	_rim.show_mana(p.faction, p.mana, p.max_mana)
	_rim.tooltip_text = "%s: %d of %d mana%s.\nCards cost mana. It refills each turn and grows by 1." % [Dress.SETS[_skin].mana, p.mana, p.max_mana, ", +%d next turn" % p.momentum if p.momentum > 0 else ""]
	_progress.text = _describe(s, p)
	_progress.visible = _progress.text != ""
	var frame := Dress.frame(_skin, 0.34 if near else 0.28, 24.0 if near else 18.0)
	frame.tint = Color.WHITE if active else Color(0.72, 0.72, 0.76)
	frame.content_margin_top = 30.0 if near else 16.0
	frame.content_margin_bottom = 18.0 if near else 26.0
	add_theme_stylebox_override("panel", frame)

func _describe(s: GameState, p: PlayerState) -> String:
	match p.faction:
		"Iron Sovereignty":
			if p.tier < 3:
				return "Technology %d of 3, research %d/%d" % [p.tier, p.research, GameState.TIER_AT[p.tier]]
			return "Technology complete"
		"Eldritch Pact":
			var broods := 0
			for u in s.units.values():
				broods += int(u.side == side and u.form in ["helling", "husk"])
			var out := "%d spawn on the board" % broods
			if not p.respawns.is_empty():
				out += ", %d host%s returning" % [p.respawns.size(), "" if p.respawns.size() == 1 else "s"]
			return out
		"Dragon Soul":
			var k := s.king_of(side)
			if k != null and k.form == "egg":
				return "The egg hatches in %d turn%s" % [k.timer, "" if k.timer == 1 else "s"]
			if p.dragon_eye:
				return "Every hero is a dragon"
			return "The dragon has hatched" if k != null and k.form == "dragon" else "No egg yet"
		"Aether-Mech":
			var roles := {}
			for u in s.units.values():
				if u.side == side and u.form == "hero" and u.base != "King":
					roles[u.role] = true
			if s.king_of(side) != null and s.king_of(side).form == "megamech":
				return "MegaMech: %d of 4 parts" % s.king_of(side).parts.size()
			return "MegaMech crew: %d of 3 roles" % mini(3, roles.size())
	return ""

# --- For the tests -------------------------------------------------------

func mana_shown() -> Array:
	return [_rim.full, _rim.total]

func mana_picture() -> String:
	return Dress.path(_rim.faction, "mana")
