## Part A of docs/TEST_PLAN_SKILLS.md: is the description correct?
extends EffectCase

## ability -> who has it: [faction, role]
const OWNERS := {
	"triage": [IRON, "Supporter"], "railgun": [IRON, "Archer"], "stim": [IRON, "Fighter"], "fortify": [IRON, "Tanker"], "research": [IRON, "Supporter"], "synthesize": [IRON, "Fighter"],
	"spawn_helling": [ELD, "Supporter"], "spawn_husk": [ELD, "Tanker"], "spore_burst": [ELD, "Archer"], "devour": [ELD, "Fighter"],
	"blessing": [DRG, "Supporter"], "flame_line": [DRG, "Archer"], "claw_sweep": [DRG, "Fighter"], "roar": [DRG, "Tanker"],
	"salvage": [AET, "Supporter"], "missiles": [AET, "Archer"], "rocket_dash": [AET, "Fighter"], "magnet": [AET, "Tanker"],
}
const BETTER := ["", "Queen", "Bishop", "research", "evolved", "eye"]

## A hero with this ability on d3, made better in one way.
func user(s: GameState, id: String, better := "", at := Vector2i(3, 2)) -> UnitState:
	var scholar: bool = id in ["research", "synthesize"]
	var u := hero(s, 0, OWNERS[id][0], "Bishop" if scholar else better if better in ["Queen", "Bishop"] else "Pawn", OWNERS[id][1], at)
	s.shrink(u)
	match better:
		"research": s.players[0].tier = 2
		"evolved": s.evolve(u)
		"eye": s.players[0].dragon_eye = true
	s.refresh_hp(u)
	s.players[0].ap = 9
	return u

func wall(s: GameState, side: int, at: Vector2i, hp := 9) -> UnitState:
	var t := s.add_piece(side, "Rook", at)
	t.hp = hp
	t.max_hp = 9
	return t

## Uses the ability and measures what its number is about.
func measure(s: GameState, u: UnitState, id: String) -> int:
	var at := u.pos + v(0, 1)
	match id:
		"triage":
			var t := wall(s, 0, at, 1)
			use(s, u, id, at)
			return t.hp - 1
		"railgun", "devour", "flame_line", "rocket_dash":
			var t := wall(s, 1, at)
			use(s, u, id, at)
			return 9 - t.hp
		"claw_sweep":
			var t := wall(s, 1, at)
			use(s, u, id)
			return 9 - t.hp
		"stim", "blessing":
			var t := wall(s, 1, at + v(0, 1) if id == "blessing" else at + v(1, 0))  # a Bishop strikes diagonally
			var by := u
			if id == "blessing":
				by = wall(s, 0, at)
				by.acted = false
			var before := s.damage_of(by)
			use(s, u, id, null if id == "stim" else at)
			s.apply({"t": "move", "id": by.id, "to": t.pos})
			return 9 - t.hp - before
		"fortify", "roar":
			use(s, u, id)
			return u.shield
		"magnet":
			wall(s, 1, at + v(0, 2))
			use(s, u, id, at + v(0, 2))
			return u.shield
		"research":
			use(s, u, id)
			return s.players[0].research
		"synthesize":
			use(s, u, id)
			return s.players[0].hand.size()
		"spawn_helling":
			use(s, u, id, at)
			return s.units.values().filter(func(t): return t.form == "helling").size()
		"spawn_husk":
			use(s, u, id, at)
			return s.unit_at(at).hp
		"spore_burst":
			var t := wall(s, 1, at)
			t.form = "hero"
			t.role = "Fighter"
			use(s, u, id, at)
			return t.infection
		"salvage":
			s.scrap = {at: 9}
			s.players[0].mana = 0
			use(s, u, id)
			return s.players[0].mana
		"missiles":
			for i in 7:
				wall(s, 1, v(i, 4))
			use(s, u, id)
			return s.units.values().filter(func(t): return t.side == 1 and t.base == "Rook" and t.hp == 8).size()
	return -1

func test_a1_the_number_in_the_text_is_the_number_that_happens() -> void:
	for id in OWNERS:
		for better in BETTER:
			var s := duel()
			var u := user(s, id, better)
			var text := text_of(s, u, id)
			var told := number(text, "(?:missing )?\\+?(\\d+) (?:HP|damage|shield|on its|research|random|Hellings|nearest)")
			match id:
				"stim": told = number(text, "deals \\+(\\d+)")
				"blessing": told = number(text, "\\+(\\d+) on its")
				"spore_burst": told = number(text, "by (\\d+)")
				"salvage": told = number(text, "up to (\\d+)")
				"missiles": told = number(text, "the (\\d+) nearest")
				"synthesize", "spawn_helling": told = 1 if told == -1 else told
			eq(measure(s, u, id), told, "%s, %s: %s" % [id, better if better != "" else "plain", text])

func test_a1_ability_power_reaches_every_ability() -> void:
	# Glossary: ability power is "the number in the text of an ability".
	for id in OWNERS:
		for better in ["research", "evolved", "eye", "Queen"]:
			if better == "Queen" and id in ["research", "synthesize"]:
				continue
			var s := duel()
			var plain := SkillRules.power(s, user(s, id), id)
			s = duel()
			var more := 0 if id in ["research", "synthesize"] else 1
			eq(SkillRules.power(s, user(s, id, better), id), plain + more, "%s with +1 ability power from %s" % [id, better])
	yes("Research and Synthesize" in Glossary.find("Ability power").text, "the exceptions are told")

func test_a2_ranges_are_as_far_as_the_text_says() -> void:
	for id in OWNERS.keys() + ["fire_breath", "dragon_fist"]:
		var text: String = GameData.skills[id].text
		var far := number(text, "(?:within|line of) (\\d+) squares")
		if far == -1:
			far = 1 if "next to" in text else 0
		if far == 0 or id in ["fortify", "spawn_helling", "spawn_husk", "roar"]:
			continue
		var friend: bool = GameData.skills[id].target.begins_with("ally")
		for n in [far, far + 1]:
			var s := duel()
			var u: UnitState
			if id in ["fire_breath", "dragon_fist"]:
				u = put(s, 0, "dragon" if id == "fire_breath" else "dragoneye", v(1, 0))
				s.shrink(u)
				s.place(u, v(1, 0))
			else:
				u = user(s, id, "", v(1, 0))
			if id == "salvage":
				s.scrap = {v(1, n): 1}
				s.players[0].mana = 0
			else:
				wall(s, 0 if friend else 1, v(1, n), 5)
			eq(not SkillRules.targets(s, u, id).is_empty(), n == far, "%s at %d squares" % [id, n])

func test_a3_price_and_waiting_time_are_real() -> void:
	for id in OWNERS:
		for better in ["", "Bishop"]:
			var s := duel()
			var u := user(s, id, better)
			var shown: Dictionary = s.skill_list(u).filter(func(k): return k.id == id)[0]
			measure(s, u, id)
			# measure() may also strike once
			eq(9 - s.players[0].ap - (1 if id in ["stim", "blessing"] else 0), shown.ap, id + " costs")
			var waited := 0
			while u.cooldowns.has(id) and waited < 5:
				pass_turns(s, 2)
				waited += 1
			eq(waited, shown.every, "%s %s is ready again after" % [better, id])

func test_a3_cards_cost_what_they_say() -> void:
	for card in GameData.cards:
		var d: Dictionary = GameData.cards[card]
		var s := duel(d.faction if d.faction != "" else IRON, IRON)
		var u := s.add_hero(0, "Pawn", "Fighter", v(3, 3))
		u.hp = 2
		u.acted = true
		u.cooldowns = {"stim": 1}
		wall(s, 1, v(4, 5))
		s.add_piece(0, "Rook", v(0, 3))
		var plain := s.add_piece(0, "Knight", v(6, 2))
		s.players[0].respawns = [{"base": "Pawn", "role": "Fighter", "lives": 0, "turns": 2}]
		s.players[0].hand = [card]
		var ways := CardRules.options(s, card).filter(func(a): return d.type != "Transformation" or a.to == plain.pos)
		yes(not ways.is_empty(), card + " can be played")
		if ways.is_empty():
			continue
		yes(s.apply(ways[0]), card + " is played")
		eq([20 - s.players[0].mana, 3 - s.players[0].ap], [3 if d.type == "Transformation" else int(d.cost), 1], card + " mana and actions")
