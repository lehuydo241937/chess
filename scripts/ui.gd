## Everything drawn on top of the board during a match.
class_name GameUI
extends CanvasLayer

signal curtain_closed

const SECTIONS := ["home", "left", "right", "back"]

const EDGE := 16.0
const MEDAL := 66.0  ## size of the round buttons
## Lifted cards lie above most things, but a window lies above them, and the curtain above all.
const OVER_CARDS := 60
## The hint lies on the resting cards, but a card that is read lies on the hint.
const ON_CARDS := 19
const OVER_ALL := 80

var overlay := Overlay.new()
var title_card := TitleCard.new()
var timeline := Timeline.new()
var panel := PiecePanel.new()
var coach := Coach.new()
var tip := HintBar.new()

var _world: MatchMonitor
var _root := Control.new()
var _skin := ""
var _plates: Array[SidePlate] = []
var _decks: Array[DeckPile] = []
var _warning := Look.label("", 21, Look.IVORY)
var _warning_box := PanelContainer.new()
var _hand := HandView.new()
var _end: Button
var _pause: Button
var _undo: Button
var _hovered: UnitState
var _sections := PanelContainer.new()
var _section_row := HBoxContainer.new()
var _toast := Look.label("", 26, Look.IVORY)
var _toast_box := PanelContainer.new()
var _toast_tween: Tween
var _announce := Look.label("", 74, Look.IVORY, true)
var _hint := Look.label("", 22, Look.IVORY)
## The match after a click on the square under the pointer, or null.
var _then: GameState
## The same, only while a Hero rite points at a piece.
var _after: GameState
## The pointer has to rest this long on land before it explains itself.
const LAND_REST := 0.5
## Seconds the pointer has rested on one square; below 0 when that has been dealt with.
var _rest := 0.0
var _show_spot := Control.new()
var _curtain := ColorRect.new()
var _curtain_title := Look.label("", 58, Look.IVORY, true)
var _curtain_sign: TextureRect
var _dialog: Control
var _deck_view: DeckView
var _result := ""
var _choices := {}  ## text on a button of the open window -> what it does

func setup(world: MatchMonitor) -> void:
	_world = world
	overlay.world = world
	_root.theme = Look.theme()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	_root.add_child(overlay)
	_build_sides()
	_build_hand()
	_build_top()
	_build_panel()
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

## Both sides have a plate and a deck. The player on screen has theirs at the bottom.
func _build_sides() -> void:
	for side in 2:
		var plate := SidePlate.new(side)
		_plates.append(plate)
		_root.add_child(plate)
		var deck := DeckPile.new()
		deck.pressed.connect(open_deck.bind(side))
		_decks.append(deck)
		_root.add_child(deck)

func _place_sides() -> void:
	for side in 2:
		var near: bool = side == _world.viewer
		var plate := _plates[side]
		plate.near = near
		var box := plate.custom_minimum_size
		plate.set_anchors_preset(Control.PRESET_BOTTOM_LEFT if near else Control.PRESET_TOP_LEFT)
		plate.offset_left = EDGE
		plate.offset_right = EDGE + box.x
		plate.offset_top = -EDGE - box.y if near else EDGE - 4.0
		plate.offset_bottom = plate.offset_top + box.y
		var deck := _decks[side]
		deck.near = near
		deck.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT if near else Control.PRESET_TOP_LEFT)
		var wide := deck.custom_minimum_size
		deck.position = Vector2(_root.size.x - EDGE - 214.0 - wide.x - 14.0, _root.size.y - EDGE - wide.y) if near else Vector2(EDGE + plate.custom_minimum_size.x + 14.0, EDGE + 6.0)
		deck.size = wide

func _build_top() -> void:
	_put(timeline, Control.PRESET_CENTER_TOP, Rect2(-Timeline.SIZE.x / 2.0, 4, Timeline.SIZE.x, Timeline.SIZE.y))
	timeline.pointed.connect(func(cells): _world.board.mark("past", cells))
	_pause = _medal(open_pause, "tap")
	_pause.tooltip_text = "Pause (Esc)"
	_put(_pause, Control.PRESET_TOP_RIGHT, Rect2(-EDGE - MEDAL, EDGE - 10, MEDAL, MEDAL))

## A round button that is only a picture.
func _medal(pressed: Callable, way: String) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.expand_icon = true
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for look in ["normal", "hover", "pressed", "disabled", "focus"]:
		b.add_theme_stylebox_override(look, StyleBoxEmpty.new())
	b.add_theme_color_override("icon_hover_color", Color(1.35, 1.35, 1.35))
	b.add_theme_color_override("icon_pressed_color", Color(0.75, 0.75, 0.75))
	b.add_theme_color_override("icon_disabled_color", Color(0.45, 0.45, 0.52, 0.55))
	Look.touchable(b)
	b.pressed.connect(func():
		Sound.press(way, b)
		pressed.call())
	return b

func _shadow(l: Label) -> void:
	l.add_theme_color_override("font_outline_color", Color(0.03, 0.04, 0.09, 0.85))
	l.add_theme_constant_override("outline_size", 8)

func _build_panel() -> void:
	_put(panel, Control.PRESET_TOP_RIGHT, Rect2(-EDGE - PiecePanel.WIDE, EDGE + 62, PiecePanel.WIDE, 0))
	panel.skill_picked.connect(func(id): _world.pick_skill(id))
	panel.pointed.connect(func(entry): _world.show_area(entry))

func _build_hand() -> void:
	_put(_hand, Control.PRESET_CENTER_BOTTOM, Rect2(-544, -300, 1088, 300))
	_hand.picked.connect(func(card): _world.pick_card(card))
	_hand.dropped.connect(func(at): _world.drop_card(at))
	_end = Look.button("End turn", func(): _world.end_turn(), 28, 214)
	_end.add_theme_font_override("font", Look.title_font())
	_end.tooltip_text = "Enter"
	_put(_end, Control.PRESET_BOTTOM_RIGHT, Rect2(-EDGE - 214, -EDGE - 88, 214, 88))
	_undo = _medal(func(): _world.undo(), "back")
	_put(_undo, Control.PRESET_BOTTOM_RIGHT, Rect2(-EDGE - 107 - MEDAL / 2.0, -EDGE - 94 - MEDAL, MEDAL, MEDAL))
	_warning.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_warning.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_warning_box.add_child(_warning)
	_warning_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_warning_box.add_theme_stylebox_override("panel", Look.box(Color(0.30, 0.05, 0.05, 0.92), Look.BAD, 2, 8, 9))
	_warning_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_put(_warning_box, Control.PRESET_BOTTOM_RIGHT, Rect2(-EDGE - 214, -EDGE - 100, 214, 0))
	_warning_box.visible = false

func _build_sections() -> void:
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	var title := Look.label("Choose your land", 26, Look.IVORY, true)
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
	_put(_toast_box, Control.PRESET_CENTER_BOTTOM, Rect2(0, -CardView.SIZE.y - 32, 0, 0))
	_toast_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_toast_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_toast_box.modulate.a = 0.0
	_announce.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_announce.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_shadow(_announce)
	_announce.modulate.a = 0.0
	_put(_announce, Control.PRESET_CENTER, Rect2(-700, -190, 1400, 120))
	_shadow(_hint)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_hint.add_theme_stylebox_override("normal", Look.box(Color(0.03, 0.035, 0.06, 0.88), Color(1, 1, 1, 0.18), 1, 6, 8))
	_root.add_child(_hint)
	_put(_show_spot, Control.PRESET_CENTER_LEFT, Rect2(60, -230, 240, 344))
	_show_spot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_put(coach, Control.PRESET_BOTTOM_LEFT, Rect2(EDGE, -EDGE - 158, Coach.WIDE, 0))
	tip.z_index = ON_CARDS
	_put(tip, Control.PRESET_CENTER_BOTTOM, Rect2(0, -8, 0, 0))

func _build_curtain() -> void:
	_curtain.color = Color(0.045, 0.055, 0.10, 1.0)
	_put(_curtain, Control.PRESET_FULL_RECT, Rect2())
	_curtain.z_index = OVER_ALL
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 26)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	_curtain.add_child(col)
	_curtain_sign = Look.picture(Dress.path(Dress.NONE, "emblem"), 250)
	col.add_child(_curtain_sign)
	_curtain_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(_curtain_title)
	var note := Look.label("Your cards stay hidden until you click.", 26, Look.MUTED)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(note)
	var go := Look.button("Show my hand", close_curtain, 30, 300)
	go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	col.add_child(go)
	_curtain.visible = false

# --- Refreshing ----------------------------------------------------------

## What a side is called: "You" and "Enemy" against the computer, else by its colour.
func who(side: int) -> String:
	if _world.is_away(0) == _world.is_away(1):
		return Look.SIDE_NAME[side]
	return "Enemy" if _world.is_away(side) else "You"

func refresh() -> void:
	var s := _world.state
	if s == null:
		return
	_dress()
	for plate in _plates:
		plate.refresh(s, _world.is_computer(plate.side), plate.side == _world.viewer)
		_decks[plate.side].show_deck(s.players[plate.side].faction, s.players[plate.side].deck.size(), s.players[plate.side].hand.size())
	var side := s.turn
	var over := s.winner != -1 or s.is_draw
	for i in 2:
		_decks[i].dim(i != side and not over)
	_hand.dim(_world.viewer != side and not over)
	timeline.show_turn(s.turn_number, side, s.players[side].faction, _world.is_computer(side), over)
	timeline.show_time(_world.time_left(), maxf(0.0, _world.time_left()) * _world.turn_time)
	timeline.reader = _world.viewer
	timeline.names = [who(0), who(1)]
	timeline.show_moves(_world.history.map(func(e): return Chronicle.seen_by(e, _world.viewer)), not Session.instant)
	_warning.text = _world.trouble()
	if _warning.text == "" and not _world.threats().is_empty():
		_warning.text = danger_text(s, side)
	coach.refresh(faction(), s.turn_number, Session.known, Session.hints and not _world.is_away(_world.viewer) and not over and not curtain_is_up())
	_warning_box.visible = _warning.text != ""
	_refresh_undo()
	_refresh_hand()
	_refresh_sections()
	_refresh_unit()
	tip.tell(s.units.get(_world.selected), _world.tool if _world.may_act() else {}, _world.plays_at_once(), faction())
	var mine := _world.may_act()
	_end.disabled = not mine
	var idle := turn_is_done()
	_end.add_theme_stylebox_override("normal", Dress.button(_skin, Color(1.5, 1.35, 1.05) if idle else Color.WHITE, 0.45))
	_end.add_theme_color_override("font_color", Look.GOLD if idle else Look.IVORY)

## Nothing is left to do but to end the turn.
func turn_is_done() -> bool:
	return _world.may_act() and not _world.state.can_go_on()

## Undo is only there against the computer, and the warning stands above it then.
func _refresh_undo() -> void:
	_undo.visible = _world.against_computer()
	_undo.disabled = not _world.can_undo()
	_undo.mouse_default_cursor_shape = Control.CURSOR_ARROW if _undo.disabled else Control.CURSOR_POINTING_HAND
	_undo.tooltip_text = "Undo (Ctrl+Z)\n" + _world.undo_text()
	var low := -EDGE - 100 - (MEDAL + 4 if _undo.visible else 0.0)
	if _warning_box.offset_bottom != low:
		_warning_box.offset_top = low
		_warning_box.offset_bottom = low

static func danger_text(s: GameState, side: int) -> String:
	var foes := s.king_danger(side)
	if foes.is_empty():
		return ""
	if foes.size() == 1:
		return "The %s can kill your King!" % foes[0].plain_name().trim_prefix("The ")
	return "%d pieces%s can kill your King!" % [foes.size(), " together" if s.king_danger(side, 1).is_empty() else ""]

## The interface wears the faction of the player on screen.
func _dress() -> void:
	var f := faction()
	if f != _skin or _plates[_world.viewer].near == false or _plates[1 - _world.viewer].near:
		_skin = f
		_root.theme = Dress.theme(f)
		_pause.icon = Dress.picture(f, "pause")
		_undo.icon = Dress.picture(f, "undo")
		for look in [["hover", Color(1.4, 1.4, 1.4)], ["pressed", Color(0.75, 0.75, 0.75)], ["disabled", Color(0.55, 0.55, 0.60)]]:
			_end.add_theme_stylebox_override(look[0], Dress.button(f, look[1], 0.45))
	_place_sides()

func faction() -> String:
	return _world.state.players[_world.viewer].faction

func _refresh_hand() -> void:
	var s := _world.state
	var side := _world.viewer
	var hidden: bool = curtain_is_up() or _world.is_away(side)
	_hand.deck_at = _decks[side].top_card()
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
		var col := VBoxContainer.new()
		col.custom_minimum_size = Vector2(250, 0)
		col.add_theme_constant_override("separation", 4)
		col.add_child(Look.button(_section_name(key), _world.pick_section.bind(key), 22, 250))
		var line := Look.paragraph(section_text(key), 18, Look.MUTED)
		line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(line)
		_section_row.add_child(col)

## Left and right as seen by the player on screen; the rules count from White's side.
func _section_name(key: String) -> String:
	var p := _world.state.players[_world.viewer]
	var place: String = {"home": "", "back": "behind you",
		"left": "on your left" if _world.viewer == 0 else "on your right",
		"right": "on your right" if _world.viewer == 0 else "on your left"}[key]
	if p.sections.has(key):
		return "Your half again" if key == "home" else "Board %s again" % place
	return "Your half" if key == "home" else "New board " + place

## What shaping this land brings.
func section_text(key: String) -> String:
	var f := faction()
	if _world.state.players[_world.viewer].sections.has(key):
		return "Spawns a Helling each turn, not only every 2nd."
	var gain: String = {"Iron Sovereignty": "+1 research each turn.", "Eldritch Pact": "Every 2nd turn: infects enemies on it by 1 and spawns a Helling.",
		"Dragon Soul": "Heals your pieces on it by 1 HP each turn.", "Aether-Mech": "1 Scrap on it each turn."}[f]
	return gain if key == "home" else "64 more squares. " + gain

## The kinds of land to choose from. A single one needs no question.
func section_choices() -> Array:
	var card: String = _world.tool.get("card", "")
	if card == "" or GameData.cards[card].target != "section" or not _world.may_act():
		return []
	var open := CardRules.options(_world.state, card).map(func(a): return a.section)
	return SECTIONS.filter(func(k): return k in open) if open.size() > 1 else []

## `u` is the piece under the pointer, `action` what a click there does, `then` the match after it.
func hover(u: UnitState, action: Dictionary, then: GameState) -> void:
	_hovered = u
	_after = then if action.get("t", "") == "card" and GameData.cards[action.card].target == "ally_rite" else null
	_refresh_unit()
	_then = then
	_show_hint(u, action)

## A piece has just changed sides. `u` is what has become of it.
func turned_text(u: UnitState) -> String:
	var where: String = {"You": "The enemy %s is on your side now", "Enemy": "Your %s is on the enemy side now"}.get(who(u.side), "The %%s fights for %s now" % who(u.side))
	return where % u.base + ", as a Thrall with 1 HP."

## Small text at the pointer: what a click here would do.
func _show_hint(u: UnitState, action: Dictionary) -> void:
	_hint.text = ""
	_rest = 0.0
	if _then == null:
		return
	var s := _world.state
	var lines := Chronicle.preview(s, action, _then)
	if action.t == "card" and u != null and GameData.cards[action.card].target == "ally_rite":
		var role: String = GameData.cards[action.card].role
		var size := GameData.squares_text(GameData.shape(u.faction, u.base, role, u.side))
		lines[0] = "%s%s, %s" % [GameData.hero(u.faction, u.base, role).name, "" if size == "" else ", " + size, lines[0]]
	_hint.text = "\n".join(Chronicle.read(lines, who(1 - s.turn)))

## What the land under the pointer does, once the pointer has rested there and nothing is picked.
func _explain_land(delta: float) -> void:
	if _rest < 0.0 or _hint.text != "" or _hovered != null or _world.selected != 0 or not _world.tool.is_empty():
		return
	_rest += delta
	if _rest < LAND_REST:
		return
	_rest = -1.0
	var tile: Dictionary = _world.state.tiles.get(_world.pointed_cell(), {})
	if tile.get("env", "") != "":
		_hint.text = land_text(tile.env, tile.owner == _world.viewer, tile.level)

## What land does, told to its owner or to the other side.
static func land_text(env: String, mine: bool, level: int) -> String:
	var text: String = {"Iron Sovereignty": "%s research each turn." % ("+1" if mine else "+1 enemy"),
		"Eldritch Pact": "every 2nd turn it infects %s on it by 1 and spawns a Helling." % ("enemies" if mine else "your pieces"),
		"Dragon Soul": "heals %s on it by 1 HP each turn." % ("your pieces" if mine else "enemies"),
		"Aether-Mech": "1 Scrap on it each turn."}[env]
	if env == "Eldritch Pact" and level > 1:
		text = "infects %s on it by 1 every 2nd turn, and spawns a Helling each turn." % ("enemies" if mine else "your pieces")
	return "%s: %s" % [Look.land_name(env), text]

func _process(_delta: float) -> void:
	panel.room = _root.size.y - panel.position.y - EDGE - (270.0 if _warning_box.visible else 200.0)
	_explain_land(_delta)
	_hint.visible = _hint.text != ""
	if _hint.text != "":
		_hint.reset_size()
		_hint.position = (_world.pointer() + Vector2(22, -44)).clamp(Vector2(8, 8), _root.size - _hint.size - Vector2(8, 8))

# --- The piece panel -----------------------------------------------------

func _refresh_unit() -> void:
	var s := _world.state
	var u: UnitState = s.units.get(_world.selected)
	if u == null and _hovered != null:
		u = s.units.get(_hovered.id)
	# A rite over a piece shows the hero it would become.
	if _hovered != null and _after != null and _after.units.has(_hovered.id):
		s = _after
		u = s.units[_hovered.id]
	var act: bool = u != null and _world.may_act() and u.side == s.turn and u.id == _world.selected
	panel.show_piece(Dossier.of(s, u, _world.viewer) if u != null else {}, _skin, _world.viewer, act, _world.tool.get("skill", ""))

# --- Messages ------------------------------------------------------------

func tip_text() -> String:
	return tip.text()

func toast_text() -> String:
	return _toast.text

func toast(text: String) -> void:
	_toast.text = text
	if Session.instant:
		return
	if _toast_tween != null:
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_property(_toast_box, "modulate:a", 1.0, 0.12)
	_toast_tween.tween_interval(1.4 + text.length() * 0.03)  # long enough to read it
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
	for n: Control in [overlay, _hand, _end, _undo, panel, timeline, _pause, _warning_box, _hint, coach, tip] + _plates + _decks:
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
	if deck_is_open():
		close_dialog()
	_curtain_title.text = "%s, it is your turn" % Look.SIDE_NAME[side]
	_curtain_title.add_theme_color_override("font_color", Look.SIDE[side].lightened(0.2))
	var f: String = _world.state.players[side].faction
	_curtain.theme = Dress.theme(f)
	_curtain.color = Dress.fill(f)
	_curtain_sign.texture = Dress.picture(f, "emblem")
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

## The deck may be read, but not to gain time.
func stops_the_clock() -> bool:
	return is_blocking() and not deck_is_open() and _world.online == null

## Only the player on screen may look, and only into their own deck.
func open_deck(side: int) -> void:
	if side != _world.viewer or _world.is_away(side) or is_blocking() or entrance_is_on():
		return
	Sound.play("card")
	var p := _world.state.players[side]
	_deck_view = DeckView.new(p.deck, p.faction)
	_deck_view.closed.connect(close_dialog)
	_dialog = _dimmed(_deck_view)
	_dialog.gui_input.connect(func(event):
		if event is InputEventMouseButton and event.pressed:
			close_dialog())

func deck_is_open() -> bool:
	return _deck_view != null

func entrance_is_on() -> bool:
	return _world.entrance.is_playing()

func show_result() -> void:
	var s := _world.state
	if _world.cause == "gone":
		_result = "Match over"
	elif s.is_draw:
		_result = "Draw"
	else:
		_result = {"You": "Victory", "Enemy": "Defeat"}.get(who(s.winner), "%s wins" % Look.SIDE_NAME[s.winner])
	refresh()
	if Session.instant:
		return
	var lost: bool = s.winner != -1 and _world.is_away(s.winner) and not _world.is_away(1 - s.winner)
	var played_by: int = _world.viewer if s.is_draw or s.winner == -1 else 1 - s.winner if lost else s.winner
	Sound.side(s.players[played_by].faction, "lose" if lost else "win")
	_open_dialog(_result, Look.GOLD if s.is_draw else Look.SIDE[s.winner], ending_text(), _ways_on(), _world.opened.map(func(f): return UnlockView.new(f)))

## What can be done after the match.
func _ways_on() -> Array:
	var out := [["Play again", _restart], ["Look at the board", close_dialog], ["Main menu", _to_menu]]
	if _world.can_undo():
		out.insert(1, ["Undo last turn", func():
			close_dialog()
			_world.undo()])
	return out

## How the match ended.
func ending_text() -> String:
	var s := _world.state
	if _world.cause != "":
		var mine: bool = s.winner != -1 and _world.is_away(s.winner)
		return {"gave up": "You gave up." if mine else "The enemy gave up.", "left": "You were gone for too long." if mine else "The enemy left the match.",
			"gone": "It ended while you were not connected."}[_world.cause]
	if s.is_draw:
		return "Nobody has won after %d turns." % GameState.DRAW_TURN
	var loser: String = {"You": "Your", "Enemy": "The enemy"}.get(who(1 - s.winner), "The %s" % Look.SIDE_NAME[1 - s.winner])
	var text := "%s King died on turn %d." % [loser, s.turn_number]
	if not _world.history.is_empty():
		var e: Dictionary = _world.history[-1]
		text += "\n%s." % Chronicle.read([e.text], who(1 - e.side))[0]
	return text

func open_pause() -> void:
	if _dialog != null or curtain_is_up():
		return
	var ways_out := [["Restart match", leave.bind("Restart this match?", "Restart", _restart)], ["Main menu", leave.bind("Return to the main menu?", "Main menu", _to_menu)]]
	if _world.online != null:
		ways_out = [["Main menu", _to_menu]] if _world.state.winner != -1 or _world.state.is_draw else [["Give up", ask.bind("Give up this match?", "The enemy wins.", "Give up", _give_up)]]
	_open_dialog("Paused", Look.IVORY, "", [
		["Continue", close_dialog], ["How to play", _open_page.bind("help")], ["Compendium", _open_page.bind("compendium")], ["Settings", _open_page.bind("settings")]] + ways_out)

## Gives this match up for something else, after a question if there is still something to lose.
func leave(question: String, yes: String, then: Callable) -> void:
	if _world.state.winner != -1 or _world.state.is_draw:
		then.call()
	else:
		ask(question, "This match will not be saved.", yes, then)

## A question before something that cannot be taken back. `yes` stands on the button that does it.
func ask(question: String, text: String, yes: String, then: Callable) -> void:
	_open_dialog(question, Look.IVORY, text, [["Keep playing", close_dialog], [yes, func():
		close_dialog()
		then.call()]], [], true)

func _open_page(page: String) -> void:
	close_dialog()
	var panel: PanelContainer
	match page:
		"help": panel = HelpPanel.new(faction())
		"compendium":
			panel = Compendium.new()
			panel.open(faction(), Compendium.TABS[0])
		_: panel = SettingsPanel.new(faction())
	panel.closed.connect(func():
		close_dialog()
		open_pause())
	_dialog = _dimmed(panel)

## `news` are shown between the text and the choices. `beside`: the choices stand side by side.
func _open_dialog(title: String, color: Color, text: String, choices: Array, news := [], beside := false) -> void:
	close_dialog()
	var panel := PanelContainer.new()
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(460, 0)
	col.add_theme_constant_override("separation", 12)
	panel.add_child(col)
	var head := Look.label(title, 34 if beside else 48, color.lightened(0.15), true)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(head)
	if text != "":
		var line := Look.paragraph(text, 24, Look.MUTED)
		line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(line)
	for n: Control in news:
		col.add_child(n)
	var list: BoxContainer = col
	if beside:
		list = HBoxContainer.new()
		list.add_theme_constant_override("separation", 14)
		col.add_child(list)
	for c in choices:
		var b := Look.button(c[0], c[1], 26, 250.0 if beside else 0.0)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		list.add_child(b)
		_choices[c[0]] = c[1]
	_dialog = _dimmed(panel)

func _dimmed(panel: Control) -> Control:
	var shade := ColorRect.new()
	shade.color = Color(0.02, 0.03, 0.06, 0.66)
	shade.z_index = OVER_CARDS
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
	_choices = {}
	_deck_view = null

func _restart() -> void:
	if _world.online != null:  # the next opponent has to be found first
		MainMenu.opens_setup = true
		_to_menu()
		return
	get_tree().change_scene_to_file("res://scenes/world.tscn")

## Without a line nobody can be told, but the server will notice.
func _give_up() -> void:
	if _world.online.lost:
		_to_menu()
	else:
		_world.online.give_up()

func _to_menu() -> void:
	if _world.online != null:
		_world.online.leave()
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
	return panel.data.get("title", "")

func hint_text() -> String:
	return _hint.text

func dialog_choices() -> Array:
	return _choices.keys()

func press_choice(text: String) -> void:
	_choices[text].call()

func plate(side: int) -> SidePlate:
	return _plates[side]

func deck(side: int) -> DeckPile:
	return _decks[side]

func near_plate() -> SidePlate:
	return _plates[_world.viewer]

func end_button() -> Button:
	return _end

func pause_button() -> Button:
	return _pause

func undo_button() -> Button:
	return _undo

func result_choices() -> Array:
	return _ways_on().map(func(c): return c[0])

func deck_shown() -> Dictionary:
	return _deck_view.cards if deck_is_open() else {}

func deck_hint() -> String:
	return _deck_view.hint if deck_is_open() else ""

func hand_light() -> float:
	return _hand.modulate.v

## Where the resting cards begin, on screen.
func hand_top() -> float:
	return _hand.resting_top()

func hand_height() -> int:
	return _hand.get_children().map(func(v): return v.z_index).max()

func dialog_height() -> int:
	return _dialog.z_index

func curtain_height() -> int:
	return _curtain.z_index

func warning_text() -> String:
	return _warning.text

func result_text() -> String:
	return _result

func unit_text() -> String:
	return panel.text()

func point_at_card(i: int) -> void:
	_hand.point_at(i)

## The meaning of the words on the lifted card, and where that stands.
func card_words() -> String:
	return _hand.words_shown()

func card_words_rect() -> Rect2:
	return _hand.words_rect()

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
