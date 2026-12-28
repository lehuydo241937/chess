class_name CameraPivot
extends Node3D

@export_group("Sensitivity")
@export var orbit_sens: float = 0.25
@export var pan_sens: float = 0.02
@export var zoom_step: float = 0.08

@export_group("Clamping")
@export var min_zoom: float = 0.35
@export var max_zoom: float = 1.9
@export var lowest_pitch: float = -24.0
@export var highest_pitch: float = 44.0

var home := Vector3(8, 2, 8)
var home_zoom := 0.9
var _home_yaw := -90.0
const REST_PITCH := 7.0
const FRONT := 0.822
var _half_depth := 8.0

var focus := 0.0
var focus_at := Vector3.ZERO
var focus_zoom := 0.3
var focus_turn := 0.0
const FOCUS_PITCH := -9.0

var _yaw := -90.0
var _pitch := REST_PITCH
var _zoom := 0.9
var _goal_zoom := 0.9
var _dragging := false
var _moved := 0.0
var _shake := 0.0
var _cam_rest := Vector3.ZERO
var _tween: Tween

@onready var camera: Camera3D = $Camera3D

func _ready() -> void:
	_cam_rest = camera.position
	_apply()

func _process(delta: float) -> void:
	_zoom = lerpf(_zoom, _goal_zoom, 1.0 - exp(-12.0 * delta))
	_shake = maxf(0.0, _shake - delta * 1.6)
	var turn := Input.get_axis("camera_left", "camera_right")
	if turn != 0.0:
		_yaw += turn * 90.0 * delta
	_apply()

func _apply() -> void:
	basis = Basis(Vector3.UP, deg_to_rad(_yaw + focus_turn * focus)) * Basis(Vector3.BACK, deg_to_rad(-lerpf(_pitch, FOCUS_PITCH, focus)))
	var close := camera.basis.z * _cam_rest.length() * focus_zoom + basis.inverse() * (focus_at - position)
	camera.position = (_cam_rest * _zoom).lerp(close, focus) + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * _shake * 0.25

func was_dragged() -> bool:
	return _moved > 6.0

func shake(amount := 0.6) -> void:
	_shake = maxf(_shake, amount)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index in [MOUSE_BUTTON_MIDDLE, MOUSE_BUTTON_RIGHT]:
			_dragging = event.pressed
			if event.pressed:
				_moved = 0.0
	elif event is InputEventMouseMotion and _dragging:
		_moved += event.relative.length()
		if Input.is_key_pressed(KEY_SHIFT):
			var right := camera.global_basis.x
			var ahead := Vector3.UP.cross(right)
			global_position += (ahead * event.relative.y - right * event.relative.x) * pan_sens * _zoom
		else:
			_yaw -= event.relative.x * orbit_sens
			_pitch = clampf(_pitch + event.relative.y * orbit_sens, lowest_pitch, highest_pitch)
	if event.is_action_pressed("wheel_up") or event.is_action_pressed("zoom_in"):
		_goal_zoom = clampf(_goal_zoom - zoom_step, min_zoom, max_zoom)
	elif event.is_action_pressed("wheel_down") or event.is_action_pressed("zoom_out"):
		_goal_zoom = clampf(_goal_zoom + zoom_step, min_zoom, max_zoom)
	elif event.is_action_pressed("camera_reset"):
		go_home()

func look_from(side: int, at_once := false) -> void:
	_home_yaw = -90.0 if side == 0 else 90.0
	go_home(at_once)

func _rest() -> Vector3:
	var near := Vector3(0, 0, -1 if _home_yaw < 0 else 1)
	return home + near * _shift()

func _shift() -> float:
	var arm := _cam_rest * home_zoom
	var up := atan2(arm.y, absf(arm.x)) + deg_to_rad(REST_PITCH)
	var down := asin(camera.basis.z.y) + deg_to_rad(REST_PITCH)
	var ray := down + atan((2.0 * FRONT - 1.0) * tan(deg_to_rad(camera.fov / 2.0)))
	var height := arm.length() * sin(up)
	return _half_depth - (arm.length() * cos(up) - height / tan(ray))

func go_home(at_once := false) -> void:
	_goal_zoom = home_zoom
	if _tween != null:
		_tween.kill()
	_yaw = _home_yaw + wrapf(_yaw - _home_yaw, -180.0, 180.0)
	if at_once or Session.instant:
		_yaw = _home_yaw
		_pitch = REST_PITCH
		_zoom = home_zoom
		position = _rest()
		_apply()
		return
	_tween = create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_property(self, "position", _rest(), 0.8)
	_tween.tween_property(self, "_yaw", _home_yaw, 0.8)
	_tween.tween_property(self, "_pitch", REST_PITCH, 0.8)

func frame(area: Rect2) -> void:
	home = Vector3(area.get_center().x, 2, area.get_center().y)
	_half_depth = area.size.y / 2.0
	home_zoom = clampf(maxf(area.size.x / 16.0 * 0.62, area.size.y / 16.0 * 0.66 + 0.24), 0.9, max_zoom)
	go_home()
