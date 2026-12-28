class_name Rewind
extends RefCounted

var _begun: Array = []
var _acted := false
var _used := false

func turn_begins(s: GameState, history: Array, moves: int) -> void:
	_begun = (_begun + [{"state": s.clone(), "history": history, "moves": moves}]).slice(-2)
	_acted = false

func note(a: Dictionary) -> void:
	_acted = true
	if a.t != "end":
		_used = false

func is_open() -> bool:
	return not _used and _begun.size() > (0 if _acted else 1)

func back() -> Dictionary:
	var to: Dictionary = _begun[-1 if _acted else 0]
	_begun = [to]
	_acted = false
	_used = true
	var s: GameState = to.state.clone()
	s.recording = true
	return {"state": s, "history": to.history, "moves": to.moves}

func text(over: bool) -> String:
	if _used:
		return "Make a move first."
	if not is_open():
		return "Nothing to undo yet."
	return "Back to the start of %s turn." % ("this" if _acted and not over else "your last")
