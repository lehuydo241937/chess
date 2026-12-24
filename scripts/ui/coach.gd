## Short hints beside the board for somebody who plays a faction for the first time. The first
## match of all explains the basics turn by turn, a new faction only its plan.
class_name Coach
extends PanelContainer

const WIDE := 384.0
const FIRST := [
	"Kill the enemy King to win.\nYou have 2 actions now, later 3 each turn. Every move, attack, card or ability costs one.\nClick a piece, then a glowing square.",
	"A card costs 1 action and the mana in its corner. You get more mana every turn.\nA Hero rite is the best start: it turns a weak piece into a strong hero.",
	"Click a hero to see its ability. It can move and use its ability in the same turn.\nPlain pieces die to any hit, heroes do not.",
]
const PLAN := {
	"Iron Sovereignty": "The Iron plan: make heroes of your Bishops and let them Research.\nAt 3, 7 and 12 points all your heroes get stronger.",
	"Eldritch Pact": "The Eldritch plan: Supporters are buildings that spawn Hellings. Archers and Fighters want to die, because their killers get infected.\nInfected pieces change to your side.",
	"Dragon Soul": "The Dragon plan: play an egg card on your King and guard him until he hatches as a dragon.\nTankers next to him take hits for him.",
	"Aether-Mech": "The Aether plan: let heroes step on Scrap, with 3 they evolve.\nWith heroes of 3 different classes your King can build the MegaMech.",
}

var _text := Look.paragraph("", 21, Look.IVORY)
var _closed := false

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	custom_minimum_size = Vector2(WIDE, 0)
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	add_child(col)
	_text.custom_minimum_size = Vector2(WIDE - 32, 0)
	col.add_child(_text)
	var ok := Look.button("Got it", dismiss, 19, 110)
	ok.size_flags_horizontal = Control.SIZE_SHRINK_END
	col.add_child(ok)
	visible = false

## `known`: the factions this person has played to the end before.
func refresh(faction: String, turn: int, known: Array, person: bool) -> void:
	var lines: Array = [PLAN.get(faction, "")]
	if known.is_empty():
		lines = FIRST + lines
	var line: String = lines[turn - 1] if turn <= lines.size() else ""
	visible = person and not _closed and not faction in known and line != ""
	if visible and _text.text != line:
		_text.text = line  # the box hangs on its lower edge and grows upwards by itself

func dismiss() -> void:
	_closed = true
	visible = false

func text() -> String:
	return _text.text if visible else ""
