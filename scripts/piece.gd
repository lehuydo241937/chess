class_name ChessPiece
extends Node3D

@export_group("Base Info")
@export var piece_name: String
@export_enum("Placeholder_faction", "Iron Sovereignty", "Eldritch Pact", "Dragon Soul", "Aether-Mech") var faction: String = "Placeholder_faction"
@export_enum("Placeholder_base", "Pawn", "Rook", "Knight", "Bishop", "Queen", "King") var base_piece: String = "Placeholder_base"
@export_enum("Placeholder_role", "Supporter", "Archer", "Fighter", "Tanker") var role: String = "Placeholder_role"

@export_group("Stats")
# Định nghĩa Setter cho stage: Mỗi khi gán piece.stage = "Selected", hàm này sẽ tự động chạy
@export_enum("Idle", "Attack", "Activate Skill", "Activate Item", "Negatively Affected", "Positively Affected") var stage: String = "Idle":
	set(value):
		var old_stage = stage
		stage = value
		_on_stage_changed(old_stage, value)

@export var max_hp: int = 10
@export var is_white_side: bool = true
@export var is_hovered: bool = false
@export var is_selected: bool = false

@onready var name_label: Label3D = $Label3D
@onready var placeholder_selected_effect = $Sprite3D
var current_hp: int
var board_position: Vector2i
var status: Dictionary = {} 
var config: Dictionary = {}

signal selected(piece: ChessPiece)
signal unselected(piece: ChessPiece)

func _ready() -> void:
	current_hp = max_hp
	_update_config()
	_setup_visuals()

func _setup_visuals() -> void:
	placeholder_selected_effect.visible = is_selected
	pass

func _update_label() -> void:
	if is_instance_valid(name_label):
		var piece_label = piece_name + "\nHp: " + str(current_hp) + "\nHovered: " + str(is_hovered) + "\nSelected: " + str(is_selected)
		for key in status:
			piece_label += "\n" + key + ": " + str(status[key])
		name_label.text = piece_label

func _update_config() -> void:
	var file = FileAccess.open('res://scripts/piece_config.json', FileAccess.READ)
	var json_string = file.get_as_text()
	file.close() # Đóng file ngay sau khi đọc xong để giải phóng bộ nhớ
	var json = JSON.new()
	var error = json.parse(json_string)
	var piece_config = json.data
	config = piece_config[faction][base_piece][role]

#return config
func get_config() -> Dictionary:
	return config

#return piece's position on the board
func get_board_position() -> Vector2i:
	return board_position 

#return list of position on the board that is occupied by piece
func get_occupied_area(stand_point: Vector2i=self.get_board_position()) ->  Array:
	var occupied_area = []
	if config.size()==0:
		_update_config()
	for move_lst in config['occupy']:
		occupied_area.append(Vector2(stand_point.x + move_lst[0] , stand_point.y + move_lst[1]))
	return occupied_area

# Hàm được gọi khi thay đổi stage của quân cờ
func _on_stage_changed(old_stage: String, new_stage: String) -> void:
	# Tránh xử lý thừa nếu gán trùng trạng thái cũ
	if old_stage == new_stage: 
		return
		
	match new_stage:
		"Idle":
			# Reset quân cờ về trạng thái bình thường
			# Ví dụ: Giảm độ sáng material, tắt hiệu ứng viền hào quang (glow)
			print(piece_name, " trở lại Idle.")
			pass
		"Attack":
			# Kích hoạt animation tấn công của Sprite 2.5D
			# Sau khi kết thúc animation, thường ta sẽ tự động đưa stage về lại "Idle"
			print(piece_name, " tấn công")
			
		"Activate Skill":
			# Bật các hiệu ứng hạt (Particles) đặc trưng của Tộc (ví dụ: nổ nấm độc Eldritch, Mech xả khói)
			print(piece_name, " sử dụng kỹ năng")
			pass
			
		"Activate Item":
			print(piece_name, " sử dụng vật phẩm")
			pass

		"Negatively Affected":
			# Khi dính debuff (Độc, giảm giáp) -> Có thể đổi shader sang màu tím độc hoặc đỏ rực
			print(piece_name, " dính debuff")
			pass
			
		"Positively Affected":
			# Khi được buff (Stim Mania, Giáp Mech) -> Hiển thị hiệu ứng ánh sáng xanh lá/vàng
			print(piece_name, " được buff")
			pass

# Hàm được gọi để thay đổi stage của quân cờ
func change_stage(new_stage: String) -> void:
	stage = new_stage

# Thay đổi giá trị HP của quân cờ 
# chế độ is_change = false là thay bằng amount
#        is_change = true là cộng thêm amount
func set_hp(amount: int, is_change: bool = false) -> void:
	var modifier = 1 if is_change else 0
	current_hp = (current_hp * modifier) + amount
	current_hp = clampi(current_hp, 0, max_hp)
	if current_hp <= 0:
		die()

func set_max_hp(amount: int, is_change: bool = false) -> void:
	if is_change:
		max_hp += amount
		set_hp(amount, true) 
	else:
		if amount > 0:
			max_hp = amount
			var new_current_hp = mini(current_hp, max_hp)
			set_hp(new_current_hp, false)
		elif amount == 0:
			max_hp = 0
			set_hp(0, false)

func set_board_position(square: Square) -> void:
	board_position = Vector2i(square.x_position, square.y_position)
	self.global_position = square.get_location()

func set_selected(input):
	is_selected = input

func set_status(status_name: String, amount: int, is_change: bool = false) -> void:
	if not status.has(status_name):
		status[status_name] = 0
		
	var modifier = 1 if is_change else 0
	status[status_name] = (status[status_name] * modifier) + amount
	
	if status[status_name] <= 0:
		status.erase(status_name)

func die() -> void:
	queue_free()

func _process(_delta):
	_update_label()


func _on_area_3d_mouse_entered() -> void:
	is_hovered = true

func _on_area_3d_mouse_exited() -> void:
	is_hovered = false

func _on_area_3d_input_event(camera: Node, event: InputEvent, event_position: Vector3, normal: Vector3, shape_idx: int) -> void:
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			print(piece_name, " đang được chọn.")
			emit_signal("selected", self)
			is_selected = true
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			print(piece_name, " được bỏ chọn.")
			emit_signal("unselected", self)
			is_selected = false

			#
#func _unhandled_input(event: InputEvent) -> void:
	#if is_selected:
		#if event is InputEventMouseButton and event.pressed:
			#if event.button_index == MOUSE_BUTTON_LEFT:
				#is_selected = false
				#print(piece_name, " đã bị bỏ chọn vì click ra ngoài.")
				#emit_signal("unselected", self)
# nên xử lý cái này ở world
