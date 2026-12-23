#class_name Square
#extends Node3D
#
#signal movable_selected(square_node: Node)
#
#@export_group("Square Config")
#@export var x_position: int = 0
#@export var y_position: int = 0
#
#@export_enum("Original", "Sovereignty", "Eldritch", "Dragon", "Aether") var board_type: String = "Original":
	#set(value):
		#board_type = value
		#if is_inside_tree():
			#_update_visuals()
#
#@export_enum("Idle", "Movable") var square_stage: String = "Idle":
	#set(value):
		#square_stage = value
		#if is_inside_tree():
			#_update_visuals()
#
#@onready var cube_mesh: MeshInstance3D = $Cube
#@onready var text_label = $Label3D
#@onready var detection_area: Area3D = $Area3D 
#
#var is_hovered = false
#
#
#const MAT_BLACK = preload("res://scr/material/black.tres")
#const MAT_WHITE = preload("res://scr/material/white.tres") 
#
#func _ready() -> void:
	#_update_visuals()
	#_setup_mouse_signals()
#
## Kết nối các tín hiệu chuột từ Area3D vào script
#func _setup_mouse_signals() -> void:
	#if detection_area:
		#detection_area.input_ray_pickable = true
		#
		## Kết nối sự kiện di chuột vào / ra
		#detection_area.mouse_entered.connect(_on_mouse_entered)
		#detection_area.mouse_exited.connect(_on_mouse_exited)
		## Kết nối sự kiện click chuột
		#detection_area.input_event.connect(_on_area_3d_input_event)
#
#func _update_visuals() -> void:
	#if not cube_mesh: return
#
	#match board_type:
		#"Original":
			#if (x_position + y_position) % 2 == 0:
				#cube_mesh.set_surface_override_material(0, MAT_BLACK)
			#else:
				#cube_mesh.set_surface_override_material(0, MAT_WHITE)
		#"Eldritch":
			#pass
		#"Sovereignty":
			#pass
			#
	## Cập nhật hiển thị dựa theo stage của ô cờ
	#match square_stage:
		#"Idle":
			#text_label.text = 'A'
		#"Movable":
			#text_label.text = 'MOVABLE'
		#
#func get_location():
	#return Vector3(self.global_position.x, 2, self.global_position.z)
#
#func set_board_position(x, y):
	#x_position = x
	#y_position = y
	#_update_visuals()
#
## --- CÁC HÀM XỬ LÝ SỰ KIỆN CHUỘT ---
#func _on_mouse_entered() -> void:
	#if square_stage == 'Movable':
		#print('Ô cờ thấy chuột')
	#is_hovered = true
#
#func _on_mouse_exited() -> void:
	#if square_stage == 'Movable':
		#print('Ô cờ thấy chuột rời')
	#is_hovered = false
#
#
## 3. Khi có tương tác click chuột trong vùng Area3D của ô cờ
#func _on_area_3d_input_event(camera: Node, event: InputEvent, event_position: Vector3, normal: Vector3, shape_idx: int) -> void:
	#if event.is_pressed():
		#if event.button_index == 1:
			#print("Click chuột phải vào ô cờ: (", x_position, ", ", y_position, ")")
			#movable_selected.emit(self)
			#get_viewport().set_input_as_handled()












class_name Square
extends Node3D

signal movable_selected(square_node: Node)

@export_group("Square Config")
@export var x_position: int = 0
@export var y_position: int = 0

@export_enum("Original", "Sovereignty", "Eldritch", "Dragon", "Aether") var board_type: String = "Original":
	set(value):
		board_type = value
		if is_inside_tree():
			_update_visuals()

var is_movable: bool = false:
	set(v): is_movable = v; _update_stage_text()
var is_attackable: bool = false:
	set(v): is_attackable = v; _update_stage_text()
var is_skillable: bool = false:
	set(v): is_skillable = v; _update_stage_text()
var is_hovered: bool = false:
	set(v): is_hovered = v; _update_stage_text()

@onready var cube_mesh: MeshInstance3D = $Cube
@onready var text_label = $Label3D
@onready var detection_area: Area3D = $Area3D 

const MAT_BLACK = preload("res://scr/material/black.tres")
const MAT_WHITE = preload("res://scr/material/white.tres") 

func _ready() -> void:
	_update_visuals()
	_setup_mouse_signals()

# Kết nối các tín hiệu chuột từ Area3D vào script 
func _setup_mouse_signals() -> void:
	if detection_area:
		detection_area.input_ray_pickable = true
		
		# Kết nối sự kiện di chuột vào / ra 
		detection_area.mouse_entered.connect(_on_mouse_entered)
		detection_area.mouse_exited.connect(_on_mouse_exited)
		# Kết nối sự kiện click chuột 
		detection_area.input_event.connect(_on_area_3d_input_event)

func _update_visuals() -> void:
	if not cube_mesh: return # Đã sửa lỗi xuống dòng lỗi cú pháp của file gốc 

	match board_type:
		"Original":
			if (x_position + y_position) % 2 == 0:
				cube_mesh.set_surface_override_material(0, MAT_BLACK)
			else:
				cube_mesh.set_surface_override_material(0, MAT_WHITE)
		"Eldritch":
			pass
		"Sovereignty":
			pass
			
	# Kích hoạt cập nhật text label đi kèm
	_update_stage_text()

# Hàm kiểm tra xem ô cờ này hiện tại có bất kỳ tương tác nào không (Không phải Idle)
func is_active_action_square() -> bool:
	return is_movable or is_attackable or is_skillable

# Hàm tiện ích giúp MatchMonitor reset nhanh trạng thái ô cờ về ban đầu
func reset_to_idle() -> void:
	is_movable = false
	is_attackable = false
	is_skillable = false

# --- HÀM MỚI: Xử lý hiển thị kết hợp chữ cho đa trạng thái ---
func _update_stage_text() -> void:
	if not is_instance_valid(text_label): return
	
	if is_hovered:
		text_label.text = "HOVERED"
		return
		
	var stages: Array[String] = []
	if is_movable: stages.append("Movable")
	if is_attackable: stages.append("Attackable")
	if is_skillable: stages.append("Skillable")
	
	if stages.is_empty():
		text_label.text = 'A' # Trạng thái Idle mặc định của bạn 
	else:
		# Kết hợp mảng bằng dấu " & ", ví dụ: "Movable & Skillable"
		text_label.text = " & ".join(stages)

func get_location():
	return Vector3(self.global_position.x, 2, self.global_position.z)

func set_board_position(x, y):
	x_position = x
	y_position = y
	_update_visuals()

# --- CÁC HÀM XỬ LÝ SỰ KIỆN CHUỘT ---
func _on_mouse_entered() -> void:
	if is_active_action_square() or 1==1:
		print('Ô cờ thấy chuột tại vị trí: (', x_position, ', ', y_position, ')')
	is_hovered = true

func _on_mouse_exited() -> void:
	if is_active_action_square() or 1==1:
		print('Ô cờ thấy chuột rời tại vị trí: (', x_position, ', ', y_position, ')')
	is_hovered = false

# Khi có tương tác click chuột trong vùng Area3D của ô cờ 
func _on_area_3d_input_event(camera: Node, event: InputEvent, event_position: Vector3, normal: Vector3, shape_idx: int) -> void:
	if event is InputEventMouseButton and event.pressed:
		# Sửa bug index: MOUSE_BUTTON_RIGHT là chuột phải (index = 2) 
		if event.button_index == MOUSE_BUTTON_LEFT:
			# Chỉ phát tín hiệu nếu ô cờ này đang có hành động hợp lệ (Không phải Idle)
			if is_active_action_square() or 1==1:
				print("Click chuột phải vào ô cờ hoạt động: (", x_position, ", ", y_position, ")") 
				movable_selected.emit(self)
				get_viewport().set_input_as_handled()
