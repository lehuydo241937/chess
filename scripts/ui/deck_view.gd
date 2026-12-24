## What is left in the player's own deck, by type, never in the order of drawing.
class_name DeckView
extends PanelContainer

signal closed

const SMALL := 0.60
const HINT := "Sorted by type. This is not the order you will draw them in."
const EMPTY := "Your deck is empty. Your used cards are shuffled and become the new deck."

## card -> how many of it
var cards := {}
var hint := ""

func _init(deck: Array, faction: String) -> void:
	theme = Dress.theme(faction)
	add_theme_stylebox_override("panel", Dress.frame(faction, 0.40, 34.0))
	var order: Array = Look.TYPE_NAME.keys()
	var sorted := deck.duplicate()
	sorted.sort_custom(func(a, b):
		var ta := order.find(GameData.cards[a].type)
		var tb := order.find(GameData.cards[b].type)
		return ta < tb if ta != tb else GameData.cards[a].name < GameData.cards[b].name)
	for card in sorted:
		cards[card] = cards.get(card, 0) + 1
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 14)
	add_child(col)
	var head := HBoxContainer.new()
	col.add_child(head)
	var title := Look.label("Your deck", 38, Dress.accent(faction), true)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	head.add_child(Look.label("%d card%s left" % [deck.size(), "" if deck.size() == 1 else "s"], 24, Look.MUTED))
	var flow := HFlowContainer.new()
	flow.custom_minimum_size = Vector2(1290, 0)
	flow.add_theme_constant_override("h_separation", 30)
	flow.add_theme_constant_override("v_separation", 16)
	col.add_child(flow)
	for type in order:
		var some := cards.keys().filter(func(c): return GameData.cards[c].type == type)
		if some.is_empty():
			continue
		var group := VBoxContainer.new()
		group.add_theme_constant_override("separation", 8)
		flow.add_child(group)
		group.add_child(Look.label(Look.TYPE_NAME[type], 20, Dress.accent(faction), true))
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		group.add_child(row)
		for card in some:
			row.add_child(_stack(card, faction, cards[card]))
	hint = HINT if not deck.is_empty() else EMPTY
	var foot := HBoxContainer.new()
	col.add_child(foot)
	var line := Look.label(hint, 21, Look.MUTED)
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	foot.add_child(line)
	foot.add_child(Look.button("Close", func(): closed.emit(), 24, 170))

## One card, with its copies peeping out behind it.
func _stack(card: String, faction: String, n: int) -> Control:
	var holder := Control.new()
	holder.custom_minimum_size = CardView.SIZE * SMALL + Vector2(16, 14)
	for i in range(mini(n, 3) - 1, -1, -1):
		var v := CardView.new(card, faction)
		v.tooltip_text = Glossary.tip(GameData.card_text(card, faction))
		v.pivot_offset = Vector2.ZERO
		v.scale = Vector2.ONE * SMALL
		v.position = Vector2(4 + i * 6, 14 - i * 6)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if i > 0:
			v.modulate = Color(0.55, 0.55, 0.6)
		holder.add_child(v)
	if n > 1:
		var badge := Look.label("x%d" % n, 26, Look.IVORY, true)
		badge.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.05, 0.95))
		badge.add_theme_constant_override("outline_size", 10)
		badge.position = Vector2(CardView.SIZE.x * SMALL - 34, 12)
		holder.add_child(badge)
	return holder
