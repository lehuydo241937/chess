## Name, action points, mana and faction progress of one side.
class_name SidePlate
extends PanelContainer

class Pips extends Control:
	var filled := 0
	var total := 0
	var color := Color.WHITE
	var diamond := false

	func show_count(n: int, of: int) -> void:
		filled = n
		total = maxi(n, of)
		custom_minimum_size = Vector2(total * (24 if diamond else 15), 22)
		queue_redraw()

	func _draw() -> void:
		for i in total:
			var c := color if i < filled else Color(0, 0, 0, 0.45)
			if diamond:
				var m := Vector2(12 + i * 24, 11)
				var pts := PackedVector2Array([m + Vector2(0, -10), m + Vector2(9, 0), m + Vector2(0, 10), m + Vector2(-9, 0)])
				draw_colored_polygon(pts, c)
				pts.append(pts[0])
				draw_polyline(pts, color, 1.5, true)
			else:
				draw_rect(Rect2(i * 15, 3, 11, 16), c)
				draw_rect(Rect2(i * 15, 3, 11, 16), color, false, 1.0)

var side := 0
var _title := Look.label("", 23, Look.IVORY, true)
var _who := Look.label("", 19, Look.MUTED)
var _ap := Pips.new()
var _mana := Pips.new()
var _mana_text := Look.label("", 21, Look.MANA)
var _cards := Look.label("", 19, Look.MUTED)
var _progress := Look.paragraph("", 19, Look.IVORY)

func _init(which: int) -> void:
	side = which
	custom_minimum_size = Vector2(390, 0)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 4)
	add_child(col)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	col.add_child(head)
	head.add_child(_title)
	_who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_who.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	head.add_child(_who)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	col.add_child(row)
	_ap.color = Look.GOLD
	_ap.diamond = true
	_ap.tooltip_text = "Action points. Moves, cards and most abilities cost 1."
	_ap.mouse_filter = Control.MOUSE_FILTER_STOP
	row.add_child(_ap)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(gap)
	_mana.color = Look.MANA
	_mana.tooltip_text = "Mana for cards. Refills each turn and grows by 1."
	_mana.mouse_filter = Control.MOUSE_FILTER_STOP
	row.add_child(_mana)
	row.add_child(_mana_text)
	col.add_child(_cards)
	col.add_child(_progress)

func refresh(s: GameState, computer: bool) -> void:
	var p := s.players[side]
	var active := s.turn == side and s.winner == -1
	var info: Dictionary = Look.FACTIONS[p.faction]
	_title.text = p.faction
	_title.add_theme_color_override("font_color", info.color.lightened(0.25))
	_who.text = Look.SIDE_NAME[side] + (", computer" if computer else "")
	_who.add_theme_color_override("font_color", Look.SIDE[side])
	_ap.show_count(p.ap if active else 0, GameState.AP_PER_TURN)
	_mana.show_count(p.mana, p.max_mana)
	_mana_text.text = str(p.mana) + (" (+%d)" % p.momentum if p.momentum > 0 else "")
	_cards.text = "%d in hand, %d in deck" % [p.hand.size(), p.deck.size()]
	_progress.text = _describe(s, p)
	_progress.visible = _progress.text != ""
	add_theme_stylebox_override("panel", Look.box(Color(Look.PANEL, 0.94), Look.SIDE[side] if active else Look.LINE, 2 if active else 1, 10, 14))
	modulate.a = 1.0 if active else 0.82

func _describe(s: GameState, p: PlayerState) -> String:
	var out: Array[String] = []
	match p.faction:
		"Iron Sovereignty":
			if p.tier < 3:
				out.append("Technology %d of 3, research %d/%d" % [p.tier, p.research, GameState.TIER_AT[p.tier]])
			else:
				out.append("Technology complete")
		"Eldritch Pact":
			if not p.respawns.is_empty():
				out.append("%d host%s returning" % [p.respawns.size(), "" if p.respawns.size() == 1 else "s"])
		"Dragon Soul":
			var k := s.king_of(side)
			if k != null and k.form == "egg":
				out.append("The egg hatches in %d turn%s" % [k.timer, "" if k.timer == 1 else "s"])
			elif p.dragon_eye:
				out.append("Every hero is a dragon")
		"Aether-Mech":
			var roles := {}
			for u in s.units.values():
				if u.side == side and u.form == "hero" and u.base != "King":
					roles[u.role] = true
			if s.king_of(side) != null and s.king_of(side).form == "megamech":
				out.append("MegaMech: %d of 4 parts" % s.king_of(side).parts.size())
			else:
				out.append("MegaMech crew: %d of 3 roles" % mini(3, roles.size()))
	return "\n".join(out)
