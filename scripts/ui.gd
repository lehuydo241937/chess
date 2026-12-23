extends Node2D

@onready var label = $RichTextLabel
@onready var move_button = $Move
@onready var skill_button = $Skill


signal test_button_press

# Called when the node enters the scene tree for the first time.
func _ready() -> void:
	pass # Replace with function body.


# Called every frame. 'delta' is the elapsed time since the previous frame.
func _process(delta: float) -> void:
	label.text = "White" if get_parent().is_white_turn else "Nig"
	pass


func _on_button_pressed() -> void:
	emit_signal("test_button_press")
	pass # Replace with function body.

func _update_button_visible() -> void:
	move_button.visible =  not move_button.visible
	skill_button.visible =  not skill_button.visible
	 
