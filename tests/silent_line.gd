## A line to a server that never answers.
extends RefCounted
func is_open() -> bool: return false
func is_dead() -> bool: return false
func poll() -> Array: return []
func send(_m: Dictionary) -> void: pass
func close() -> void: pass
