## The rules that hold for every faction, in a few pages. What is special about a faction is in
## the compendium.
class_name HelpPanel
extends PanelContainer

signal closed

const PAGES := [
	["The goal", "[b]Take the enemy King.[/b] Everything else is a way to get there.\n\nPieces start with the moves you know from chess, and castling, en passant and promotion work. The difference is what you do with them: turn them into heroes, give them gear, set traps on them, and reshape the board.\n\nThere is no checkmate. If your King can be taken, the game warns you, but you have to deal with it yourself.\n\n[b]Only an attack can take a King.[/b] Spells, abilities and traps cannot.\n\nYou start with one faction. Play a match to its end, won or lost, to [b]unlock[/b] the next one."],
	["Your turn", "You get [color=#f0c35e][b]3 action points[/b][/color] (AP) each turn. White gets 2 on the very first turn.\n\n[b]Move or attack[/b] costs 1. Each piece does this once per turn.\n[b]Playing a card[/b] costs 1 and its mana.\n[b]Hero abilities[/b] cost 1 or 2 and then need time to recharge.\n\n[b]Mana[/b] sits on the rim of your plate. It refills each turn and grows by 1. Capturing gives 1 at once. Losing a piece gives 2 on your next turn.\n\nYou draw a card each turn and can hold 8.\n\n[b]Time[/b]: the ray of light at the top of the screen is what is left of your turn. It turns orange at one half and red for the last tenth. When it is gone, the turn ends. You choose how long a turn may take before the match, or play without a clock."],
	["Heroes", "A [b]hero rite[/b] turns a piece into a hero. It keeps its chess moves and gains HP, an ability, 2 item slots and 2 slots for traps and runes.\n\n[b]Supporter[/b]: 1 extra mana each turn, and an ability that helps others.\n[b]Archer[/b]: strikes from where it stands.\n[b]Fighter[/b]: 4 HP and 2 damage.\n[b]Tanker[/b]: 5 HP, and takes hits for allies beside it.\n\nPlain pieces have 1 HP and die to any hit. If an attack does not kill, the attacker stays where it was.\n\n[b]Some heroes cover 2 or 4 squares.[/b] Your pieces step aside for them, enemies do not. They move as one body, hit every enemy they land on, and can be hit on any of their squares.\n\nA hero King still has 1 HP, but gives the whole army an aura. That costs 8 mana and 2 AP."],
	["Cards", "[b]Spells[/b] happen once. [b]Items[/b] and [b]runes[/b] stay on a piece. A plain piece can carry one, a hero more.\n\n[b]Traps[/b] go on your heroes. Your opponent is told that you set one, but not where or what it is.\n\nClick a card and then a glowing square, or drag it onto the board. Cards without a target need a second click."],
	["Land", "[b]Dimension Shift[/b] is in every deck. The first one turns your half into the land of your faction. Each faction gets something else out of its land.\n\nPlay it again to add a whole new board of 8x8 squares beside or behind you. Pieces walk onto it as if it had always been there.\n\nAfter 150 turns the match is a draw."],
	["The screen", "The [b]line at the top[/b] holds the last ten moves of both players. The newest is the largest. Point at one to read it and to see its squares on the board. The big sign on the right is the turn being played, with the time that is left.\n\nClick any piece, your own or your opponent's, to [b]read about it[/b]. Whatever has to do with squares comes with a small map, seen from your side. Point at a line and the squares light up on the real board.\n\nYour [b]tag[/b] at the bottom left shows your action points and what your faction is working towards. Point at a sign to read what it means. Whoever is waiting is dimmed.\n\nClick your [b]deck[/b] to see what is left in it."],
	["Controls", "[b]Left click[/b]: choose a piece, then a glowing square\n[b]Right click[/b] or [b]Esc[/b]: cancel\n[b]Enter[/b]: end the turn\n\n[b]Drag with the right or middle button[/b]: turn the camera\n[b]Shift and drag[/b]: move the camera\n[b]Wheel[/b]: zoom\n[b]Q[/b] and [b]E[/b]: turn left and right\n[b]Space[/b]: camera back to the start\n\nSquares glow [color=#6fd3ff]blue[/color] for moves, [color=#ff6b57]red[/color] for attacks, [color=#c58bff]violet[/color] for ability targets and [color=#ffd257]gold[/color] for cards."],
]

var _text := RichTextLabel.new()
var _title := Look.label("", 38, Look.GOLD, true)
var _art := HBoxContainer.new()
var _tabs: Array[Button] = []

func _init() -> void:
	add_theme_stylebox_override("panel", Dress.frame(Dress.NONE, 0.40, 34.0))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	add_child(row)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	row.add_child(left)
	for i in PAGES.size():
		var b := Look.button(PAGES[i][0], show_page.bind(i), 23, 230)
		_tabs.append(b)
		left.add_child(b)
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(gap)
	left.add_child(Look.button("Back", func(): closed.emit(), 24, 230))
	var right := VBoxContainer.new()
	right.custom_minimum_size = Vector2(960, 800)
	right.add_theme_constant_override("separation", 12)
	row.add_child(right)
	right.add_child(_title)
	_art.add_theme_constant_override("separation", 14)
	_art.custom_minimum_size = Vector2(0, 150)
	right.add_child(_art)
	_text.bbcode_enabled = true
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_text.add_theme_font_size_override("normal_font_size", 26)
	_text.add_theme_font_size_override("bold_font_size", 26)
	right.add_child(_text)
	show_page(0)

func show_page(page: int) -> void:
	_title.text = PAGES[page][0]
	_text.text = PAGES[page][1]
	for i in _tabs.size():
		_tabs[i].add_theme_color_override("font_color", Look.GOLD if i == page else Look.IVORY)
	for c in _art.get_children():
		_art.remove_child(c)
		c.queue_free()
	match page:
		0:
			for base in ["pawn", "knight", "bishop", "rook", "queen", "king"]:
				_art.add_child(Look.picture("res://scr/ui/portraits/normal_%s.png" % base, 138))
		1:
			for i in 3:
				_art.add_child(Look.picture(Dress.path(Dress.NONE, "ap"), 92))
			var gap := Control.new()
			gap.custom_minimum_size = Vector2(60, 0)
			_art.add_child(gap)
			for f in GameData.FACTIONS:
				_art.add_child(Look.picture(Dress.path(f, "mana"), 104))
		2:
			for i in 4:
				_art.add_child(PiecePanel.portrait(Look.hero_art(GameData.FACTIONS[i], ["Knight", "Pawn", "Rook", "Knight"][i], GameData.ROLES[i]), GameData.FACTIONS[i], 146.0))
		3:
			for card in ["insight", "iron_sword", "rune_might", "spike_trap", "rite_fighter", "dimension"]:
				var holder := Control.new()
				holder.custom_minimum_size = CardView.SIZE * 0.43
				var v := CardView.new(card, Dress.NONE)
				v.pivot_offset = Vector2.ZERO
				v.scale = Vector2.ONE * 0.43
				v.mouse_filter = Control.MOUSE_FILTER_IGNORE
				holder.add_child(v)
				_art.add_child(holder)
		4:
			for f in GameData.FACTIONS:
				_art.add_child(Look.picture("res://scr/ui/portraits/tile_%s.png" % Dress.SETS[f].key, 146))
		5:
			for m in [Reach.of_role("Tanker"), Reach.of_card("jump_jets"), Reach.of_card("minefield")]:
				_art.add_child(AreaMap.new(m, [Vector2i.ZERO], 0, "res://scr/ui/portraits/normal_knight.png", 146.0))
				var key := PiecePanel.key(m)
				key.custom_minimum_size = Vector2(120, 0)
				key.size_flags_vertical = Control.SIZE_SHRINK_CENTER
				_art.add_child(key)
	_art.visible = _art.get_child_count() > 0
