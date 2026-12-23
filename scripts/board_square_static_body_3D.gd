## The rising sparks around the square under the mouse. There is one of these and it
## follows the pointer, instead of four emitters on every single square.
extends Node3D

@onready var _sides := find_children("*", "CPUParticles3D", true, false)

var is_glow := false:
	set(value):
		is_glow = value
		for p: CPUParticles3D in _sides:
			p.emitting = value

func _ready() -> void:
	var frame := Square.make_glow()
	frame.position.y = 0.06
	frame.set_instance_shader_parameter("tint", Square.TINTS.hover)
	frame.set_instance_shader_parameter("shape", Square.SHAPES.hover)
	add_child(frame)
