## The small maps in the piece panel must say the same as the rules.
extends TestCase

const R := 6

## An empty field much larger than a board, with the Kings far away.
func field(faction: String) -> GameState:
	var s := GameState.blank([faction, IRON])
	for x in range(-14, 22):
		for y in range(-14, 22):
			s.tiles[v(x, y)] = {"env": "", "level": 0, "owner": 0}
	s.add_piece(0, "King", v(-14, -14))
	s.add_piece(1, "King", v(21, 21))
	return s

func cells_of_kind(map: Dictionary, kinds: Array) -> Array:
	var out: Array = map.get("cells", {}).keys().filter(func(c): return map.cells[c] in kinds)
	out.sort()
	return out

## Every ability with the shapes of all pieces that have it: [state, unit, ability]
func users() -> Array:
	var out: Array = []
	var seen := {}
	for faction in GameData.FACTIONS:
		for base in GameData.pieces[faction]:
			for role in GameData.ROLES:
				for side in 2:
					var s := GameState.blank([faction, faction])
					s = field(faction)
					s.players[1].faction = faction
					s.turn = side
					var u := s.add_hero(side, base, role, v(3, 3))
					for id in SkillRules.ids(u):
						var key := "%s %s" % [id, u.offsets]
						if not seen.has(key) and base != "King":
							seen[key] = true
							out.append([s, u, id])
	for form in [["dragon", GameData.dragon_shape(0)], ["dragoneye", [v(0, 0)]], ["megamech", [v(0, 0), v(1, 0), v(0, 1), v(1, 1)]]]:
		var s := field(DRG if form[0] != "megamech" else AET)
		var u := s.king_of(0)
		s.grid.erase(u.pos)
		u.form = form[0]
		u.offsets = form[1]
		if form[0] == "megamech":
			u.parts = [{"role": "Tanker", "hp": 3, "max": 3, "trap": ""}, {"role": "Fighter", "hp": 3, "max": 3, "trap": ""}, {"role": "Archer", "hp": 3, "max": 3, "trap": ""}]
		s.place(u, v(3, 3))
		for id in SkillRules.ids(u):
			out.append([s, u, id])
	return out

## The squares around `u` where a piece makes the ability usable or a target of it.
func found_by_trying(s: GameState, u: UnitState, id: String, foe: bool) -> Array:
	var out: Array = []
	for x in range(-R, R + 2):
		for y in range(-R, R + 2):
			var c := u.pos + v(x, y)
			if s.grid.has(c):
				continue
			var t := s.add_piece(1 - u.side if foe else u.side, "Pawn", c)
			if id == "reconnect":
				t.form = "hero"
				t.role = "Supporter"
			t.max_hp = 2
			if not SkillRules.targets(s, u, id).is_empty():
				out.append(v(x, y))
			s.remove(t)
	out.sort()
	return out

func test_maps_of_abilities_with_enemies_say_what_the_rules_say() -> void:
	for x in users():
		if not GameData.skills[x[2]].target in ["enemy", "enemy_line", "enemy_line_clear", "self_near_enemy"]:
			continue
		var map: Dictionary = Reach.of_skill(x[1], x[2])
		eq(cells_of_kind(map, ["foe", "aim"]), found_by_trying(x[0], x[1], x[2], true), "%s %s" % [x[2], x[1].title()])

func test_maps_of_abilities_with_allies_say_what_the_rules_say() -> void:
	for x in users():
		if not GameData.skills[x[2]].target in ["ally", "ally_hurt", "ally_part"]:
			continue
		var map: Dictionary = Reach.of_skill(x[1], x[2])
		eq(cells_of_kind(map, ["friend"]), found_by_trying(x[0], x[1], x[2], false), "%s %s" % [x[2], x[1].title()])

func test_maps_of_spawning_show_the_squares_around() -> void:
	for x in users():
		if GameData.skills[x[2]].target == "empty":
			var want: Array = SkillRules.targets(x[0], x[1], x[2]).map(func(c): return c - x[1].pos)
			want.sort()
			eq(cells_of_kind(Reach.of_skill(x[1], x[2]), ["new"]), want, "%s %s" % [x[2], x[1].title()])

func test_every_ability_that_names_squares_has_a_map() -> void:
	for id in GameData.skills:
		var u := UnitState.new()
		var text: String = GameData.skills[id].text.to_lower()
		var near: bool = ["adjacent", "within", "next to", "line", "beside", "touching"].any(func(w): return w in text)
		if near:
			no(Reach.of_skill(u, id).is_empty(), "%s: %s" % [id, text])

func test_every_card_that_names_squares_has_a_map() -> void:
	for id in GameData.cards:
		var text: String = GameData.cards[id].text.to_lower()
		var near: bool = ["adjacent", "within", "beside", "any direction", "like a knight", "along a line"].any(func(w): return w in text)
		if near and GameData.cards[id].type != "Dimension":
			no(Reach.of_card(id).is_empty(), "%s: %s" % [id, text])
	for id in ["iron_sword", "mend", "insight", "spike_trap"]:
		yes(Reach.of_card(id).is_empty(), "%s has nothing to do with squares" % id)

func test_the_map_of_fortify_shows_who_gets_a_shield() -> void:
	var s := field(IRON)
	var u := s.add_hero(0, "Rook", "Tanker", v(3, 3))
	var map: Dictionary = Reach.of_skill(u, "fortify")
	for x in range(-3, 5):
		for y in range(-3, 5):
			var c := u.pos + v(x, y)
			if s.grid.has(c):
				continue
			var t := s.add_piece(0, "Pawn", c)
			s.players[0].ap = 3
			u.cooldowns = {}
			use(s, u, "fortify")
			eq(map.cells.get(v(x, y), "") == "friend", t.shield > 0, "square %s" % v(x, y))
			s.remove(t)

func test_a_burst_shows_an_example_and_what_it_splashes() -> void:
	var s := field(ELD)
	var u := s.add_hero(0, "Bishop", "Archer", v(3, 3))
	var map: Dictionary = Reach.of_skill(u, "spore_burst")
	var aim: Array = cells_of_kind(map, ["aim"])
	eq(aim.size(), 1, "one example")
	var beside: Array = map.also
	eq(beside.size(), 8, "around it, without the target itself")
	yes(beside.all(func(c): return GameState.dist(c, aim[0]) == 1), "all beside the target")

func test_a_push_has_arrows_that_lead_away_and_a_magnet_pulls() -> void:
	var u := UnitState.new()
	for a in Reach.of_skill(u, "roar").arrows:
		yes(GameState.dist(a[1], v(0, 0)) > GameState.dist(a[0], v(0, 0)), "roar pushes away")
	var pull: Array = Reach.of_skill(u, "magnet").arrows[0]
	yes(GameState.dist(pull[1], v(0, 0)) < GameState.dist(pull[0], v(0, 0)), "magnet pulls closer")

func test_the_map_of_moves_tells_walking_from_hitting() -> void:
	var s := duel()
	var pawn := s.add_piece(0, "Pawn", sq("d2"))
	var map: Dictionary = Reach.of_moves(s, pawn)
	eq(cells_of_kind(map, ["move"]), [v(0, 1), v(0, 2)], "a pawn walks forward")
	eq(cells_of_kind(map, ["foe"]), [v(-1, 1), v(1, 1)], "and hits to the sides")
	var black := s.add_piece(1, "Pawn", sq("d6"))
	eq(cells_of_kind(Reach.of_moves(s, black), ["foe"]), [v(-1, -1), v(1, -1)], "the other way for Black")
	var knight := s.add_piece(0, "Knight", sq("b1"))
	eq(cells_of_kind(Reach.of_moves(s, knight), ["both"]).size(), 8, "a knight does both, whatever is in its way")

func test_the_map_of_moves_covers_what_a_big_piece_covers() -> void:
	var s := duel(IRON)
	var tank := s.add_hero(0, "Rook", "Fighter", sq("c3"))
	eq(tank.offsets.size(), 4, "a tank on four squares")
	var map: Dictionary = Reach.of_moves(s, tank)
	for o in tank.offsets:
		no(map.cells.has(o), "its own square %s" % o)
	for o in tank.offsets:
		for d in MoveFunctions.ORTHO:
			if not o + d in tank.offsets:
				yes(map.cells.has(o + d), "it rolls onto %s with all of its body" % (o + d))

func test_items_change_the_map_of_moves() -> void:
	var s := duel(IRON)
	var rook := s.add_piece(0, "Rook", sq("d4"))
	no(Reach.of_moves(s, rook).cells.has(v(1, 1)), "not without boots")
	rook.items = ["winged_boots"]
	yes(Reach.of_moves(s, rook).cells.has(v(1, 1)), "with boots")

func test_structures_have_no_moves() -> void:
	var s := duel(ELD)
	var hive := s.add_hero(0, "Pawn", "Supporter", sq("d4"))
	yes(MoveFunctions.is_rooted(hive), "cannot move")
	eq(cells_of_kind(Reach.of_moves(s, hive), ["move", "both"]), [], "no steps")

func test_a_banner_map_shows_who_it_helps() -> void:
	var s := field(IRON)
	var u := s.add_piece(0, "Rook", v(3, 3))
	u.items = ["war_banner"]
	var map: Dictionary = Reach.of_card("war_banner")
	for x in range(-3, 4):
		for y in range(-3, 4):
			if x == 0 and y == 0:
				continue
			var t := s.add_piece(0, "Pawn", u.pos + v(x, y))
			eq(map.cells.get(v(x, y), "") == "friend", s.damage_of(t) > 1, "square %s" % v(x, y))
			s.remove(t)

func test_a_bodyguard_map_shows_whom_it_protects() -> void:
	var s := field(IRON)
	var u := s.add_hero(0, "Pawn", "Tanker", v(3, 3))
	var map: Dictionary = Reach.of_role("Tanker", u.offsets)
	for c in [v(1, 0), v(-1, 1), v(2, 0), v(0, -2)]:
		var t := s.add_piece(0, "Pawn", u.pos + c)
		var foe := s.add_piece(1, "Queen", u.pos + c * 3)
		u.guard_ready = true
		s.turn = 1
		s.players[1].ap = 3
		s.apply({"t": "move", "id": foe.id, "to": t.pos})
		eq(map.cells.get(c, "") == "friend", s.units.has(t.id), "square %s" % c)
		if s.units.has(t.id):
			s.remove(t)
		if s.units.has(foe.id):
			s.remove(foe)
	eq(Reach.of_role("Fighter", u.offsets), {}, "other roles have none")

func test_a_minefield_map_shows_the_attacker_and_its_neighbours() -> void:
	var map: Dictionary = Reach.of_card("minefield")
	var aim: Array = cells_of_kind(map, ["aim"])
	eq(aim.size(), 1, "one attacker")
	var s := field(IRON)
	var u := s.add_hero(0, "Rook", "Tanker", v(3, 3))
	var foe := s.add_piece(1, "Queen", u.pos + aim[0])
	foe.hp = 9
	foe.max_hp = 9
	u.slots = ["minefield"]
	var hurt := {}
	for c in map.also + [aim[0] + v(3, 3)]:
		var t := s.add_piece(1, "Pawn", u.pos + c)
		t.hp = 5
		hurt[c] = t
	s.turn = 1
	s.players[1].ap = 3
	s.apply({"t": "move", "id": foe.id, "to": u.pos})
	for c in hurt:
		eq(hurt[c].hp < 5, c in map.also, "square %s" % c)
