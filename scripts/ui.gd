## Everything drawn on top of the board during a match.
class_name GameUI
extends CanvasLayer

signal curtain_closed

const SECTIONS := ["home", "left", "right", "back"]

var overlay := Overlay.new()
var title_card := TitleCard.new()

var _world: MatchMonitor
var _root := Control.new()
var _plates: Array[SidePlate] = []
var _turn := Look.label("", 34, Look.IVORY, true)
var _warning := Look.label("", 24, Look.BAD)
var _hand := HandView.new()
var _end: Button
var _unit_panel := PanelContainer.new()
var _unit_box := VBoxContainer.new()
var _unit_title := ""
var _hovered: UnitState
var _log := RichTextLabel.new()
var _sections := PanelContainer.new()
var _section_row := HBoxContainer.new()
var _toast := Look.label("", 26, Look.IVORY)
var _toast_box := PanelContainer.new()
var _toast_tween: Tween
var _announce := Look.label("", 74, Look.IVORY, true)
var _hint := Look.label("", 22, Look.IVORY)
var _show_spot := Control.new()
var _curtain := ColorRect.new()
var _curtain_title := Look.label("", 58, Look.IVORY, true)
var _dialog: Control
var _result := ""

func setup(world: MatchMonitor) -> void:
	_world = world
	overlay.world = world
	_root.theme = Look.theme()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_root.add_child(overlay)
	_build_top()
	_build_log()
	_build_unit_panel()
	_build_hand()
	_build_sections()
	_build_messages()
	_root.add_child(title_card)
	_build_curtain()

# --- Building ------------------------------------------------------------

func _put(node: Control, preset: int, offset: Rect2) -> void:
	_root.add_child(node)
	node.set_anchors_preset(preset)
	node.offset_left = offset.position.x
	node.offset_top = offset.position.y
	node.offset_right = offset.end.x
	node.offset_bottom = offset.end.y

func _build_top() -> void:
	for side in 2:
		var plate := SidePlate.new(side)
		_plates.append(plate)
		if side == 0:
			_put(plate, Control.PRESET_TOP_LEFT, Rect2(18, 16, 390, 0))
		else:
			_put(plate, Control.PRESET_TOP_RIGHT, Rect2(-408, 16, 390, 0))
	var col := VBoxContainer.new()
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_theme_constant_override("separation", 0)
	_put(col, Control.PRESET_CENTER_TOP, Rect2(-420, 14, 840, 90))
	for l in [_turn, _warning]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_shadow(l)
		col.add_child(l)

func _shadow(l: Label) -> void:
	l.add_theme_color_override("font_outline_color", Color(0.03, 0.04, 0.09, 0.85))
	l.add_theme_constant_override("outline_size", 8)

func _build_log() -> void:
	var menu := Look.button("Menu", open_pause, 21, 100)
	_put(menu, Control.PRESET_BOTTOM_LEFT, Rect2(18, -62, 100, 44))
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.mouse_filter = Control.MOUSE_FILTER_PASS
	_log.add_theme_font_size_override("normal_font_size", 18)
	_log.add_theme_stylebox_override("normal", Look.box(Color(Look.INK, 0.62), Color.TRANSPARENT, 0, 8, 10))
	_log.visible = false
	_put(_log, Control.PRESET_BOTTOM_LEFT, Rect2(18, -292, 330, 220))

func _build_unit_panel() -> void:
	_unit_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_put(_unit_panel, Control.PRESET_TOP_RIGHT, Rect2(-408, 190, 390, 0))
	_unit_box.add_theme_constant_override("separation", 6)
	_unit_panel.add_child(_unit_box)
	_unit_panel.visible = false

func _build_hand() -> void:
	_put(_hand, Control.PRESET_CENTER_BOTTOM, Rect2(-560, -300, 1120, 300))
	_hand.picked.connect(func(card): _world.pick_card(card))
	_hand.dropped.connect(func(at): _world.drop_card(at))
	_end = Look.button("End turn", func(): _world.end_turn(), 28, 210)
	_end.add_theme_font_override("font", Look.title_font())
	_end.tooltip_text = "Enter"
	_put(_end, Control.PRESET_BOTTOM_RIGHT, Rect2(-228, -96, 210, 78))

func _build_sections() -> void:
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	var title := Look.label("Which land?", 26, Look.IVORY, true)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(title)
	_section_row.add_theme_constant_override("separation", 12)
	_section_row.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_child(_section_row)
	_sections.add_child(col)
	_sections.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_put(_sections, Control.PRESET_CENTER_BOTTOM, Rect2(0, -470, 0, 0))
	_sections.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_sections.visible = false

func _build_messages() -> void:
	_toast_box.add_child(_toast)
	_toast_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_put(_toast_box, Control.PRESET_CENTER_BOTTOM, Rect2(0, -372, 0, 0))
	_toast_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_toast_box.modulate.a = 0.0
	_announce.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_announce.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_shadow(_announce)
	_announce.modulate.a = 0.0
	_put(_announce, Control.PRESET_CENTER, Rect2(-700, -190, 1400, 120))
	_shadow(_hint)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_root.add_child(_hint)
	_put(_show_spot, Control.PRESET_CENTER_LEFT, Rect2(60, -230, 240, 344))
	_show_spot.mouse_filter = Control.MOUSE_FILTER_IGNORE

func _build_curtain() -> void:
	_curtain.color = Color(0.045, 0.055, 0.10, 1.0)
	_put(_curtain, Control.PRESET_FULL_RECT, Rect2())
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 26)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	_curtain.add_child(col)
	_curtain_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(_curtain_title)
	var note := Look.label("The cards stay hidden until you are ready.", 26, Look.MUTED)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(note)
	var go := Look.button("Show my hand", close_curtain, 30, 300)
	go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	col.add_child(go)
	_curtain.visible = false

# --- Refreshing ----------------------------------------------------------

func refresh() -> void:
	var s := _world.state
	if s == null:
		return
	for plate in _plates:
		plate.refresh(s, _world.is_computer(plate.side))
	var side := s.turn
	var over := s.winner != -1 or s.is_draw
	if over:
		_turn.text = "Draw" if s.is_draw else "%s wins" % Look.SIDE_NAME[s.winner]
	elif _world.is_computer(side):
		_turn.text = "Turn %d: %s is thinking" % [s.turn_number, Look.SIDE_NAME[side]]
	else:
		_turn.text = "Turn %d: %s to move" % [s.turn_number, Look.SIDE_NAME[side]]
	_turn.add_theme_color_override("font_color", Look.SIDE[side].lightened(0.35))
	_warning.text = "Your King can be taken next turn!" if not over and not _world.is_computer(side) and not _world.busy and s.king_threatened(side) else ""
	_refresh_hand()
	_refresh_sections()
	_refresh_unit()
	var mine := _world.may_act()
	_end.disabled = not mine
	var idle: bool = mine and s.players[side].ap == 0
	_end.add_theme_stylebox_override("normal", Look.box(Color("5a4312") if idle else Look.RAISED, Look.GOLD if mine else Look.LINE, 3 if idle else 2, 10, 12))

func _refresh_hand() -> void:
	var s := _world.state
	var side := _world.viewer
	var hidden: bool = curtain_is_up() or _world.is_computer(side)
	_hand.set_cards([] if hidden else s.players[side].hand, s.players[side].faction)
	var mine := _world.may_act() and s.turn == side
	_hand.set_state(func(card): return not mine or not CardRules.options(s, card).is_empty(), _world.tool.get("card", ""))

func _refresh_sections() -> void:
	var keys := section_choices()
	_sections.visible = not keys.is_empty()
	for b in _section_row.get_children():
		_section_row.remove_child(b)
		b.queue_free()
	for key in keys:
		_section_row.add_child(Look.button(_section_name(key), _world.pick_section.bind(key), 23, 190))

## Left and right as seen by the player on screen; the rules count from White's side.
func _section_name(key: String) -> String:
	var p := _world.state.players[_world.viewer]
	var place: String = {"home": "your half", "back": "behind you",
		"left": "on your left" if _world.viewer == 0 else "on your right",
		"right": "on your right" if _world.viewer == 0 else "on your left"}[key]
	if p.sections.has(key):
		return "Deepen " + place
	return "Claim your half" if key == "home" else "New board " + place

func section_choices() -> Array:
	var card: String = _world.tool.get("card", "")
	if card == "" or GameData.cards[card].target != "section" or not _world.may_act():
		return []
	var open := CardRules.options(_world.state, card).map(func(a): return a.section)
	return SECTIONS.filter(func(k): return k in open)

func hover(u: UnitState, action: Dictionary) -> void:
	_hovered = u
	_refresh_unit()
	_show_hint(u, action)

## Small text at the pointer: what a click here would do.
func _show_hint(u: UnitState, action: Dictionary) -> void:
	_hint.text = ""
	if action.is_empty():
		return
	var s := _world.state
	match action.t:
		"move":
			var by: UnitState = s.units[action.id]
			if u != null and u.side != by.side:
				var n := s.damage_of(by)
				if u.is_bare_king():
					_hint.text = "Take the King"
				elif u.shield + u.armor + (u.hp if u.parts.is_empty() else 99) <= n:
					_hint.text = "%d damage, kills" % n
				else:
					_hint.text = "%d damage" % n
		"skill":
			_hint.text = GameData.skills[action.skill].name
		"card":
			_hint.text = "%d mana" % CardRules.cost(action.card, u)
			if u != null and GameData.cards[action.card].target == "ally_rite":
				var role: String = GameData.cards[action.card].role
				var size := GameData.size_text(GameData.shape(u.faction, u.base, role, u.side))
				_hint.text = "%s%s, %s" % [GameData.hero(u.faction, u.base, role).name, "" if size == "" else ", %s squares" % size, _hint.text]

func _process(_delta: float) -> void:
	if _hint.text != "":
		_hint.position = _root.get_local_mouse_position() + Vector2(22, -44)

# --- The piece panel -----------------------------------------------------

func _refresh_unit() -> void:
	var s := _world.state
	var u: UnitState = s.units.get(_world.selected)
	if u == null and _hovered != null:
		u = s.units.get(_hovered.id)
	_unit_title = u.title() if u != null else ""
	_unit_panel.visible = u != null
	for c in _unit_box.get_children():
		_unit_box.remove_child(c)
		c.queue_free()
	if u == null:
		return
	_unit_panel.offset_top = _plates[1].get_combined_minimum_size().y + 34
	_unit_panel.add_theme_stylebox_override("panel", Look.box(Color(Look.PANEL, 0.95), Look.SIDE[u.side].darkened(0.2), 1, 10, 14))
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	_unit_box.add_child(head)
	head.add_child(Look.picture(Look.unit_art(u), 104))
	var names := VBoxContainer.new()
	names.add_theme_constant_override("separation", 0)
	names.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(names)
	var title := Look.label(u.title(), 25, Look.IVORY, true)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	names.add_child(title)
	names.add_child(Look.label("%s, %s" % [Look.SIDE_NAME[u.side], _kind(u)], 19, Look.SIDE[u.side]))
	if u.offsets.size() > 1 and u.form != "helling":
		names.add_child(Look.label("Covers %s squares" % GameData.size_text(u.offsets), 19, Look.MUTED))
	names.add_child(Look.label(_numbers(s, u), 21, Look.GOLD))
	for line in _conditions(s, u):
		_unit_box.add_child(Look.paragraph(line[0], 19, line[1]))
	for card in u.items + u.slots:
		var d: Dictionary = GameData.cards[card]
		if d.type != "Trap" or u.side == _world.viewer:
			_unit_box.add_child(Look.paragraph("%s: %s" % [d.name, d.text], 18, Look.TYPE_COLOR[d.type].lightened(0.3)))
	var act: bool = _world.may_act() and u.side == s.turn and u.id == _world.selected
	for skill in s.skill_list(u):
		_unit_box.add_child(_skill_button(skill, act))

func _kind(u: UnitState) -> String:
	match u.form:
		"hero": return "%s %s" % [u.base.to_lower(), u.role.to_lower()]
		"normal": return "plain piece" if u.items.is_empty() and u.slots.is_empty() else "upgraded piece"
		"thrall": return "infected piece"
		"helling", "husk": return "spawn"
	return "King"

func _numbers(s: GameState, u: UnitState) -> String:
	var out := "HP %d of %d" % [u.hp, u.max_hp]
	if u.form != "egg" and not (u.form == "hero" and MoveFunctions.is_rooted(u)):
		out += "   Damage %d" % s.damage_of(u)
	return out

func _conditions(s: GameState, u: UnitState) -> Array:
	var out: Array = []
	if u.armor > 0:
		var line := "%s: %d left" % ["Shell" if u.form == "egg" else "Scales", u.armor]
		if s.players[1 - u.side].faction == "Eldritch Pact":
			line += ". Infection eats them too."
		out.append([line, Look.GOLD])
	for part in u.parts:
		var line := "%s part: %d of %d HP" % [part.role, part.hp, part.max]
		if part.trap != "" and u.side == _world.viewer:
			line += ", " + GameData.cards[part.trap].name
		out.append([line, Look.GOLD])
	if u.shield > 0:
		out.append(["Shield %d until its next turn" % u.shield, Color("d8f6ff")])
	if u.form == "egg":
		out.append(["Hatches in %d turn%s. It cannot move." % [u.timer, "" if u.timer == 1 else "s"], Look.GOLD])
	if u.infection > 0:
		out.append(["Infected %d of %d. At %d it changes sides." % [u.infection, s.infection_limit(u), s.infection_limit(u)], Look.SPORE])
	if u.stunned > 0:
		out.append(["Stunned", Color("9fe8ff")])
	if u.next_bonus > 0:
		out.append(["Next attack +%d damage" % u.next_bonus, Look.GOLD])
	if u.evolved:
		out.append(["Evolved: +1 HP, damage and ability power", Color("53f0ff")])
	elif u.faction == "Aether-Mech" and u.form == "hero" and u.base != "King":
		out.append(["Scrap %d of 3 to evolve" % u.scrap, Color("53f0ff")])
	if u.form == "hero":
		out.append([Look.KING_PERK[u.role] if u.base == "King" else Look.ROLE_PERK[u.role], Look.MUTED])
		out.append([Look.BASE_PERK[u.base], Look.MUTED])
		if s.is_host(u):
			out.append(["Virus host: infects whoever kills it%s." % (" and returns once" if u.lives > 0 else ""), Look.SPORE])
		elif MoveFunctions.is_rooted(u):
			out.append(["A living structure. It cannot move.", Look.SPORE])
	elif u.form == "normal" and u.base != "King":
		out.append(["Dies to any hit. A hero rite makes it stronger.", Look.MUTED])
		var sizes: Array[String] = []
		for role in GameData.pieces[u.faction][u.base]:
			var size := GameData.size_text(GameData.shape(u.faction, u.base, role, u.side))
			if size != "":
				sizes.append("%s %s" % [role, size])
		if not sizes.is_empty():
			out.append(["Big heroes: %s squares. Your pieces step aside, enemies do not." % ", ".join(sizes), Look.MUTED])
	if u.side == s.turn and u.acted and u.form != "egg":
		out.append(["Already moved this turn", Look.MUTED])
	return out

func _skill_button(skill: Dictionary, act: bool) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.disabled = not act or skill.why_not != ""
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var chosen: bool = _world.tool.get("skill", "") == skill.id
	if chosen:
		b.add_theme_stylebox_override("normal", Look.box(Look.RAISED, Look.SPORE, 2, 8, 12))
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 0)
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	col.offset_left = 12
	col.offset_right = -12
	col.offset_top = 7
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(col)
	var top := HBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(top)
	var title := Look.label(skill.name, 21, Look.IVORY if not b.disabled else Look.MUTED, true)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	top.add_child(Look.label("%d AP" % skill.ap, 19, Look.GOLD))
	var note: String = "Choose a target" if chosen else skill.text
	if act and skill.why_not != "":
		note += "\n" + skill.why_not
	var text := Look.paragraph(note, 18, Look.IVORY if not b.disabled else Look.MUTED)
	col.add_child(text)
	var rows := ceili(Look.theme().default_font.get_string_size(skill.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x / 315.0) if not chosen else 1
	if act and skill.why_not != "":
		rows += 1
	b.custom_minimum_size = Vector2(0, 46 + rows * 22)
	b.pressed.connect(func(): _world.pick_skill(skill.id))
	return b

# --- Messages ------------------------------------------------------------

func say(text: String, side: int) -> void:
	_log.visible = true
	_log.append_text(("" if _log.get_parsed_text().is_empty() else "\n") + "[color=#%s]%s[/color]" % [Look.SIDE[side].lightened(0.35).to_html(false), text])
	if _log.get_paragraph_count() > 90:
		_log.remove_paragraph(0)
	# Only as tall as its text, growing upwards, so it covers little of the board.
	_log.offset_top = _log.offset_bottom - minf(220, _log.get_content_height() + 20)

func toast(text: String) -> void:
	_toast.text = text
	_toast_box.reset_size()
	if Session.instant:
		return
	if _toast_tween != null:
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_property(_toast_box, "modulate:a", 1.0, 0.12)
	_toast_tween.tween_interval(2.0)
	_toast_tween.tween_property(_toast_box, "modulate:a", 0.0, 0.5)

func announce(text: String, side: int) -> void:
	_announce.text = text
	_announce.add_theme_color_override("font_color", Look.SIDE[side].lightened(0.3))
	if Session.instant:
		return
	var t := create_tween().set_speed_scale(Session.speed)
	t.tween_property(_announce, "modulate:a", 1.0, 0.15)
	t.tween_interval(0.55)
	t.tween_property(_announce, "modulate:a", 0.0, 0.35)

## Puts the title of a transformation scene up and the rest away; 0 is normal, 1 the scene.
func show_title(amount: float) -> void:
	title_card.show_up(amount)
	for n: Control in [overlay, _hand, _end, _unit_panel, _log, _turn, _warning, _hint] + _plates:
		n.modulate.a = 1.0 - amount
	if amount == 0.0:
		refresh()

## Shows a card at the side of the board for a moment.
func show_card(card: String, faction: String, face_down: bool) -> void:
	if Session.instant:
		return
	var v := CardView.new(card, faction, face_down)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.pivot_offset = CardView.SIZE / 2
	v.scale = Vector2.ONE * 0.5
	v.modulate.a = 0.0
	_show_spot.add_child(v)
	var t := create_tween().set_speed_scale(Session.speed)
	t.tween_property(v, "modulate:a", 1.0, 0.12)
	t.parallel().tween_property(v, "scale", Vector2.ONE * 1.15, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_interval(0.75)
	await t.finished
	var out := create_tween().set_speed_scale(Session.speed)
	out.tween_property(v, "modulate:a", 0.0, 0.25)
	out.tween_callback(v.queue_free)

# --- Curtain, result and pause -------------------------------------------

func raise_curtain(side: int) -> void:
	_curtain_title.text = "%s, it is your turn" % Look.SIDE_NAME[side]
	_curtain_title.add_theme_color_override("font_color", Look.SIDE[side].lightened(0.2))
	_curtain.visible = true
	_hand.set_cards([], "")

func close_curtain() -> void:
	_curtain.visible = false
	refresh()
	curtain_closed.emit()

func curtain_is_up() -> bool:
	return _curtain.visible

## A window is open that the board must not react behind.
func is_blocking() -> bool:
	return _curtain.visible or _dialog != null

func show_result() -> void:
	var s := _world.state
	if s.is_draw:
		_result = "Draw"
	else:
		_result = "%s wins" % Look.SIDE_NAME[s.winner]
	refresh()
	if Session.instant:
		return
	var lost: bool = s.winner != -1 and _world.is_computer(s.winner) and not _world.is_computer(1 - s.winner)
	Sound.play("lose" if lost else "win")
	var text := "%d turns were not enough." % GameState.DRAW_TURN if s.is_draw else "The %s King fell on turn %d." % [Look.SIDE_NAME[1 - s.winner], s.turn_number]
	_open_dialog(_result, Look.GOLD if s.is_draw else Look.SIDE[s.winner], text, [
		["Play again", _restart], ["Look at the board", close_dialog], ["Main menu", _to_menu]])

func open_pause() -> void:
	if _dialog != null or curtain_is_up():
		return
	_open_dialog("Paused", Look.IVORY, "", [
		["Continue", close_dialog], ["How to play", _open_page.bind("help")], ["Settings", _open_page.bind("settings")],
		["Restart match", _restart], ["Main menu", _to_menu]])

func _open_page(page: String) -> void:
	close_dialog()
	var panel: PanelContainer = HelpPanel.new() if page == "help" else SettingsPanel.new()
	panel.closed.connect(func():
		close_dialog()
		open_pause())
	_dialog = _dimmed(panel)

func _open_dialog(title: String, color: Color, text: String, choices: Array) -> void:
	close_dialog()
	var panel := PanelContainer.new()
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(460, 0)
	col.add_theme_constant_override("separation", 12)
	panel.add_child(col)
	var head := Look.label(title, 48, color.lightened(0.15), true)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(head)
	if text != "":
		var line := Look.paragraph(text, 24, Look.MUTED)
		line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(line)
	for c in choices:
		col.add_child(Look.button(c[0], c[1], 26))
	_dialog = _dimmed(panel)

func _dimmed(panel: Control) -> Control:
	var shade := ColorRect.new()
	shade.color = Color(0.02, 0.03, 0.06, 0.62)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.add_child(center)
	center.add_child(panel)
	_root.add_child(shade)
	return shade

func close_dialog() -> void:
	if _dialog != null:
		_dialog.queue_free()
		_dialog = null

func _restart() -> void:
	get_tree().change_scene_to_file("res://scenes/world.tscn")

func _to_menu() -> void:
	get_tree().change_scene_to_file("res://scenes/menu.tscn")

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if _dialog != null:
			if _world.state.winner == -1:
				close_dialog()
		elif _world.selected != 0 or not _world.tool.is_empty():
			_world.cancel()
		else:
			open_pause()

# --- What is on screen, for the tests ------------------------------------

func hand_shown() -> Array:
	return _hand.shown()

func unit_title() -> String:
	return _unit_title

func turn_text() -> String:
	return _turn.text

func warning_text() -> String:
	return _warning.text

func result_text() -> String:
	return _result

func log_text() -> String:
	return _log.get_parsed_text()

func unit_text() -> String:
	var out: Array[String] = []
	for l in _unit_box.find_children("*", "Label", true, false):
		out.append(l.text)
	return "\n".join(out)

func point_at_card(i: int) -> void:
	_hand.point_at(i)

func card_top(i: int) -> float:
	return _hand.top_of(i)

func card_is_dim(i: int) -> bool:
	return _hand.is_dim(i)

## Which card is lifted, or -1.
func card_pointed_at() -> int:
	return _hand.pointed_at()

## The middle of a card as it lies in the hand, on screen.
func card_spot(i: int) -> Vector2:
	return _hand.spot_of(i)

func log_box() -> Rect2:
	return _log.get_global_rect()
