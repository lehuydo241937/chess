extends Node2D

## v1 slice: standard 8x8 chess, no cards/evolution/terrain yet.
## shortcut: no castling/en passant/promotion/check-restriction, add if the
## design calls for them when the card layer lands.
## This view always draws the fixed white-at-bottom orientation; POV comes
## from the 3D camera orbiting around the table (see scripts/main.gd), not
## from flipping this drawing.

signal turn_changed(new_turn: int)

const SQUARE_SIZE := 64
const BOARD_ORIGIN := Vector2(40, 40)

enum PieceType { PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING }
enum Side { WHITE, BLACK }

class PieceState:
	var type: int
	var side: int
	var hp: int = 1
	var has_moved: bool = false
	func _init(t: int, s: int) -> void:
		type = t
		side = s

var board: Dictionary = {} # Vector2i -> PieceState
var board_shape: Array = [] # Array[Vector2i], valid squares
var turn: int = Side.WHITE
var selected: Vector2i = Vector2i(-1, -1)
var legal_moves: Array = []
var game_over: bool = false
var winner_text: String = ""

func _ready() -> void:
	_init_board_shape()
	_init_starting_position()
	queue_redraw()

func _init_board_shape() -> void:
	board_shape.clear()
	for x in range(8):
		for y in range(8):
			board_shape.append(Vector2i(x, y))

func _init_starting_position() -> void:
	board.clear()
	var back_rank = [PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP, PieceType.QUEEN, PieceType.KING, PieceType.BISHOP, PieceType.KNIGHT, PieceType.ROOK]
	for x in range(8):
		board[Vector2i(x, 0)] = PieceState.new(back_rank[x], Side.BLACK)
		board[Vector2i(x, 1)] = PieceState.new(PieceType.PAWN, Side.BLACK)
		board[Vector2i(x, 6)] = PieceState.new(PieceType.PAWN, Side.WHITE)
		board[Vector2i(x, 7)] = PieceState.new(back_rank[x], Side.WHITE)

func _is_on_board(pos: Vector2i) -> bool:
	return board_shape.has(pos)

## Called by the 3D root (scripts/main.gd) with a click position already
## converted into this view's own pixel space.
func handle_click_at(screen_pos: Vector2) -> void:
	if game_over:
		return
	var pos = _screen_to_board(screen_pos)
	if pos != null:
		_handle_click(pos)

func _screen_to_board(screen_pos: Vector2):
	var local = screen_pos - BOARD_ORIGIN
	if local.x < 0 or local.y < 0:
		return null
	var pos = Vector2i(int(local.x / SQUARE_SIZE), int(local.y / SQUARE_SIZE))
	if not _is_on_board(pos):
		return null
	return pos

func _handle_click(pos: Vector2i) -> void:
	if selected == Vector2i(-1, -1):
		var piece = board.get(pos)
		if piece != null and piece.side == turn:
			selected = pos
			legal_moves = _compute_legal_moves(pos)
		queue_redraw()
		return
	if pos == selected:
		selected = Vector2i(-1, -1)
		legal_moves = []
		queue_redraw()
		return
	if legal_moves.has(pos):
		_execute_move(selected, pos)
	else:
		var piece = board.get(pos)
		if piece != null and piece.side == turn:
			selected = pos
			legal_moves = _compute_legal_moves(pos)
		else:
			selected = Vector2i(-1, -1)
			legal_moves = []
	queue_redraw()

func _execute_move(from: Vector2i, to: Vector2i) -> void:
	var piece = board[from]
	var target = board.get(to)
	if target != null:
		if target.type == PieceType.KING:
			game_over = true
			winner_text = ("White" if turn == Side.WHITE else "Black") + " wins!"
		board.erase(to)
	board.erase(from)
	board[to] = piece
	if piece.type == PieceType.PAWN:
		piece.has_moved = true
	selected = Vector2i(-1, -1)
	legal_moves = []
	if not game_over:
		turn = Side.BLACK if turn == Side.WHITE else Side.WHITE
		turn_changed.emit(turn)
	queue_redraw()

func _compute_legal_moves(pos: Vector2i) -> Array:
	var piece = board[pos]
	match piece.type:
		PieceType.PAWN:
			return _pawn_moves(pos, piece)
		PieceType.KNIGHT:
			return _knight_moves(pos, piece)
		PieceType.BISHOP:
			return _sliding_moves(pos, piece, [Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)])
		PieceType.ROOK:
			return _sliding_moves(pos, piece, [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)])
		PieceType.QUEEN:
			return _sliding_moves(pos, piece, [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)])
		PieceType.KING:
			return _king_moves(pos, piece)
	return []

func _pawn_moves(pos: Vector2i, piece: PieceState) -> Array:
	var moves = []
	var dir = -1 if piece.side == Side.WHITE else 1
	var one = pos + Vector2i(0, dir)
	if _is_on_board(one) and not board.has(one):
		moves.append(one)
		var two = pos + Vector2i(0, dir * 2)
		if not piece.has_moved and _is_on_board(two) and not board.has(two):
			moves.append(two)
	for dx in [-1, 1]:
		var diag = pos + Vector2i(dx, dir)
		if _is_on_board(diag) and board.has(diag) and board[diag].side != piece.side:
			moves.append(diag)
	return moves

func _knight_moves(pos: Vector2i, piece: PieceState) -> Array:
	var offsets = [Vector2i(1, 2), Vector2i(2, 1), Vector2i(-1, 2), Vector2i(-2, 1), Vector2i(1, -2), Vector2i(2, -1), Vector2i(-1, -2), Vector2i(-2, -1)]
	var moves = []
	for off in offsets:
		var p = pos + off
		if _is_on_board(p) and (not board.has(p) or board[p].side != piece.side):
			moves.append(p)
	return moves

func _king_moves(pos: Vector2i, piece: PieceState) -> Array:
	var moves = []
	for dx in [-1, 0, 1]:
		for dy in [-1, 0, 1]:
			if dx == 0 and dy == 0:
				continue
			var p = pos + Vector2i(dx, dy)
			if _is_on_board(p) and (not board.has(p) or board[p].side != piece.side):
				moves.append(p)
	return moves

func _sliding_moves(pos: Vector2i, piece: PieceState, directions: Array) -> Array:
	var moves = []
	for dir in directions:
		var p = pos + dir
		while _is_on_board(p):
			if board.has(p):
				if board[p].side != piece.side:
					moves.append(p)
				break
			moves.append(p)
			p += dir
	return moves

func _draw() -> void:
	for sq in board_shape:
		var screen = BOARD_ORIGIN + Vector2(sq.x, sq.y) * SQUARE_SIZE
		var is_light = (sq.x + sq.y) % 2 == 0
		var col = Color(0.9, 0.9, 0.8) if is_light else Color(0.4, 0.3, 0.2)
		draw_rect(Rect2(screen, Vector2(SQUARE_SIZE, SQUARE_SIZE)), col)
	if selected != Vector2i(-1, -1):
		var screen = BOARD_ORIGIN + Vector2(selected.x, selected.y) * SQUARE_SIZE
		draw_rect(Rect2(screen, Vector2(SQUARE_SIZE, SQUARE_SIZE)), Color(1, 1, 0, 0.5))
	for mv in legal_moves:
		var screen = BOARD_ORIGIN + Vector2(mv.x, mv.y) * SQUARE_SIZE + Vector2(SQUARE_SIZE, SQUARE_SIZE) / 2.0
		draw_circle(screen, 8, Color(0, 1, 0, 0.7))
	var font = ThemeDB.fallback_font
	for sq in board.keys():
		var piece = board[sq]
		var screen = BOARD_ORIGIN + Vector2(sq.x, sq.y) * SQUARE_SIZE + Vector2(SQUARE_SIZE, SQUARE_SIZE) / 2.0
		var label = _piece_label(piece.type)
		var col = Color.WHITE if piece.side == Side.WHITE else Color.BLACK
		var text_size = font.get_string_size(label, HORIZONTAL_ALIGNMENT_CENTER, -1, 28)
		draw_string(font, screen - text_size / 2, label, HORIZONTAL_ALIGNMENT_CENTER, -1, 28, col)
	if game_over:
		draw_string(font, Vector2(40, 20), winner_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color.RED)

func _piece_label(type: int) -> String:
	match type:
		PieceType.PAWN: return "P"
		PieceType.KNIGHT: return "N"
		PieceType.BISHOP: return "B"
		PieceType.ROOK: return "R"
		PieceType.QUEEN: return "Q"
		PieceType.KING: return "K"
	return "?"
