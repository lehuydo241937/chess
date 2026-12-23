extends TestCase
## Plays random legal actions through whole matches and checks that the rules hold.

func problem(s: GameState) -> String:
	var cells := {}
	for u in s.units.values():
		for c in s.cells_of(u):
			if cells.has(c):
				return "two pieces on %s" % c
			cells[c] = u.id
			if not s.tiles.has(c):
				return "%s is off the board" % u.title()
			if s.grid.get(c, 0) != u.id:
				return "grid is wrong at %s for %s" % [c, u.title()]
		if u.hp < 1 or u.hp > u.max_hp:
			return "%s has %d/%d hp" % [u.title(), u.hp, u.max_hp]
		if u.base == "King" and u.max_hp != 1:
			return "king with more than 1 hp"
		if u.form == "megamech" and u.parts.is_empty():
			return "mech without parts"
		if u.items.size() > 2 or u.slots.size() > 2:
			return "too many cards on %s" % u.title()
	if cells.size() != s.grid.size():
		return "grid has ghosts"
	for p in s.players:
		if p.ap < 0 or p.mana < 0 or p.hand.size() > GameState.HAND_LIMIT:
			return "ap %d mana %d hand %d" % [p.ap, p.mana, p.hand.size()]
	if s.winner == -1 and (s.king_of(0) == null or s.king_of(1) == null):
		return "a king vanished without a winner"
	return ""

func run_pair(fa: String, fb: String) -> void:
	var rng := RandomNumberGenerator.new()
	for i in 6:
		var s := GameState.new_match([fa, fb], [GameData.styles(fa)[i % 2], GameData.styles(fb)[(i / 2) % 2]], i + 11)
		rng.seed = i + 100
		for step in 500:
			var list := s.actions()
			if list.is_empty() or rng.randf() < 0.05:
				list = [{"t": "end"}]
			# Random players take kings at once, so mostly look away to reach the late game.
			var calm := list.filter(func(a): return not a.get("hit", false))
			var a: Dictionary = calm[rng.randi() % calm.size()] if not calm.is_empty() and rng.randf() < 0.8 else list[rng.randi() % list.size()]
			var text := str(a)
			if not s.apply(a):
				failures.append("%s refused its own legal action %s" % [fa, text])
				return
			var bad := problem(s)
			if bad != "":
				failures.append("%s vs %s, match %d step %d after %s: %s" % [fa, fb, i, step, text, bad])
				return
			if s.winner != -1 or s.is_draw:
				break
	checks += 1

func test_iron_vs_eldritch() -> void:
	run_pair(IRON, ELD)

func test_dragon_vs_aether() -> void:
	run_pair(DRG, AET)

func test_eldritch_vs_aether() -> void:
	run_pair(ELD, AET)

func test_aether_vs_iron() -> void:
	run_pair(AET, IRON)

func test_dragon_vs_eldritch() -> void:
	run_pair(DRG, ELD)
