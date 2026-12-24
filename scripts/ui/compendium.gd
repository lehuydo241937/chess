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
			["Learn", "Bishop heroes are Scholars. They give up their move to Research. At 3, 7 and 12 points every Iron hero improves for good: +1 HP, then +1 ability power, then +1 damage.", "Bishop", "Supporter"],
			["Build", "Scholars can also Synthesize: they make spells and items out of nothing, so an Iron hand rarely runs dry.", "Bishop", "Archer"],
			["Fire", "Archers shoot a Railgun through two enemies in a line. Fighters inject stims to strike harder and act twice. Tankers put up shields for everyone beside them.", "Rook", "Archer"],
		],
		"land": "Iron land adds 1 research at the start of each of your turns, and 1 more for every board you add.",
		"tip": "Slow to start. Keep your Scholars behind your Tankers until the first tier is in.",
	},
	"Eldritch Pact": {
		"story": "Something sleeps under the board. The Pact gave it names, then prayers, then people, and now it dreams through them. Where it dreams, stone grows flesh, and the dead get up with something else behind their eyes.",
		"plan": [
			["Grow", "Supporters and Tankers take root as living structures. They cannot move, but they hatch Hellings and Husks. Hellings that touch can join into a flock of up to six that moves as one body.", "Rook", "Supporter"],
			["Die", "Archers and Fighters are Virus hosts: weak, and glad to be killed. Whoever kills one is infected by 2, and everyone who helped by 1. Each host returns once.", "Pawn", "Fighter"],
			["Turn", "Infection never heals. A plain piece changes sides at 3, a hero at 5, and fights on for you as a Thrall.", "Queen", "Archer"],
		],
		"land": "Eldritch land infects every enemy on it by 1 each turn. Shape it a second time and it also grows a Helling each turn.",
		"tip": "Trade gladly. Every piece you lose should cost your opponent the one that took it.",
	},
	"Dragon Soul": {
		"story": "When the last great dragon fell, its court did not bury it. They put on its scales, learned to breathe as it had breathed, and swore to keep one egg warm for as long as it takes. An emperor who climbs into the egg does not come back as an emperor.",
		"plan": [
			["Guard", "An egg card puts your King into a shell. He cannot move until it hatches, so build a wall around him: Tankers roar enemies away and Supporters bless from afar. A blessing also warms the egg.", "Pawn", "Tanker"],
			["Hatch wings", "The Egg of Wings takes 6 turns. Out of it comes the Elder Dragon: 2x2 squares, 4 scales, and fire that burns a whole line.", "Rook", "Tanker"],
			["Open the eye", "The Egg of the Eye takes 3 turns. The Dragon-Eyed strikes with his fist and turns every hero you have, or will have, into a dragon.", "King", "Fighter"],
		],
		"land": "Dragon land heals each of your pieces on it by 1 at the start of your turn.",
		"tip": "The egg is the plan and the weak spot. Count the turns before you play it.",
	},
	"Aether-Mech": {
		"story": "The city of Aether threw nothing away. When its people were gone the machines went on recycling: tools, towers, each other. They found that a thing made of many broken things is very hard to break.",
		"plan": [
			["Collect", "A fallen piece leaves 1 Scrap and a fallen hero 2, whichever side it was on. A hero that has picked up 3 evolves: +1 HP, damage and ability power.", "Pawn", "Supporter"],
			["Reach", "Fighters fly along clear lines, Tankers pull enemies in with a magnet, Archers launch missiles at the three nearest foes.", "Knight", "Fighter"],
			["Assemble", "With heroes of three different roles on the board the King can mount them and become the MegaMech: 2x2 squares, with HP, an ability and a trap for every part. When all parts are gone the King climbs out.", "King", "Tanker"],
		],
		"land": "Aether land drops 1 Scrap on a free square of each of your boards at the start of your turn.",
		"tip": "Fight where the Scrap lies. Trades that look even are in your favour.",
	},
}
const COMMON := {
	"story": "Four powers want the same sixty-four squares. Each sends the army everybody knows from chess, and each has its own way of making something else out of it. A pawn that lives through its rite is no longer a pawn.",
	"plan": [
		["Supporter", "3 HP, 1 damage. Gives 1 extra mana at the start of your turn. Its ability heals, blesses, spawns or salvages.", "Knight", "Supporter"],
		["Archer", "3 HP, 1 damage. Hits along the lines of its piece without leaving its square.", "Knight", "Archer"],
		["Fighter", "4 HP, 2 damage. The strongest attacks, and an ability to get to them.", "Knight", "Fighter"],
		["Tanker", "5 HP, 1 damage. Once per enemy turn it takes a hit for an ally beside it.", "Knight", "Tanker"],
	],
	"land": "Every deck holds Dimension Shift. It turns your half into the land of your faction, and later adds whole boards beside or behind you.",
	"tip": "The piece still matters: Knights get 1 AP back for a capture, abilities of Bishops recharge faster, Rooks have 1 more HP, abilities of Queens are stronger by 1.",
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
	var story := Look.paragraph(d.story, 25, Color("e9e1d0"))
	left.add_child(story)
	left.add_child(_heading("How it plays" if _faction != "" else "Four kinds of heroes"))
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
	right.add_child(_heading("Worth knowing"))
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
	if _faction != "":
		left.add_child(Look.label("Supporters, Archers, Fighters, Tankers" + (", and more" if not SPECIAL[_faction].is_empty() else ""), 19, Look.MUTED))
	left.add_child(grid)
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
	for m in [["Idle", "idle"], ["Attack", "attack"], ["Ability", "skill"]]:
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
	_keys = GameData.cards.keys().filter(func(c): return GameData.cards[c].faction == _faction)
	_keys.sort_custom(func(a, b): return Look.TYPE_NAME.keys().find(GameData.cards[a].type) < Look.TYPE_NAME.keys().find(GameData.cards[b].type))
	var small := 0.70 if _keys.size() > 10 else 0.98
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
		"Spell": "Happens once, then goes to the discard pile.", "Item": "Stays on a piece. A plain piece holds one item or rune, a hero two items.",
		"Rune": "Stays on a piece. A hero has two places for runes and traps.", "Trap": "Set face down on one of your heroes. Your opponent learns that there is one, not where or what.",
		"Transformation": "Makes a hero of one of your pieces. The cost depends on the piece; a King also needs 2 action points.",
		"Dimension": "Changes the board itself."}[d.type]))
	facts.add_child(_fact("Cost", "2 to 8 mana and 1 action point" if d.cost < 0 else "%d mana and 1 action point" % d.cost))
	var found: Array[String] = []
	for f in GameData.FACTIONS:
		for style in GameData.styles(f):
			if GameData.decks[f][style].cards.has(card):
				found.append("%s (%d)" % [style, GameData.decks[f][style].cards[card]])
	facts.add_child(_fact("Decks", ", ".join(found) if found.size() < 8 else "In all decks"))
	_info.add_child(_card_of(facts))
	if not map.is_empty():
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		row.add_child(AreaMap.new(map, [Vector2i.ZERO], 0, "res://scr/ui/portraits/normal_knight.png", 148.0, Dress.accent(_faction)))
		var col := VBoxContainer.new()
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		col.add_child(Look.paragraph("The squares it is about, seen from the piece that carries it.", 19, Color("dcd6c8")))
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
