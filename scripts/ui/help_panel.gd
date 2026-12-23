## The rules in a few pages.
class_name HelpPanel
extends PanelContainer

signal closed

const PAGES := [
	["The goal", "[b]Take the enemy King.[/b] Everything else is a way to get there.\n\nPieces start with the moves you know from chess, and castling, en passant and promotion work. The difference is what you do with them: turn them into heroes, give them gear, set traps on them, and reshape the board.\n\nThere is no checkmate. If your King can be taken, the game warns you, but you have to deal with it yourself.\n\n[b]Only an attack can take a King.[/b] Spells, abilities and traps cannot."],
	["Your turn", "You get [color=#f0c35e][b]3 action points[/b][/color] (AP) each turn. White gets 2 on the very first turn.\n\n[b]Move or attack[/b] costs 1. Each piece does this once per turn.\n[b]Playing a card[/b] costs 1 and its mana.\n[b]Hero abilities[/b] cost 1 or 2 and then need time to recharge.\n\n[color=#5b9dff][b]Mana[/b][/color] refills each turn and grows by 1. Capturing gives 1 at once. Losing a piece gives 2 on your next turn.\n\nYou draw a card each turn and can hold 8."],
	["Heroes", "A [b]hero rite[/b] turns a piece into a hero. It keeps its chess moves and gains HP, an ability, 2 item slots and 2 slots for traps and runes.\n\n[b]Supporter[/b]: extra mana, healing and spawning.\n[b]Archer[/b]: strikes from where it stands.\n[b]Fighter[/b]: 4 HP and 2 damage.\n[b]Tanker[/b]: 5 HP, and takes hits for allies beside it.\n\n[b]Some heroes cover 2 or 4 squares[/b], such as cavalry, tanks and temples. Point at a piece with a rite to see which. Your pieces step aside for them, enemies do not. They move as one body, hit every enemy they land on, and can be hit on any of their squares.\n\nPlain pieces have 1 HP and die to any hit. If an attack does not kill, the attacker stays where it was.\n\nA hero King still has 1 HP, but the whole army gets an aura. That costs 8 mana and 2 AP."],
	["Cards", "[b]Spells[/b] happen once. [b]Items[/b] and [b]runes[/b] stay on a piece. A plain piece can carry one, a hero more.\n\n[b]Traps[/b] go on your heroes. Your opponent is told that you set one, but not where or what it is.\n\n[b]Dimension Shift[/b] turns your half into your faction's land. Play it again to add a whole new 8x8 board beside or behind you.\n\nIn the hand, click a card and then a glowing square, or drag it onto the board. Cards without a target need a second click."],
	["Iron and Eldritch", "[color=#8fa9c4][b]Iron Sovereignty[/b][/color]\nBishop heroes are Scholars: they [b]Research[/b] tiers that improve every hero (+1 HP, then +1 ability power, then +1 damage) or [b]Synthesize[/b] extra cards. Iron land researches by itself.\n\n[color=#b478e0][b]Eldritch Pact[/b][/color]\nSupporters and Tankers become [b]living structures[/b] that cannot move but spawn Hellings. Touching Hellings can join into a flock that moves as one.\nArchers and Fighters are [b]Virus hosts[/b]. They are weak, return once, and infect whoever kills them. Enough infection makes a piece change sides."],
	["Dragon and Aether", "[color=#ec5a4a][b]Dragon Soul[/b][/color]\nPlay an egg on your King. He cannot move until it hatches, so guard him. The Egg of Wings becomes a [b]Dragon[/b] on four squares, with scales and fire. The Egg of the Eye becomes the [b]Dragon-Eyed[/b], who turns every hero you have or will have into a dragon.\n\n[color=#3fbfbb][b]Aether-Mech[/b][/color]\nFallen pieces leave [b]Scrap[/b]. A hero that picks up 3 evolves.\nWith three heroes of different roles, the King can assemble the [b]MegaMech[/b]: four squares, a body part and ability per hero. When all parts are gone, the King climbs out."],
	["Controls", "[b]Left click[/b]: choose a piece, then a glowing square\n[b]Right click[/b] or [b]Esc[/b]: cancel\n[b]Enter[/b]: end the turn\n\n[b]Drag with the right or middle button[/b]: turn the camera\n[b]Shift and drag[/b]: move the camera\n[b]Wheel[/b]: zoom\n[b]Q[/b] and [b]E[/b]: turn left and right\n[b]Space[/b]: camera back to the start\n\nSquares glow [color=#6fd3ff]blue[/color] for moves, [color=#ff6b57]red[/color] for attacks, [color=#c58bff]violet[/color] for ability targets and [color=#ffd257]gold[/color] for cards."],
]

var _text := RichTextLabel.new()
var _title := Look.label("", 38, Look.GOLD, true)
var _tabs: Array[Button] = []

func _init() -> void:
	theme = Look.theme()
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 26)
	add_child(row)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	row.add_child(left)
	for i in PAGES.size():
		var b := Look.button(PAGES[i][0], _show.bind(i), 23, 230)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		_tabs.append(b)
		left.add_child(b)
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(gap)
	left.add_child(Look.button("Back", func(): closed.emit(), 24, 230))
	var right := VBoxContainer.new()
	right.custom_minimum_size = Vector2(760, 560)
	right.add_theme_constant_override("separation", 12)
	row.add_child(right)
	right.add_child(_title)
	_text.bbcode_enabled = true
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_text.add_theme_font_size_override("normal_font_size", 25)
	_text.add_theme_font_size_override("bold_font_size", 25)
	right.add_child(_text)
	_show(0)

func _show(page: int) -> void:
	_title.text = PAGES[page][0]
	_text.text = PAGES[page][1]
	for i in _tabs.size():
		_tabs[i].add_theme_color_override("font_color", Look.GOLD if i == page else Look.IVORY)
