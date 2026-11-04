extends Node3D

## The table lies flat on the XZ plane (y = 0), centered at the origin.
## TABLE_SIZE must match the board_view's drawn pixel size (640x640) in
## aspect so clicks map 1:1; it does not need to match in literal units.
const TABLE_SIZE := Vector2(8.0, 8.0)
const DEFAULT_DISTANCE := 12.8
const FLIP_DURATION := 0.6
const DRAG_THRESHOLD := 6.0
const ROTATE_SENSITIVITY := 0.01 # radians per pixel, horizontal drag
const TILT_SENSITIVITY := 0.01 # radians per pixel, vertical drag
const MIN_PHI := deg_to_rad(15.0)
const MAX_PHI := deg_to_rad(80.0)
const START_PHI := deg_to_rad(38.66) # matches the old fixed radius/height view
const MIN_DISTANCE := 5.0
const MAX_DISTANCE := 22.0
const ZOOM_STEP := 1.0
const SMOOTHING := 8.0 # higher = catches up to target faster

# shortcut: Side.BLACK == 1 (matches board_view.gd's enum order); duplicating
# the literal here avoids a cross-script enum dependency for one comparison.
const SIDE_BLACK := 1

@onready var sub_viewport: SubViewport = $SubViewport
@onready var board_view: Node2D = $SubViewport/BoardView
@onready var camera: Camera3D = $Camera3D
@onready var table_mesh: MeshInstance3D = $Table

## All player/turn camera motion sets these targets; _process eases the
## actual camera_* values toward them every frame, so every kind of camera
## move (drag, zoom, reset, turn-flip) animates smoothly through one path.
var camera_theta: float = 0.0 # azimuth; 0 = white POV, PI = black POV
var camera_phi: float = START_PHI # elevation
var camera_distance: float = DEFAULT_DISTANCE
var target_theta: float = 0.0
var target_phi: float = START_PHI
var target_distance: float = DEFAULT_DISTANCE

var dragging: bool = false
var drag_started: bool = false
var press_pos: Vector2 = Vector2.ZERO
var last_mouse_pos: Vector2 = Vector2.ZERO

func _ready() -> void:
	_build_table_mesh()
	_update_camera()
	board_view.turn_changed.connect(_on_turn_changed)

func _build_table_mesh() -> void:
	var w = TABLE_SIZE.x / 2.0
	var d = TABLE_SIZE.y / 2.0
	var a = Vector3(-w, 0, -d)
	var b = Vector3(w, 0, -d)
	var c = Vector3(w, 0, d)
	var e = Vector3(-w, 0, d)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_uv(Vector2(0, 0)); st.add_vertex(a)
	st.set_uv(Vector2(1, 0)); st.add_vertex(b)
	st.set_uv(Vector2(1, 1)); st.add_vertex(c)
	st.set_uv(Vector2(0, 0)); st.add_vertex(a)
	st.set_uv(Vector2(1, 1)); st.add_vertex(c)
	st.set_uv(Vector2(0, 1)); st.add_vertex(e)
	st.generate_normals()
	table_mesh.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = sub_viewport.get_texture()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	table_mesh.material_override = mat

func _process(delta: float) -> void:
	var factor = 1.0 - exp(-SMOOTHING * delta)
	camera_theta = lerp(camera_theta, target_theta, factor)
	camera_phi = lerp(camera_phi, target_phi, factor)
	camera_distance = lerp(camera_distance, target_distance, factor)
	_update_camera()

func _on_turn_changed(new_turn: int) -> void:
	var base = PI if new_turn == SIDE_BLACK else 0.0
	target_theta = _nearest_equivalent_theta(base)

## Picks the equivalent of `base` (mod 2*PI) closest to the current theta, so
## the camera takes the shortest path even after the player has spun it
## around manually.
func _nearest_equivalent_theta(base: float) -> float:
	var k = round((camera_theta - base) / TAU)
	return base + k * TAU

func _update_camera() -> void:
	var x = sin(camera_theta) * cos(camera_phi) * camera_distance
	var y = sin(camera_phi) * camera_distance
	var z = cos(camera_theta) * cos(camera_phi) * camera_distance
	camera.position = Vector3(x, y, z)
	camera.look_at(Vector3.ZERO, Vector3.UP)

func _reset_view() -> void:
	target_phi = START_PHI
	target_distance = DEFAULT_DISTANCE
	var base = PI if board_view.turn == SIDE_BLACK else 0.0
	target_theta = _nearest_equivalent_theta(base)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
		target_distance = clamp(target_distance - ZOOM_STEP, MIN_DISTANCE, MAX_DISTANCE)
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		target_distance = clamp(target_distance + ZOOM_STEP, MIN_DISTANCE, MAX_DISTANCE)
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_MIDDLE:
		_reset_view()
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			press_pos = event.position
			last_mouse_pos = event.position
			drag_started = false
			dragging = true
		else:
			if dragging and not drag_started:
				_handle_click(event.position)
			dragging = false
			drag_started = false
	elif event is InputEventMouseMotion and dragging:
		var delta = event.position - last_mouse_pos
		if not drag_started and event.position.distance_to(press_pos) > DRAG_THRESHOLD:
			drag_started = true
		if drag_started:
			target_theta -= delta.x * ROTATE_SENSITIVITY
			target_phi = clamp(target_phi + delta.y * TILT_SENSITIVITY, MIN_PHI, MAX_PHI)
			camera_theta = target_theta # drag tracks the mouse directly; smoothing is for the "let go" moves
			camera_phi = target_phi
		last_mouse_pos = event.position

func _handle_click(mouse_pos: Vector2) -> void:
	var from = camera.project_ray_origin(mouse_pos)
	var dir = camera.project_ray_normal(mouse_pos)
	if absf(dir.y) < 0.0001:
		return
	var t = -from.y / dir.y
	if t < 0:
		return
	var hit = from + dir * t
	var w = TABLE_SIZE.x / 2.0
	var d = TABLE_SIZE.y / 2.0
	if hit.x < -w or hit.x > w or hit.z < -d or hit.z > d:
		return
	var u = (hit.x + w) / TABLE_SIZE.x
	var v = (hit.z + d) / TABLE_SIZE.y
	var viewport_size = Vector2(sub_viewport.size)
	board_view.handle_click_at(Vector2(u * viewport_size.x, v * viewport_size.y))
