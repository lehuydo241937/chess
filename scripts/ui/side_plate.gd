## The tag of one player, without a word on it: the emblem of the faction, actions, what the
## faction is working towards, and mana set into the rim. Pointing at a part explains it.
class_name SidePlate
extends Control

const SIZE := Vector2(384, 134)
const FAR := 0.78       ## how large the tag of the other player is
const WAITING := Color(0.62, 0.62, 0.70)

var side := 0
## At the bottom of the screen and large, or at the top and small.
var near := true:
	set(value):
		near = value
		_shape()
## This player is playing now.
var current := false

var _skin := ""
var _ap := 0
var _ap_of := 0
var _mana := 0
var _next := 0
var _traps := 0  ## hidden ones of an enemy: that they exist is known, not where
var _plain := 0  ## what comes next turn without anything special
var _extra: Array[String] = []  ## and what is added to it
var _computer := false
var _time := 0.0
var _view := StandingView.new()
var _rim := ManaRim.new()

func _init(which: int) -> void:
	side = which
	mouse_filter = Control.MOUSE_FILTER_STOP
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(_view)
	add_child(_rim)
	_shape()

func _z() -> float:
	return 1.0 if near else FAR

func _shape() -> void:
	custom_minimum_size = SIZE * _z()
	size = custom_minimum_size
	# Mana lies on the edge that looks towards the board.
	var lift := 8.0 * _z()
	_rim.size = Vector2(size.x - 52.0 * _z(), 40.0)
	_rim.position = Vector2(26.0 * _z(), (lift if near else size.y - lift) - 20.0)
	var top := 74.0 if near else 62.0
	_view.position = Vector2(126, top) * _z()
	_view.size = Vector2(SIZE.x - 126 - 24, 40) * _z()
	queue_redraw()

## `mine`: this is the tag of the player on screen.
func refresh(s: GameState, computer: bool, mine := true) -> void:
	var p := s.players[side]
	var over := s.winner != -1 or s.is_draw
	_skin = p.faction
	_computer = computer
	current = s.turn == side and not over
	var shade := Color.WHITE if current or over else WAITING
	modulate = Color(shade.r, shade.g, shade.b, modulate.a)
	_ap = p.ap if current else 0
	_ap_of = maxi(_ap, GameState.AP_PER_TURN)
	_rim.show_mana(p.faction, p.mana, p.max_mana)
	_mana = p.mana
	_next = s.next_mana(side)
	_traps = p.hidden_traps
	if not mine:
		for u: UnitState in s.units.values().filter(func(u): return u.side == side):
			_traps += u.slots.filter(func(c): return GameData.cards[c].type == "Trap").size() + u.parts.filter(func(p): return p.trap != "").size()
	_extra = []
	if p.momentum > 0:
		_extra.append("%d for lost pieces" % p.momentum)
	if s.units.values().any(func(u): return u.side == side and u.form == "hero" and u.role == "Supporter"):
		_extra.append("1 from a Supporter")
	_plain = mini(GameState.MANA_GROWTH_CAP, p.max_mana + 1)
	_rim.tooltip_text = mana_tip()
	_view.show_standing(Standing.of(s, side, mine), _skin)
	queue_redraw()

func _process(delta: float) -> void:
	if current and is_visible_in_tree():
		_time += delta
		queue_redraw()

func _emblem() -> Rect2:
	return Rect2(Vector2(16, 24 if near else 12) * _z(), Vector2(100, 100) * _z())

func _stone(i: int) -> Rect2:
	return Rect2(Vector2(124 + i * 38, 30 if near else 18) * _z(), Vector2(44, 44) * _z())

func _draw() -> void:
	if _skin == "":
		return
	if current:  # a light behind the tag of whoever is playing
		var light := StyleBoxFlat.new()
		light.bg_color = Color.TRANSPARENT
		light.set_corner_radius_all(6)
		light.shadow_color = Color(Dress.glow(_skin), 0.50 + 0.20 * sin(_time * 2.4))
		light.shadow_size = 15
		draw_style_box(light, Rect2(Vector2.ZERO, size).grow(-3))
	var frame := Dress.frame(_skin, 0.34 * _z())
	if current:
		frame.tint = Color(1.18, 1.18, 1.18)
	draw_style_box(frame, Rect2(Vector2.ZERO, size))
	draw_texture_rect(Dress.picture(_skin, "emblem"), _emblem(), false)
	for i in _ap_of:
		draw_texture_rect(Dress.picture(Dress.NONE, "ap" if i < _ap else "ap_empty"), _stone(i), false)
	_draw_count()

## Where that number stands.
var _count := Rect2()

## The mana once more as a number, small, at the end of the row.
func _draw_count() -> void:
	var font := Look.title_font()
	var tall := int(24 * _z())
	var text := str(_mana)
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x
	var at := Vector2(size.x - 24.0 * _z() - wide, (52.0 if near else 38.0) * _z())
	var gem := 24.0 * _z()
	_count = Rect2(at + Vector2(-gem - 3.0, -gem), Vector2(gem + 3.0 + wide, gem * 1.3))
	draw_texture_rect(Dress.picture(_skin, "mana"), Rect2(at + Vector2(-gem - 3.0, -gem * 0.84), Vector2.ONE * gem), false, Color(1, 1, 1, 0.9))
	draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, 7, Color(0.02, 0.02, 0.04, 0.9))
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, Look.IVORY)

func _get_tooltip(at: Vector2) -> String:
	if _emblem().has_point(at):
		return emblem_tip()
	if _stone(0).merge(_stone(maxi(0, _ap_of - 1))).has_point(at):
		return "Actions left: %d of %d.\nEvery move, attack and card costs 1, an ability 1 or 2." % [_ap, _ap_of] if current else "3 actions each turn."
	if _count.has_point(at):
		return mana_tip()
	return _view.tip_at(at - _view.position)

func mana_tip() -> String:
	var why := " That is %s." % " and ".join([", ".join(["%d" % _plain] + _extra.slice(0, -1)), _extra[-1]]) if not _extra.is_empty() else ""
	if _next == GameState.MANA_CAP:
		why = " You cannot hold more."
	return "Mana: %d\nPays for cards. Next turn: %d.%s\nWhat you do not use is lost." % [_mana, _next, why]

func emblem_tip() -> String:
	return "%s, %s%s.%s" % [_skin, Look.SIDE_NAME[side], ", played by the computer" if _computer else "", "\nHidden traps: %d." % _traps if _traps > 0 else ""]

# --- For the tests -------------------------------------------------------

func mana_shown() -> Array:
	return [_rim.full, _rim.total]

func mana_picture() -> String:
	return Dress.path(_rim.faction, "mana")

## The middle of the row of mana, on screen.
func rim_middle() -> Vector2:
	return _rim.global_position + _rim.size / 2.0
