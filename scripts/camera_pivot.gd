extends Node3D

@export_group("Sensitivity")
@export var orbit_sens: float = 0.25
@export var pan_sens: float = 0.01
@export var zoom_sens: float = 0.05

@export_group("Clamping")
@export var min_zoom: float = -10.0
@export var max_zoom: float = 2.0
var curr_zoom: float = 1.0

var _is_middle_mouse_held: bool = false
var _is_resetting: bool = false


# Spherical Coordinates
var _yaw: float = 0
var _pitch: float = 0

# Default Values (for reset)
var _default_yaw: float
var _default_pitch: float
var _default_pivot_pos: Vector3
var _default_cam_pos: Vector3

func _ready():
	_yaw = rotation_degrees.y
	_pitch = rotation_degrees.x
	
	_default_yaw = _yaw
	_default_pitch = _pitch
	_default_pivot_pos = global_position
	_default_cam_pos = $Camera3D.position

func _process(_delta):
	# Always look at the pivot center
	#$Camera3D.look_at(global_position)
	pass
func _unhandled_input(event: InputEvent):
	if _is_resetting: return
	
	# Reset Camera (Space Key)
	if event is InputEventKey and event.pressed and event.keycode == KEY_SPACE:
		_reset_camera()
		return

	# Mouse Button Logic
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_MIDDLE:
			_is_middle_mouse_held = event.pressed
		
		# Zoom (New Input Actions)
	if event.is_action_pressed("wheel_up"):
		var old_zoom = curr_zoom
		curr_zoom = clamp(curr_zoom - 1, min_zoom, max_zoom)
		print(zoom_sens * curr_zoom)
		$Camera3D.position.x = _default_cam_pos.x * (1 + zoom_sens * curr_zoom)
		$Camera3D.position.y = _default_cam_pos.y * (1 + zoom_sens * curr_zoom)
		$Camera3D.position.z = _default_cam_pos.z * (1 + zoom_sens * curr_zoom)
		get_viewport().set_input_as_handled()
		return # Thoát hàm luôn để an toàn
		
	if event.is_action_pressed("wheel_down"):
		var old_zoom = curr_zoom
		curr_zoom = clamp(curr_zoom + 1, min_zoom, max_zoom)
		print(zoom_sens * curr_zoom)
		$Camera3D.position.x = _default_cam_pos.x * (1 + zoom_sens * curr_zoom)
		$Camera3D.position.y = _default_cam_pos.y * (1 + zoom_sens * curr_zoom)
		$Camera3D.position.z = _default_cam_pos.z * (1 + zoom_sens * curr_zoom)
		get_viewport().set_input_as_handled()
		return # Thoát hàm luôn để an toàn

	# Mouse Motion Logic
	if event is InputEventMouseMotion:
		# Chỉ cho phép di chuyển/quay khi nhấn giữ chuột giữa thực sự
		if _is_middle_mouse_held:
			if Input.is_key_pressed(KEY_SHIFT):
				# Pan (Shift + Middle Mouse) - Standard Blender Pan
				var right = $Camera3D.global_transform.basis.x
				var up = $Camera3D.global_transform.basis.y
				global_position += (-right * event.relative.x + up * event.relative.y) * pan_sens
			else:
				# Orbit (Middle Mouse Only) - Spherical Logic
				_yaw -= event.relative.x * orbit_sens
				_pitch -= event.relative.y * orbit_sens
				_pitch = clamp(_pitch, -89, 89)
				
				rotation_degrees.y = _yaw
				rotation_degrees.z = _pitch


func _reset_camera():
	_is_resetting = true
	var tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_QUINT).set_ease(Tween.EASE_OUT)
	tween.tween_property(self, "global_position", _default_pivot_pos, 0.5)
	tween.tween_property(self, "_yaw", _default_yaw, 0.5)
	tween.tween_property(self, "_pitch", _default_pitch, 0.5)
	
	# Tween node properties to match variables
	tween.tween_property(self, "rotation_degrees:y", _default_yaw, 0.5)
	tween.tween_property(self, "rotation_degrees:z", _default_pitch, 0.5)
	
	tween.finished.connect(func(): _is_resetting = false)
