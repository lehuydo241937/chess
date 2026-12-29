class_name CameraPivot
extends Node3D

signal clicked

@export_group("Sensitivity")
@export var turn_sens: float = 0.25
@export var zoom_step: float = 0.08
@export var key_turn: float = 90.0
@export var key_tilt: float = 50.0
@export var key_move: float = 900.0

@export_group("Clamping")
@export var min_zoom: float = 0.35
@export var max_zoom: float = 2.2
@export var lowest_pitch: float = -24.0
@export var highest_pitch: float = 57.0

const REST_PITCH := 7.0
const FRONT := 0.822
const HIGH_MIDDLE := 0.45
const TILTS := [REST_PITCH, 57.0, -14.0]
const CLOSE := 0.7
const CLICK := 6.0
const QUICK := 16.0
const CALM := 5.0
const FOCUS_PITCH := -9.0

var home := Vector3(8, 2, 8)
var home_zoom := 0.9
var asleep := false:
	set(to):
		asleep = to
		if to:
			_held = 0

var focus := 0.0
var focus_at := Vector3.ZERO
var focus_zoom := 0.3
var focus_turn := 0.0

var _area := Rect2(0, 0, 16, 16)
var _views := [_fresh(), _fresh()]
var _side := 0
var _pace := CALM
var _yaw := -90.0
var _pitch := REST_PITCH
var _zoom := 0.9
var _at := home
var _spot := 0.0
var _held := 0
var _moved := 0.0
var _shake := 0.0
var _cam_rest := Vector3.ZERO

@onready var camera: Camera3D = $Camera3D

static func _fresh() -> Dictionary:
	return {"angle": 0, "turn": 0.0, "tilt": REST_PITCH, "far": 1.0, "move": Vector3.ZERO}

func _ready() -> void:
	_cam_rest = camera.position
	_settle(true)

func _process(delta: float) -> void:
	if not asleep:
		_take_keys(delta)
	_shake = maxf(0.0, _shake - delta * 1.6)
	_ease(1.0 if Session.instant else 1.0 - exp(-_pace * delta))
	_apply()

func _take_keys(delta: float) -> void:
	var turned := Vector2(Input.get_axis("camera_left", "camera_right") * -key_turn, Input.get_axis("camera_down", "camera_up") * key_tilt)
	if turned != Vector2.ZERO:
		turn(turned * delta / turn_sens)
	var way := Input.get_vector("camera_move_right", "camera_move_left", "camera_back", "camera_ahead")
	if way != Vector2.ZERO:
		move(way * key_move * delta)

func view() -> Dictionary:
	return _views[_side]

func is_home() -> bool:
	var v := view()
	return absf(v.turn) < 0.01 and v.tilt == REST_PITCH and is_equal_approx(v.far, 1.0) and v.move == Vector3.ZERO

func turn(way: Vector2) -> void:
	var v := view()
	v.turn = wrapf(v.turn - way.x * turn_sens, -180.0, 180.0)
	v.tilt = clampf(v.tilt + way.y * turn_sens, lowest_pitch, highest_pitch)
	_pace = QUICK

func move(way: Vector2) -> void:
	var v := view()
	var right := camera.global_basis.x
	var ahead := Vector3.UP.cross(right)
	var unit := camera.global_position.distance_to(_at) * 2.0 * tan(deg_to_rad(camera.fov / 2.0)) / get_viewport().get_visible_rect().size.y
	var to: Vector3 = home + v.move + (ahead * way.y - right * way.x) * unit
	v.move = Vector3(clampf(to.x, _area.position.x, _area.end.x), home.y, clampf(to.z, _area.position.y, _area.end.y)) - home
	_pace = QUICK

func zoom(by: float) -> void:
	var v := view()
	v.far = clampf(home_zoom * v.far + by, min_zoom, max_zoom) / home_zoom
	_pace = QUICK

func next_angle() -> void:
	var v := view()
	v.angle = (v.angle + 1) % TILTS.size()
	v.tilt = TILTS[v.angle]
	v.far = _far(v.angle)
	v.move = Vector3.ZERO
	_settle()

func _far(angle: int) -> float:
	var above := maxf(_area.size.y / 16.0 * 1.02, _area.size.x / 16.0 * 0.56)
	return [1.0, above / home_zoom, CLOSE][angle]

func grab(button: int) -> void:
	_held = button
	_moved = 0.0

func was_dragged() -> bool:
	return _moved > CLICK

func is_dragging() -> bool:
	return _held != 0 and was_dragged()

func to_player() -> Vector3:
	return Vector3(-cos(deg_to_rad(_yaw)), 0, sin(deg_to_rad(_yaw)))

func shake(amount := 0.6) -> void:
	_shake = maxf(_shake, amount)

func _input(event: InputEvent) -> void:
	if _held == 0:
		return
	if event is InputEventMouseButton and event.button_index == _held and not event.pressed:
		_held = 0
		if event.button_index != MOUSE_BUTTON_MIDDLE and not was_dragged():
			clicked.emit()
	elif event is InputEventMouseMotion:
		_moved += event.relative.length()
		if not was_dragged():
			return
		if _held == MOUSE_BUTTON_MIDDLE or event.shift_pressed:
			move(event.relative)
		else:
			turn(event.relative)

func _unhandled_input(event: InputEvent) -> void:
	if asleep:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_MIDDLE, MOUSE_BUTTON_RIGHT]:
		grab(event.button_index)
	elif event.is_action_pressed("wheel_up") or event.is_action_pressed("zoom_in"):
		zoom(-zoom_step)
	elif event.is_action_pressed("wheel_down") or event.is_action_pressed("zoom_out"):
		zoom(zoom_step)
	elif event.is_action_pressed("camera_reset"):
		go_home()
	elif event.is_action_pressed("camera_angle"):
		next_angle()

func begin(side: int) -> void:
	_views = [_fresh(), _fresh()]
	look_from(side, true)

func look_from(side: int, at_once := false) -> void:
	_side = side
	_settle(at_once)

func go_home(at_once := false) -> void:
	_views[_side] = _fresh()
	_settle(at_once)

func frame(area: Rect2) -> void:
	var ready_made := _views.map(func(v): return is_equal_approx(v.far, _far(v.angle)))
	_area = area
	home = Vector3(area.get_center().x, 2, area.get_center().y)
	home_zoom = clampf(maxf(area.size.x / 16.0 * 0.62, area.size.y / 16.0 * 0.66 + 0.24), 0.9, max_zoom)
	for i in _views.size():
		_views[i].move = Vector3.ZERO
		if ready_made[i]:
			_views[i].far = _far(_views[i].angle)
	_settle()

func _settle(at_once := false) -> void:
	_pace = CALM
	if at_once or Session.instant:
		_ease(1.0)
		_apply()

func _ease(part: float) -> void:
	var v := view()
	var goal: float = (-90.0 if _side == 0 else 90.0) + v.turn
	_yaw = goal + wrapf(_yaw - goal, -180.0, 180.0) * (1.0 - part)
	_pitch = lerpf(_pitch, v.tilt, part)
	_zoom = lerpf(_zoom, clampf(home_zoom * v.far, min_zoom, max_zoom), part)
	_at = _at.lerp(home + v.move, part)
	_spot = lerpf(_spot, _rest_spot(), part)

func _apply() -> void:
	position = _at + to_player() * _ahead_of_pivot()
	basis = Basis(Vector3.UP, deg_to_rad(_yaw + focus_turn * focus)) * Basis(Vector3.BACK, deg_to_rad(-lerpf(_pitch, FOCUS_PITCH, focus)))
	var close := camera.basis.z * _cam_rest.length() * focus_zoom + basis.inverse() * (focus_at - position)
	camera.position = (_cam_rest * _zoom).lerp(close, focus) + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * _shake * 0.25

func _seat(pitch: float, far: float) -> Vector2:
	return Vector2.from_angle(atan2(_cam_rest.y, absf(_cam_rest.x)) + deg_to_rad(pitch)) * _cam_rest.length() * far

func _down(pitch: float) -> float:
	return asin(camera.basis.z.y) + deg_to_rad(pitch)

func _half_view() -> float:
	return tan(deg_to_rad(camera.fov / 2.0))

func _rest_spot() -> float:
	var seat := _seat(REST_PITCH, home_zoom)
	var front_ray := _down(REST_PITCH) + atan((2.0 * FRONT - 1.0) * _half_view())
	var to_middle := seat.y / tan(front_ray) + _area.size.y / 2.0
	return tan(atan2(seat.y, to_middle) - _down(REST_PITCH)) / _half_view()

func _ahead_of_pivot() -> float:
	var seat := _seat(_pitch, _zoom)
	var high := clampf((_pitch - REST_PITCH) / (highest_pitch - REST_PITCH), 0.0, 1.0)
	var ray := _down(_pitch) + atan(lerpf(_spot, 2.0 * HIGH_MIDDLE - 1.0, high) * _half_view())
	return seat.y / tan(maxf(ray, 0.07)) - seat.x
