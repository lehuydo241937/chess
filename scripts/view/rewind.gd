## Where Undo leads in a match against the computer: to the beginning of the turn that is being
## played, or, as long as nothing has been done in it, to that of the turn before. Never further
## back than that, and not a second time before the player has made a move.
class_name Rewind
extends RefCounted

var _begun: Array = []  ## the last two turns of the player as they began: {state, history}
var _acted := false     ## something has been done since the last of them began
var _used := false      ## undone, and no move made since

func turn_begins(s: GameState, history: Array) -> void:
	_begun = (_begun + [{"state": s.clone(), "history": history}]).slice(-2)
	_acted = false

## The player has done something. Only to end the turn is no move.
func note(a: Dictionary) -> void:
	_acted = true
	if a.t != "end":
		_used = false

func is_open() -> bool:
	return not _used and _begun.size() > (0 if _acted else 1)

## The match as it was then. From here it does not go further back.
func back() -> Dictionary:
	var to: Dictionary = _begun[-1 if _acted else 0]
	_begun = [to]
	_acted = false
	_used = true
	var s: GameState = to.state.clone()
	s.recording = true
	return {"state": s, "history": to.history}

## What it would do, or why it does nothing. `over`: this turn has come to its end.
func text(over: bool) -> String:
	if _used:
		return "Make a move first."
	if not is_open():
		return "Nothing to undo yet."
	return "Back to the start of %s turn." % ("this" if _acted and not over else "your last")
