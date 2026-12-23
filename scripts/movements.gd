class_name MoveFunctions
extends RefCounted

static func step_forward_1(current_pos: Vector2i, x_des:int, y_des:int, is_white: int) -> bool:
	return (current_pos.x == x_des) and (current_pos.y == y_des - is_white * 1)
	
static func step_leap_1(current_pos: Vector2i, x_des:int, y_des:int, is_white: int) -> bool:
	return (current_pos.x == x_des) and (current_pos.y == y_des - is_white * 2)
