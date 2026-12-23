## Computer vs computer, for balance checks.
## godot --headless --path . -s tools/sim/match.gd -- <factionA> <styleA> <factionB> <styleB> <level> <games> <seed> [max_seconds]
extends SceneTree
func _initialize() -> void:
	ComputerPlayer.parallel = false
	ComputerPlayer.width = [1, 1, 1]
	var a := OS.get_cmdline_user_args()
	var fa: String = GameData.FACTIONS[int(a[0])]
	var fb: String = GameData.FACTIONS[int(a[2])]
	var styles := [GameData.styles(fa)[int(a[1])], GameData.styles(fb)[int(a[3])]]
	var limit := (int(a[7]) if a.size() > 7 else 50) * 1000
	var t0 := Time.get_ticks_msec()
	for g in int(a[5]):
		var s := GameState.new_match([fa, fb], styles, int(a[6]) + g * 101)
		var used := {}
		var slowest := 0
		while s.winner == -1 and not s.is_draw and Time.get_ticks_msec() - t0 < limit:
			var t := Time.get_ticks_msec()
			var act := ComputerPlayer.choose(s, int(a[4]), g + 1)
			slowest = maxi(slowest, Time.get_ticks_msec() - t)
			if not s.apply(act):
				print("ILLEGAL ", act)
				break
			var key: String = act.get("skill", act.get("card", act.t))
			used[key] = used.get(key, 0) + 1
			for e in s.events:
				if e.e in ["convert", "hatch", "join", "evolve", "tier", "part_lost", "disassemble", "trap", "guard"]:
					used["*" + e.e] = used.get("*" + e.e, 0) + 1
			s.events.clear()
		print("GAME %s;%s;%s;%s;%d;%d;%d;%s" % [a[0], a[1], a[2], a[3], s.winner, s.turn_number, slowest, JSON.stringify(used)])
	quit()
