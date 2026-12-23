extends StaticBody3D

@onready var particle_plate_North = $CPUParticles3D # The mesh we made in step 1
@onready var particle_plate_South = $CPUParticles3D2 # The mesh we made in step 1
@onready var particle_plate_East = $CPUParticles3D3 # The mesh we made in step 1
@onready var particle_plate_West = $CPUParticles3D4 # The mesh we made in step 1

@onready var plate_North_emit_allow = true
@onready var plate_South_emit_allow = true
@onready var plate_East_emit_allow = true
@onready var plate_West_emit_allow = true


@export var glow_speed: float = 10.0
@export var max_glow_intensity: float = 2.0

var is_glow: bool = false
var current_glow: float = 0.0

func _ready():
	# Ensure the mouse detection signals are connected
	mouse_entered.connect(_on_mouse_entered)
	mouse_exited.connect(_on_mouse_exited)

func _on_mouse_entered():
	is_glow = true

func _on_mouse_exited():
	is_glow = false

func _process(delta):
	particle_plate_North.emitting = is_glow && plate_North_emit_allow
	particle_plate_South.emitting = is_glow && plate_South_emit_allow
	particle_plate_East.emitting = is_glow && plate_East_emit_allow
	particle_plate_West.emitting = is_glow && plate_West_emit_allow
	
	
	
	## Smoothly transition the glow up or down
	#var target = max_glow_intensity if is_glow else 0.0
	#current_glow = lerp(current_glow, target, delta * glow_speed)
	#
	## Apply to the material
	#var mat = glow_plate.get_active_material(0)
	#if mat:
		## Adjust transparency and emission energy
		#mat.albedo_color.a = clamp(current_glow / max_glow_intensity, 0, 0.5)
		#mat.emission_energy_multiplier = current_glow
	
