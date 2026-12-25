## One line at the bottom of the screen: how to use what has just been chosen. It goes away with
## the choice, and *Settings > Hints* turns it off.
class_name HintBar
extends PanelContainer

## What to click, by the first word of the target in cards.json and skills.json.
const CLICK := {"enemy": "a glowing enemy", "ally": "one of your glowing pieces", "king": "your glowing King", "rebuild": "one of your glowing pieces",
	"empty": "a glowing square", "home": "a glowing square"}

var _text := Look.label("", 24, Look.IVORY)

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 22)
	add_child(row)
	row.add_child(_text)
	row.add_child(Look.label("Right click: cancel", 20, Look.MUTED))
	visible = false

## `u` uses the ability in `tool`. `at_once`: the card in it is played as it is.
func tell(u: UnitState, tool: Dictionary, at_once: bool, faction: String) -> void:
	_text.text = _line(u, tool, at_once) if Session.hints else ""
	visible = _text.text != ""
	if visible:
		add_theme_stylebox_override("panel", Look.box(Color(Dress.fill(faction), 0.94), Dress.accent(faction), 1, 8, 9))
		reset_size()

static func _line(u: UnitState, tool: Dictionary, at_once: bool) -> String:
	if tool.has("skill") and u != null:
		var d: Dictionary = GameData.skills[tool.skill]
		if d.target.begins_with("self"):
			return "%s: click the glowing %s to use it." % [d.name, u.title().trim_prefix("The ")]
		return "%s: click %s." % [d.name, CLICK[d.target.get_slice("_", 0)]]
	if tool.has("card"):
		var d: Dictionary = GameData.cards[tool.card]
		if at_once:
			return "%s: click the card to play it, or drag it onto the board." % d.name
		if d.target != "section":  # the kinds of land stand there to choose from
			return "%s: click %s." % [d.name, CLICK[d.target.get_slice("_", 0)]]
	return ""

func text() -> String:
	return _text.text if visible else ""
