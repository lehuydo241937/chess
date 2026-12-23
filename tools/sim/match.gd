## Computer vs computer, for balance checks. Plays every deck against every other deck
## from both sides. Matches longer than <last turn> (40) go to whoever is ahead on points,
## which favours decks that hold on to pieces: use a late last turn to see who takes the King.
## With <games> above 0 a worker plays that many matches instead of watching the clock, so
## long matches are not cut off. <deck> (0-7) keeps only the pairings with that deck.
## godot --headless --path . -s tools/sim/match.gd -- <worker> <workers> <seconds> <seed> [last turn] [games] [deck]
extends SceneTree
func _initialize() -> void:
	ComputerPlayer.parallel = false
	ComputerPlayer.width = [1, 1, 1]
	var a := OS.get_cmdline_user_args()
	var decks: Array = []
	for f in GameData.FACTIONS:
		for st in GameData.styles(f):
			decks.append([f, st])
	var pairs: Array = []
	for i in 8:
		for j in 8:
			if decks[i][0] != decks[j][0] and (a.size() < 7 or int(a[6]) in [i, j]):
				pairs.append([i, j])
	var t0 := Time.get_ticks_msec()
	var limit := int(a[2]) * 1000
	var g := int(a[0])
	var last := int(a[4]) if a.size() > 4 else 40
	var games := int(a[5]) if a.size() > 5 else 0
	var played := 0
	while played < games if games > 0 else Time.get_ticks_msec() - t0 < limit:
		played += 1
		# 7 shares no factor with the 48 pairings, so workers spread evenly over them.
		var pair: Array = pairs[(g * 7) % pairs.size()]
		var x: Array = decks[pair[0]]
		var y: Array = decks[pair[1]]
		var s := GameState.new_match([x[0], y[0]], [x[1], y[1]], int(a[3]) + g * 101)
		var used := {}
		while s.winner == -1 and s.turn_number <= last:
			var act := ComputerPlayer.choose(s, 1, g + 1)
			if not s.apply(act):
				print("ILLEGAL ", act)
				break
			var key: String = act.get("skill", act.get("card", act.t))
			used[key] = used.get(key, 0) + 1
			for e in s.events:
				if e.e in ["convert", "hatch", "join", "evolve", "tier", "part_lost", "disassemble", "trap", "guard"]:
					used["*" + e.e] = used.get("*" + e.e, 0) + 1
			s.events.clear()
		var points := s.winner == -1
		var w := s.winner if not points else (0 if ComputerPlayer.score(s, 0) + ComputerPlayer._danger(s, 0) > 0 else 1)
		print("GAME %d;%d;%d;%d;%d;%s" % [pair[0], pair[1], w, s.turn_number, int(points), JSON.stringify(used)])
		g += int(a[1])
	quit()
