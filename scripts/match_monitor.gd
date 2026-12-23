extends Node3D

var squares = {} 
var is_white_turn = true
const PLACEHOLDER_PIECE_SCENE = preload("res://scenes/piece.tscn")
const PLACEHOLDER_SQUARE_SCENE = preload("res://scenes/white_square.tscn")

@onready var P1Board: Node3D = $Board/P1Board
@onready var P2Board: Node3D = $Board/P2Board
@onready var P1Char: Node3D = $Pieces/P1Char
@onready var P2Char: Node3D = $Pieces/P2Char
@onready var UI: Node2D = $Node2D


var selected_piece: ChessPiece

func end_turn():
	is_white_turn = not is_white_turn

func spawn_hero(x: int, y: int, piece_scene: PackedScene, piece_name: String, faction: String, base_piece: String, role: String, is_white = is_white_turn):
	var target_square = null
	
	# 1. TÌM Ô CỜ ĐÍCH: Duyệt tìm ô cờ tương ứng từ P1 hoặc P2 Board
	for s in P1Board.get_children():
		if s.x_position == x and s.y_position == y:
			target_square = s
			break
			
	if not target_square: # Nếu P1 không có thì tìm bên P2
		for s in P2Board.get_children():
			if s.x_position == x and s.y_position == y:
				target_square = s
				break

	if target_square:
		var piece_instance = piece_scene.instantiate()
		var current_spawn_pos = Vector2i(x, y)
		var occupied_areas = piece_instance.get_occupied_area(current_spawn_pos) # Mảng các Vector2i
		var affected_pieces = []

		# Quét xem các ô sắp chiếm đóng hiện tại đang có ai đứng không
		for area_pos in occupied_areas:
			if squares.has(area_pos) and squares[area_pos] != {}:
				affected_pieces.append(squares[area_pos])
		
		# Lọc trùng các quân cờ bị ảnh hưởng (Bằng cách dùng Dictionary Keys)
		var unique_affected = {}
		for p_name in affected_pieces:
			unique_affected[p_name] = true
		affected_pieces = unique_affected.keys()
		
		# Xóa dữ liệu cũ của các quân cờ bị đè lên trong ma trận squares
		for key_pos in squares.keys():
			if squares[key_pos] in affected_pieces:
				squares[key_pos] = {
									'piece_name': null,
									}
				
		# Ra lệnh giải phóng (Xóa khỏi game) các quân cờ bị đè một cách an toàn
		# Tìm các node quân cờ cũ đang nằm trong P1Char hoặc P2Char để gọi hàm die()
		for old_piece in affected_pieces:
			if old_piece['piece_name'] != null:
				var old_node = P1Char.get_node_or_null(old_piece['piece_name'])
				if not old_node:
					old_node = P2Char.get_node_or_null(old_piece['piece_name'])
				if old_node and old_node.has_method("die"):
					old_node.die()

		# 3. TIẾN HÀNH SPAWN QUÂN CỜ MỚI VÀO CÂY NODE
		if is_white:
			P1Char.add_child(piece_instance)
		else:
			P2Char.add_child(piece_instance)
		piece_instance.piece_name = piece_name
		piece_instance.is_white_side = is_white
		piece_instance.set_board_position(target_square)
		piece_instance.faction = faction
		piece_instance.base_piece = base_piece
		piece_instance.role = role

		for area_pos in occupied_areas:
			squares[area_pos]['piece_name'] = piece_name

		print("Spawn thành công quân cờ: ", piece_name, " tại tọa độ (", x, ",", y, ")")
	else:
		print("Lỗi hệ thống: Không tìm thấy ô cờ tại tọa độ: ", x, ",", y)

func spawn_square(x_position, y_position, side, board_type):
	var spawn_position = Vector3(1+2*x_position,0,1+2*y_position)
	var square_instance = PLACEHOLDER_SQUARE_SCENE.instantiate()
	if side == 1:
		P1Board.add_child(square_instance)
	else:
		P2Board.add_child(square_instance)
	#set variable
	square_instance.global_position = spawn_position
	square_instance.board_type = board_type
	square_instance.set_board_position(x_position, y_position)
	#update square monitor
	var key_pos = Vector2(x_position, y_position)
	squares[key_pos] = {
		'piece_name': null
	}


func _ready():
	for x in range(8):
		for y in range(8):
			spawn_square(x, y, 1 if y <=4 else 0, "Original")
		#for y in [0,1,6,7]:
			#spawn_hero(x, y, PLACEHOLDER_PIECE_SCENE, "placeholder_"+str(x)+"_"+str(y), "Placeholder_faction", "Placeholder_base", "Placeholder_role", y < 4)
	spawn_hero(0, 0, PLACEHOLDER_PIECE_SCENE, "placeholder_"+str(0)+"_"+str(0), "Placeholder_faction", "Placeholder_base", "Placeholder_role", 0 < 4)
	print(squares)


func _on_node_2d_test_button_press() -> void:
	end_turn()
	pass # Replace with function body.
