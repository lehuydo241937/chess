class_name HelpPanel
extends PanelContainer

signal closed

const PAGES := [
	["The basics", "[b]Kill the enemy King to win.[/b]\n\nClick a piece, then a glowing square: [color=#6fd3ff]blue[/color] to move, [color=#ff6b57]red[/color] to attack.\nFor an ability click it in the panel on the right, then a [color=#c58bff]violet[/color] square. For a card click the card, then a [color=#ffd257]gold[/color] one.\n\nYou have [color=#f0c35e][b]3 actions[/b][/color] each turn. White has 2 on the very first turn.\n\n[b]Move or attack[/b]: 1 action, once per turn for each piece.\n[b]Play a card[/b]: 1 action and its mana.\n[b]Use an ability[/b]: 1 or 2 actions. A hero can move and use its ability in the same turn.\n\nThen press End turn."],
	["Fighting", "The pieces move as in chess. The difference: they have [b]HP[/b] and [b]attack damage[/b].\n\nAn attack that kills moves the attacker onto the square. If the target survives, it stays hurt and the attacker stays where it was.\n\nPlain pieces have 1 HP, so any hit kills them. Heroes have more.\n\n[b]Only an attack can kill a King[/b] or set off a trap. An attack is a piece striking with its own move or shot, not a card or an ability. Those only take his shield and scales.\n\n[b]There is no checkmate.[/b] A red warning tells you when enemy pieces can kill your King from where they stand. It cannot know their cards and abilities. Saving him is up to you.\n\nCastling, en passant and promotion work as in chess. After 150 turns the match is a draw."],
	["Heroes", "A [b]Hero rite[/b] turns a plain piece into a hero. Most heroes keep the moves of their piece. A Pawn hero goes one square in any direction. A new hero can act at once.\n\n[b]Supporter[/b]: 3 HP, 1 attack damage. Helps others. The first one gives 1 mana each turn.\n[b]Archer[/b]: 3 HP, 1 attack damage. Attacks without leaving its square.\n[b]Fighter[/b]: 4 HP, 2 attack damage.\n[b]Tanker[/b]: 5 HP, 1 attack damage. Takes the hit when a piece next to it is attacked, once per enemy turn.\n\n[b]It matters which piece you turn.[/b] Rook: 1 more HP. Knight: a kill gives 1 action back. Bishop: its ability is ready every turn. Queen: ability stronger by 1. King: stays at 1 HP, but helps all your heroes.\n\nSome heroes cover 2 or 4 squares. They hit every enemy they land on, and can be hit on each of their squares."],
	["Mana and cards", "[b]Mana[/b] pays for cards. You get 1 on turn 1, 2 on turn 2 and so on, up to 10. What you do not use is lost.\nIf you kill a chess piece or a hero, you get 1 at once.\nIf you lose one, you get 2 more next turn.\nYou never have more than 12.\n\nYou draw 1 card each turn and can hold 8. An empty deck is filled again with your used cards.\n\n[b]Spell[/b]: works once.\n[b]Item[/b] and [b]rune[/b]: stay on a piece and make it better. A plain piece has room for one of them. A hero has 2 places for items, and 2 for runes and traps.\n[b]Trap[/b]: goes on a hero and works once, when that hero is attacked. Your opponent only learns that you have set one.\n\nClick a card, then a glowing square, or drag it there. A card without a target is played by dragging it onto the board or with two clicks."],
	["Land", "[b]Dimension Shift[/b] is in every deck.\n\nThe first one turns your half of the board into land of your faction. Land helps you every turn. What it does depends on the faction, and the card tells you.\n\nThe next ones add a whole new board next to yours, up to two of them. Eldritch may make its own land stronger instead.\n\n[b]More factions[/b]: you start with one. Finish a match with your newest faction, won or lost, to unlock the next one. The Compendium explains each faction, its heroes and its cards."],
	["The screen", "[b]Top[/b]: the last ten moves, the newest is the largest. Point at one to read what it did. The big sign is the turn. The ray of light is your time: orange means half is left, red the last tenth.\n\n[b]Bottom left[/b]: your tag with actions, mana on its rim, and what your faction works towards. Point at a sign to read about it.\n\n[b]Any piece[/b]: point at it to see its HP, moves and ability. The small maps show which squares are meant. Click an enemy to see where it can go next.\n\n[b]Bars over a piece[/b]: HP. White is shield, gold are scales. Signs above it tell of infection, items, runes and your own traps.\n\n[b]Your deck[/b]: click it to see what is left in it."],
	["Words", ""],
	["Controls", "[b]Left click[/b]: choose a piece or card, then a glowing square\n[b]Right click[/b] or [b]Esc[/b]: cancel\n[b]Enter[/b]: end the turn\n[b]Ctrl and Z[/b]: undo, only against the computer. It leads back to the start of your turn. If you have done nothing yet, to that of your last turn. It works again after your next move.\n\n[b]V[/b] or the camera sign at the top right: next camera angle\n[b]Drag with the right button[/b]: turn and tilt the camera. Beside the board the left button does it too.\n[b]Drag with the middle button[/b], or with [b]Shift[/b]: move the camera\n[b]W A S D[/b] or the arrows: move, [b]Q E[/b]: turn, [b]R F[/b]: tilt\n[b]Wheel[/b]: zoom\n[b]Space[/b]: camera back to the start"],
]

const LETTERS := 27

var _text := RichTextLabel.new()
var _faction: String
var _title := Look.label("", 38, Look.GOLD, true)
var _art := HBoxContainer.new()
var _tabs: Array[Button] = []

func _init(faction := Dress.NONE) -> void:
	_faction = faction
	theme = Dress.theme(faction)
	add_theme_stylebox_override("panel", Dress.frame(faction, 0.40, 34.0))
	_title.add_theme_color_override("font_color", Dress.accent(faction))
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
	_text.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_text.add_theme_font_size_override("normal_font_size", LETTERS)
	_text.add_theme_font_size_override("bold_font_size", LETTERS)
	right.add_child(_text)
	show_page(0)

func show_page(page: int) -> void:
	_title.text = PAGES[page][0]
	var words: bool = PAGES[page][0] == "Words"
	var text: String = (PAGES[page][1] if not words else "\n\n".join(Glossary.words_of("").map(func(w): return "[color=#f0c35e][b]%s[/b][/color]  %s" % [w.name, w.text])) + "\n\nThe words of one faction, such as research or infection, stand with it in the Compendium.").replace("f0c35e", Dress.accent(_faction).to_html(false))
	_text.text = Keywords.dressed(text) if PAGES[page][0] != "Controls" else text
	for i in _tabs.size():
		_tabs[i].add_theme_color_override("font_color", Dress.accent(_faction) if i == page else Look.IVORY)
	for c in _art.get_children():
		_art.remove_child(c)
		c.queue_free()
	match PAGES[page][0]:
		"Fighting":
			for base in ["pawn", "knight", "bishop", "rook", "queen", "king"]:
				_art.add_child(Look.picture("res://scr/ui/portraits/normal_%s.png" % base, 138))
		"The basics":
			for i in 3:
				_art.add_child(Look.picture(Dress.path(Dress.NONE, "ap"), 92))
			var gap := Control.new()
			gap.custom_minimum_size = Vector2(60, 0)
			_art.add_child(gap)
			for f in GameData.FACTIONS:
				_art.add_child(Look.picture(Dress.path(f, "mana"), 104))
		"Heroes":
			for i in 4:
				_art.add_child(PiecePanel.portrait(Look.hero_art(GameData.FACTIONS[i], ["Knight", "Pawn", "Rook", "Knight"][i], GameData.ROLES[i]), GameData.FACTIONS[i], 146.0))
		"Mana and cards":
			for card in ["insight", "iron_sword", "rune_might", "spike_trap", "rite_fighter", "dimension"]:
				var holder := Control.new()
				holder.custom_minimum_size = CardView.SIZE * 0.43
				var v := CardView.new(card, Dress.NONE)
				v.pivot_offset = Vector2.ZERO
				v.scale = Vector2.ONE * 0.43
				v.mouse_filter = Control.MOUSE_FILTER_IGNORE
				holder.add_child(v)
				_art.add_child(holder)
		"Land":
			for f in GameData.FACTIONS:
				_art.add_child(Look.picture("res://scr/ui/portraits/tile_%s.png" % Dress.SETS[f].key, 146))
		"The screen":
			for m in [Reach.of_role("Tanker"), Reach.of_card("jump_jets"), Reach.of_card("minefield")]:
				_art.add_child(AreaMap.new(m, [Vector2i.ZERO], 0, "res://scr/ui/portraits/normal_knight.png", 146.0))
				var key := PiecePanel.key(m)
				key.custom_minimum_size = Vector2(120, 0)
				key.size_flags_vertical = Control.SIZE_SHRINK_CENTER
				_art.add_child(key)
	_art.visible = _art.get_child_count() > 0
