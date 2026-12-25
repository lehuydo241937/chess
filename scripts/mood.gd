## How hot the fight is. Listens to what happens in a match, for the music.
class_name Mood
extends RefCounted

const BLOW := 0.4
const COOLS := 0.7  ## what is left of it after a turn
const LOSS := 0.03  ## stays for the rest of the match

var _heat := 0.0
var _losses := 0

func hear(e: Dictionary) -> void:
	match e.e:
		"damage", "death":
			_heat = minf(_heat + BLOW, 1.0)
			if e.e == "death":
				_losses += 1
		"turn":
			_heat *= COOLS

## 0 is a quiet board, 1 is war.
func battle() -> float:
	return minf(_heat + minf(_losses * LOSS, 0.4), 1.0) if _heat > 0.01 or _losses > 0 else 0.0
