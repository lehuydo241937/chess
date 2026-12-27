## Everything there is to know outside of a match: who the factions are, their pieces to turn
## around and set in motion, and all cards.
class_name Compendium
extends PanelContainer

signal closed

const TABS := ["Introduction", "Models", "Cards"]
const BASES := ["Pawn", "Knight", "Bishop", "Rook", "Queen", "King"]
## Forms besides the heroes: key -> name on its button.
const SPECIAL := {
	"Iron Sovereignty": {},
	"Eldritch Pact": {"helling": "Helling", "flock": "Flock", "husk": "Husk", "thrall": "Thrall"},
	"Dragon Soul": {"egg": "Egg", "dragon": "Dragon", "dragoneye": "Dragon-Eyed"},
	"Aether-Mech": {"megamech": "MegaMech", "evolved": "Evolved"},
}
## story, [what it does, the art beside it], land, heroes to show
const TEXT := {
	"Iron Sovereignty": {
		"story": "The Sovereignty has been at war for so long that nobody remembers the first enemy. Its forges never cool. Every soldier is a number in a ledger, every weapon a relic that has outlived a hundred owners, and every victory buys just enough time to build a bigger gun.",
		"plan": [
			["Research", "Bishop heroes can Research instead of moving. At 3, 7 and 12 points all your heroes get stronger for good: +1 HP, then +1 ability power, then +1 damage.", "Bishop", "Supporter"],
			["Make cards", "Bishop heroes can also Synthesize: they make random spells, items and runes.", "Bishop", "Archer"],
			["Shoot", "Archers hit two enemies in a line with their Railgun. Fighters lose 1 HP to act twice. Tankers shield the pieces next to them.", "Rook", "Archer"],
		],
		"land": "Iron land: +1 research each turn, and 1 more for every board you add.",
		"tip": "Slow at the start. Keep your Bishop heroes behind a Tanker until the first 3 research are done.",
	},
	"Eldritch Pact": {
		"story": "Something sleeps under the board. The Pact gave it names, then prayers, then people, and now it dreams through them. Where it dreams, stone grows flesh, and the dead get up with something else behind their eyes.",
		"plan": [
			["Spawn", "Supporters and Tankers are buildings: they never move, but they spawn Hellings and Husks. Hellings next to each other can join into a flock of up to 6.", "Rook", "Supporter"],
			["Die", "Archers and Fighters are Virus hosts: weak on purpose. Whoever kills one is infected by 2, whoever hurt it before by 1. A dead host returns once, 2 turns later.", "Pawn", "Fighter"],
			["Take over", "Infection adds up and never heals. A plain piece changes to your side at 3, a hero at 5.", "Queen", "Archer"],
		],
		"land": "Every 2nd turn Eldritch land infects every enemy on it by 1 and spawns a Helling. Shape the same land again and it spawns one each turn.",
		"tip": "Do not fear losses. A piece that dies near its killer costs your opponent more than you.",
	},
	"Dragon Soul": {
		"story": "When the last great dragon fell, its court did not bury it. They put on its scales, learned to breathe as it had breathed, and swore to keep one egg warm for as long as it takes. An emperor who climbs into the egg does not come back as an emperor.",
		"plan": [
			["Guard the egg", "An egg card puts your King into a shell. He cannot move until he hatches, so put Tankers next to him. The Blessing of a Supporter makes him hatch 1 turn sooner.", "Pawn", "Tanker"],
			["Egg of Wings", "6 turns. The Elder Dragon hatches: 4 squares, 4 scales, 2 damage, and fire that hits every enemy in a line.", "Rook", "Tanker"],
			["Egg of the Eye", "Only 4 turns. The King hatches with 2 scales and a strong fist, and all your heroes get +1 HP, +1 damage and +1 ability power, later ones too.", "King", "Fighter"],
		],
		"land": "Dragon land heals each of your pieces on it by 1 HP each turn.",
		"tip": "The egg is your plan and your weak spot. Build the wall first, then play the egg.",
	},
	"Aether-Mech": {
		"story": "The city of Aether threw nothing away. When its people were gone the machines went on recycling: tools, towers, each other. They found that a thing made of many broken things is very hard to break.",
		"plan": [
			["Collect Scrap", "Every dead piece leaves 1 Scrap, a dead hero 2, whoever it belonged to. Your heroes collect it by stepping on it. With 3 a hero evolves: +1 HP, +1 damage, +1 ability power.", "Pawn", "Supporter"],
			["Reach out", "Fighters fly at an enemy in a free line. Tankers pull one close. Archers fire at the three nearest enemies.", "Knight", "Fighter"],
			["Build the MegaMech", "With heroes of 3 different classes your King climbs into them. The MegaMech covers 4 squares, and every hero is a part with its own HP and ability. When all parts are gone, the King climbs out.", "King", "Tanker"],
		],
		"land": "Aether land drops 1 Scrap each turn on every board that is yours.",
		"tip": "Fight where Scrap lies. An even trade helps you more than your opponent.",
	},
}
const COMMON := {
	"story": "Four powers want the same sixty-four squares. Each sends the army everybody knows from chess, and each has its own way of making something else out of it. A pawn that lives through its rite is no longer a pawn.",
	"plan": [
		["Supporter", "3 HP, 1 damage. Gives 1 mana each turn, and its ability helps others.", "Knight", "Supporter"],
		["Archer", "3 HP, 1 damage. Attacks as far as its piece can move, but stays where it is.", "Knight", "Archer"],
		["Fighter", "4 HP, 2 damage. The strongest attacks.", "Knight", "Fighter"],
		["Tanker", "5 HP, 1 damage. Takes the hit when a piece next to it is attacked, once per enemy turn.", "Knight", "Tanker"],
	],
	"land": "Every deck has Dimension Shift. It turns your half into land of your faction, and later adds whole boards.",
	"tip": "It matters which piece you turn. Rook: 1 more HP. Knight: 1 action back for a kill. Bishop: ability ready every turn. Queen: ability stronger by 1.",
}

var _faction := ""
var _tab := TABS[0]
var _picked := ""
var _side := VBoxContainer.new()
var _head := HBoxContainer.new()
var _page := HBoxContainer.new()
var _stage: ModelStage
var _ability: Button
var _info: Control     ## what belongs to the picked model or card
var _keys: Array = []

func _init() -> void:
	custom_minimum_size = Vector2(1800, 980)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 22)
	add_child(row)
	_side.custom_minimum_size = Vector2(262, 0)
	_side.add_theme_constant_override("separation", 10)
	row.add_child(_side)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 14)
	row.add_child(col)
	_head.add_theme_constant_override("separation", 12)
	col.add_child(_head)
	_page.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_page.add_theme_constant_override("separation", 22)
	col.add_child(_page)
	open("", TABS[0])

func open(faction: String, tab: String) -> void:
	_faction = faction
	_tab = tab
	_picked = ""
	_keys = []
	_stage = null
	_info = null
	theme = Dress.theme(faction)
	add_theme_stylebox_override("panel", Dress.frame(faction, 0.42, 30.0, 0.95))
	_draw_side()
	_draw_head()
	_empty(_page)
	match tab:
		"Introduction": _introduction()
		"Models": _models()
		"Cards": _cards()

func _empty(n: Node) -> void:
	for c in n.get_children():
		n.remove_child(c)
		c.queue_free()

func _name() -> String:
	return _faction if _faction != "" else "For everyone"

func _draw_side() -> void:
	_empty(_side)
	for f in [""] + GameData.FACTIONS:
		var on: bool = f == _faction
		var b := Look.button("", open.bind(f, _tab), 20)
		b.set_meta("faction", f)
		b.custom_minimum_size = Vector2(262, 128)
		b.add_theme_stylebox_override("normal", Dress.button(f, Color.WHITE if on else Color(0.55, 0.55, 0.6), 0.45))
		b.add_theme_stylebox_override("hover", Dress.button(f, Color(1.25, 1.25, 1.25), 0.45))
		b.add_theme_stylebox_override("pressed", Dress.button(f, Color(0.8, 0.8, 0.8), 0.45))
		var line := HBoxContainer.new()
		line.set_anchors_preset(Control.PRESET_FULL_RECT)
		line.offset_left = 14
		line.offset_right = -14
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		line.add_theme_constant_override("separation", 6)
		b.add_child(line)
		var sign := Look.picture(Dress.path(f, "emblem"), 84)
		sign.modulate = Color.WHITE if on else Color(0.75, 0.75, 0.8)
		line.add_child(sign)
		var l := Look.paragraph((f if f != "" else "For everyone").replace(" ", "\n").replace("-", "-\n"), 20, Dress.accent(f) if on else Look.IVORY)
		l.add_theme_font_override("font", Look.title_font())
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		line.add_child(l)
		_side.add_child(b)
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_side.add_child(gap)
	_side.add_child(Look.button("Back", func(): closed.emit(), 25))

func _draw_head() -> void:
	_empty(_head)
	var title := Look.label(_name(), 46, Dress.accent(_faction), true)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_head.add_child(title)
	for t in TABS:
		var b := Look.button(t, open.bind(_faction, t), 24, 190)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.add_theme_stylebox_override("normal", Dress.button(_faction, Color.WHITE if t == _tab else Color(0.55, 0.55, 0.6)))
		if t == _tab:
			b.add_theme_color_override("font_color", Dress.accent(_faction))
		_head.add_child(b)

func _scrolling(child: Control) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(child)
	return s

func _heading(text: String) -> Label:
	return Look.label(text, 25, Dress.accent(_faction), true)

func _card_of(child: Control) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.box(Color(1, 1, 1, 0.05), Color(Dress.accent(_faction), 0.35), 1, 8, 14))
	p.add_child(child)
	return p

# --- Introduction --------------------------------------------------------

func _introduction() -> void:
	var d: Dictionary = TEXT.get(_faction, COMMON)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 12)
	left.add_child(_heading("How to win with it" if _faction != "" else "The four classes of heroes"))
	for i in d.plan.size():
		var part: Array = d.plan[i]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 16)
		row.add_child(PiecePanel.portrait(Look.hero_art(_faction if _faction != "" else GameData.FACTIONS[i], part[2], part[3]), _faction, 136.0))
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", 0)
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		col.add_child(Look.label(part[0], 24, Look.IVORY, true))
		col.add_child(Look.paragraph(part[1], 22, Color("dcd6c8")))
		row.add_child(col)
		if part[0] == "Tanker":
			row.add_child(AreaMap.new(Reach.of_role("Tanker"), [Vector2i.ZERO], 0, Look.hero_art(GameData.FACTIONS[i], part[2], part[3]), 100.0))
		left.add_child(_card_of(row))
	if _faction != "":
		left.add_child(_heading("Words"))
		for w in Glossary.words_of(_faction):
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 10)
			var name_label := Look.label(w.name, 20, Dress.accent(_faction), true)
			name_label.custom_minimum_size = Vector2(150, 0)
			name_label.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			row.add_child(name_label)
			row.add_child(Look.paragraph(w.text, 20, Color("dcd6c8")))
			left.add_child(row)
	left.add_child(_heading("Story"))
	left.add_child(Look.paragraph(d.story, 21, Color("cfc8b8")))
	left.custom_minimum_size = Vector2(900, 0)
	var scroll := _scrolling(left)
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_stretch_ratio = 1.9
	_page.add_child(scroll)
	var right := VBoxContainer.new()
	right.add_theme_constant_override("separation", 12)
	right.add_child(_heading("Land"))
	var land := HBoxContainer.new()
	land.add_theme_constant_override("separation", 12)
	land.add_child(Look.picture("res://scr/ui/portraits/tile_%s.png" % (Dress.SETS[_faction].key if _faction != "" else "iron"), 104))
	land.add_child(Look.paragraph(d.land, 21, Color("dcd6c8")))
	right.add_child(_card_of(land))
	if _faction != "":
		right.add_child(_heading("Decks"))
		for style in GameData.styles(_faction):
			right.add_child(_card_of(_deck(style)))
	else:
		right.add_child(_heading("The factions"))
		for f in GameData.FACTIONS:
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 12)
			row.add_child(Look.picture(Dress.path(f, "emblem"), 74))
			var col := VBoxContainer.new()
			col.add_theme_constant_override("separation", 0)
			col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			col.add_child(Look.label(f, 21, Dress.accent(f), true))
			col.add_child(Look.paragraph(Look.FACTIONS[f].line, 19, Color("dcd6c8")))
			row.add_child(col)
			right.add_child(_card_of(row))
	right.add_child(_heading("Tip"))
	right.add_child(_card_of(Look.paragraph(d.tip, 21, Color("dcd6c8"))))
	var side := _scrolling(right)
	side.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.add_child(side)

func _deck(style: String) -> Control:
	var d: Dictionary = GameData.decks[_faction][style]
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 3)
	col.add_child(Look.label(style, 22, Look.IVORY, true))
	col.add_child(Look.paragraph(d.text, 20, Color("dcd6c8")))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	for card in d.cards:
		if GameData.cards[card].faction == _faction:
			var art := Look.picture(Look.card_art(card, _faction), 58)
			art.tooltip_text = GameData.cards[card].name
			art.mouse_filter = Control.MOUSE_FILTER_STOP
			row.add_child(art)
	col.add_child(row)
	return col

# --- Models --------------------------------------------------------------

func models_shown() -> Array:
	return _keys if _tab == "Models" else []

func piece_shown() -> ChessPiece:
	return _stage.piece if _stage != null else null

func play(move: String) -> void:
	_stage.play(move)
	if move == "idle":
		return
	var u := _stage.piece.info
	var sound := Sound.act.bind(u, "shot" if MoveFunctions.is_ranged(u) else "swing")
	var wait := Models.STRIKE if MoveFunctions.is_ranged(u) else Models.STRIKE - 0.15
	if move == "skill":
		sound = Sound.cast.bind(SkillRules.ids(u)[0])
		wait = Models.CAST
	if Session.instant:
		sound.call()
		return
	var t := create_tween().set_speed_scale(Session.speed)
	t.tween_interval(wait)
	t.tween_callback(sound)

func _models() -> void:
	var grid := GridContainer.new()
	grid.columns = 6 if _faction != "" else 3
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	var names := {}
	if _faction == "":
		for base in BASES:
			names[base] = [base, "res://scr/ui/portraits/normal_%s.png" % base.to_lower()]
	else:
		for role in GameData.ROLES:
			for base in BASES:
				names["%s %s" % [base, role]] = [base, Look.hero_art(_faction, base, role)]
		for key in SPECIAL[_faction]:
			names[key] = [SPECIAL[_faction][key], _special_art(key)]
	_keys = names.keys()
	for key in names:
		var b := Look.button("", pick.bind(key), 16)
		b.custom_minimum_size = Vector2(86, 104) if _faction != "" else Vector2(176, 200)
		b.toggle_mode = true
		b.set_meta("key", key)
		b.tooltip_text = _unit(key)[1].title()
		var plain := Look.box(Color(1, 1, 1, 0.05), Color(1, 1, 1, 0.12), 1, 8, 4)
		var lit := Look.box(Color(Dress.accent(_faction), 0.20), Dress.accent(_faction), 2, 8, 4)
		b.add_theme_stylebox_override("normal", plain)
		b.add_theme_stylebox_override("hover", Look.box(Color(1, 1, 1, 0.12), Dress.accent(_faction), 1, 8, 4))
		b.add_theme_stylebox_override("pressed", lit)
		var col := VBoxContainer.new()
		col.set_anchors_preset(Control.PRESET_FULL_RECT)
		col.mouse_filter = Control.MOUSE_FILTER_IGNORE
		col.add_theme_constant_override("separation", -4)
		col.alignment = BoxContainer.ALIGNMENT_CENTER
		b.add_child(col)
		var art := Look.picture(names[key][1], 78 if _faction != "" else 156)
		art.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		col.add_child(art)
		var l := Look.label(names[key][0], 16, Look.MUTED)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(l)
		grid.add_child(b)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	left.add_child(_with_rows(grid) if _faction != "" else grid)
	_page.add_child(left)
	var middle := VBoxContainer.new()
	middle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	middle.add_theme_constant_override("separation", 10)
	_page.add_child(middle)
	_stage = ModelStage.new()
	_stage.size_flags_vertical = Control.SIZE_EXPAND_FILL
	middle.add_child(_stage)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 10)
	middle.add_child(row)
	for m in [["Stand", "idle"], ["Attack", "attack"], ["Ability", "skill"]]:
		var b := Look.button(m[0], play.bind(m[1]), 22, 120)
		if m[1] == "skill":
			_ability = b
		row.add_child(b)
	var note := Look.label("Drag to turn it, wheel to come closer", 18, Look.MUTED)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	middle.add_child(note)
	_info = PiecePanel.new()
	_info.room = 860.0
	_info.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_page.add_child(_info)
	pick(_keys[0])

## The names of the classes in front of their rows.
func _with_rows(grid: GridContainer) -> Control:
	var both := HBoxContainer.new()
	both.add_theme_constant_override("separation", 6)
	var names := VBoxContainer.new()
	names.add_theme_constant_override("separation", 6)
	for text in GameData.ROLES + ([] if SPECIAL[_faction].is_empty() else ["Others"]):
		var cell := VBoxContainer.new()
		cell.custom_minimum_size = Vector2(82, 104)
		cell.alignment = BoxContainer.ALIGNMENT_CENTER
		cell.add_theme_constant_override("separation", 0)
		if text in GameData.ROLES:
			var types := HeroType.of(_faction, "Pawn", text)
			cell.add_child(Look.picture(HeroType.art(text), 44))
			cell.tooltip_text = "%s. %s" % [HeroType.names(types), HeroType.texts(types)]
		var l := Look.label(text, 18, Dress.accent(_faction))
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cell.add_child(l)
		names.add_child(cell)
	both.add_child(names)
	both.add_child(grid)
	return both

func _special_art(key: String) -> String:
	if key == "evolved":
		return Look.hero_art(_faction, "Queen", "Fighter")
	return "res://scr/ui/portraits/%s.png" % {"flock": "helling", "thrall": "normal_rook"}.get(key, key)

## A piece as it stands in a match: [state, unit]
func _unit(key: String) -> Array:
	var f: String = _faction if _faction != "" else GameData.FACTIONS[0]
	var s := GameState.blank([f, f])
	s.turn = 1  # nothing has to be said about the move it still has
	var at := Vector2i(3, 3)
	var u: UnitState
	if _faction == "":
		u = s.add_piece(0, key, at)
	elif " " in key:
		u = s.add_hero(0, key.get_slice(" ", 0), key.get_slice(" ", 1), at)
	else:
		match key:
			"helling", "flock":
				u = s.spawn_helling(0, at)
				if key == "flock":
					u.offsets = [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 1)]
					u.max_hp = 4
					u.hp = 4
			"husk":
				u = s.spawn_helling(0, at)
				u.form = "husk"
				u.max_hp = 2
				u.hp = 2
			"thrall":
				u = s.add_piece(0, "Rook", at)
				u.form = "thrall"
			"evolved":
				u = s.add_hero(0, "Queen", "Fighter", at)
				u.evolved = true
				s.refresh_hp(u)
				u.hp = u.max_hp
			_:
				u = s.add_piece(0, "King", at)
				u.form = key
				u.armor = {"egg": 2, "dragon": 4, "dragoneye": 2, "megamech": 0}[key]
				if key == "egg":
					u.timer = 6
				elif key == "dragon":
					u.offsets = GameData.dragon_shape(0)
				elif key == "megamech":
					u.offsets = [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]
					u.parts = GameState.PART_ORDER.map(func(r): return {"role": r, "hp": 3, "max": 3, "trap": ""})
	return [s, u]

# --- Cards ---------------------------------------------------------------

func cards_shown() -> Array:
	return _keys if _tab == "Cards" else []

func _cards() -> void:
	# With the cards of a faction stand those of everyone that do something else for it.
	_keys = GameData.cards.keys().filter(func(c): return GameData.cards[c].faction == _faction or GameData.cards[c].get("texts", {}).has(_faction))
	_keys.sort_custom(func(a, b): return Look.TYPE_NAME.keys().find(GameData.cards[a].type) < Look.TYPE_NAME.keys().find(GameData.cards[b].type))
	var small := 0.70  # so that all cards of a faction fit without scrolling
	var grid := HFlowContainer.new()
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 18)
	for card in _keys:
		var holder := Control.new()
		holder.custom_minimum_size = CardView.SIZE * small + Vector2(10, 10)
		var v := CardView.new(card, _faction)
		v.pivot_offset = Vector2.ZERO
		v.scale = Vector2.ONE * small
		v.position = Vector2(10, 10)
		v.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		Look.touchable(v)
		v.gui_input.connect(func(event):
			if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
				Sound.play("card")
				pick(card))
		holder.add_child(v)
		grid.add_child(holder)
	var scroll := _scrolling(grid)
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.add_child(scroll)
	_info = VBoxContainer.new()
	_info.custom_minimum_size = Vector2(420, 0)
	_info.add_theme_constant_override("separation", 12)
	_page.add_child(_info)
	pick(_keys[0])

func _show_card(card: String) -> void:
	var d: Dictionary = GameData.cards[card]
	var holder := CenterContainer.new()
	var big := CardView.new(card, _faction)
	big.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(big)
	_info.add_child(holder)
	var facts := VBoxContainer.new()
	facts.add_theme_constant_override("separation", 6)
	var map := Reach.of_card(card)
	facts.add_child(_fact(Look.TYPE_NAME[d.type], {
		"Spell": "Works once.", "Item": "Stays on a piece. A plain piece has room for one item or rune. A hero has 2 places for items, and 2 for runes and traps.",
		"Rune": "Stays on a piece. A plain piece has room for one item or rune. A hero has 2 places for items, and 2 for runes and traps.", "Trap": "Goes on one of your heroes and works once, when that hero is attacked (Royal Switch: when your King is). Your opponent learns that you have set one, not where or what.",
		"Transformation": "Turns one of your plain pieces into a hero. The cost depends on the piece.",
		"Dimension": "Changes the board itself."}[d.type]))
	facts.add_child(_fact("Cost", "%d to %d mana and 1 action" % [GameData.rite_cost.values().min(), GameData.rite_cost.values().max()] if d.cost < 0 else "%d mana and 1 action" % d.cost))
	var found: Array[String] = []
	for f in GameData.FACTIONS:
		for style in GameData.styles(f):
			if GameData.decks[f][style].cards.has(card):
				found.append("%s (%d)" % [style, GameData.decks[f][style].cards[card]])
	if not found.is_empty():
		facts.add_child(_fact("Decks", ", ".join(found) if found.size() < 8 else "In all decks"))
	for w in Glossary.of_text(GameData.card_text(card, _faction)).slice(0, 3):
		facts.add_child(_fact(w.name, w.text))
	_info.add_child(_card_of(facts))
	if not map.is_empty():
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		row.add_child(AreaMap.new(map, [Vector2i.ZERO], 0, "res://scr/ui/portraits/normal_knight.png", 148.0, Dress.accent(_faction)))
		var col := VBoxContainer.new()
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		col.add_child(Look.paragraph("Where it works:", 19, Color("dcd6c8")))
		col.add_child(PiecePanel.key(map))
		row.add_child(col)
		_info.add_child(_card_of(row))

func _fact(what: String, text: String) -> Control:
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", -1)
	col.add_child(Look.label(what, 18, Dress.accent(_faction), true))
	col.add_child(Look.paragraph(text, 20, Color("dcd6c8")))
	return col

## Shows one model or card of the open page.
func pick(key: String) -> void:
	_picked = key
	if _tab == "Models":
		var made := _unit(key)
		_stage.show_unit(made[1])
		_ability.visible = not SkillRules.ids(made[1]).is_empty()
		var d := Dossier.of(made[0], made[1], 0)
		d.side = -1
		_info.show_piece(d, _faction, 0, false, "")
		for b: Button in _page.find_children("*", "Button", true, false):
			if b.has_meta("key"):
				b.set_pressed_no_signal(b.get_meta("key") == key)
	elif _tab == "Cards":
		_empty(_info)
		_show_card(key)
