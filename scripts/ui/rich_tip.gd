class_name RichTip
extends Control

static func give(to: Control, words: String) -> void:
	if to.get_script() == null:
		to.set_script(load("res://scripts/ui/rich_tip.gd"))
	to.tooltip_text = words

func _make_custom_tooltip(words: String) -> Object:
	return Wording.tip(words)
