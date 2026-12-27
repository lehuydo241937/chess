## Puts pieces into every state a match can bring them into. For the tests of
## docs/TEST_PLAN_SKILLS.md.
class_name EffectCase
extends TestCase

const STATES := ["plain", "armed", "hero", "hurt", "shielded", "infected", "stunned", "big", "building", "helling", "flock", "husk", "thrall", "host",
	"king", "hero king", "egg", "bare egg", "dragon", "dragoneye", "megamech"]
const BARE := ["king", "hero king", "bare egg"]
const TOKENS := ["helling", "flock", "husk"]
const FIXED := ["big", "building", "flock", "king", "hero king", "egg", "bare egg", "dragon", "dragoneye", "megamech"]

## A piece of `side` in this state with its anchor on `at`.
func put(s: GameState, side: int, state: String, at: Vector2i) -> UnitState:
	var p := s.players[side]
	var was := p.faction
	var u: UnitState
	match state:
		"plain", "armed", "thrall":
			u = s.add_piece(side, "Knight", at)
			if state == "armed":
				u.items = ["plate_armor"]
				s.refresh_hp(u)
			elif state == "thrall":
				u.form = "thrall"
		"hero", "hurt", "shielded", "infected", "stunned":
			p.faction = IRON
			u = s.add_hero(side, "Pawn", "Fighter", at)
			match state:
				"hurt": u.hp = 1
				"shielded": u.shield = 2
				"infected": u.infection = 4
				"stunned": u.stunned = 1
		"big":
			p.faction = IRON
			u = s.add_hero(side, "Rook", "Fighter", at)
		"building", "host":
			p.faction = ELD
			u = s.add_hero(side, "Pawn", "Supporter" if state == "building" else "Fighter", at)
		"helling", "flock", "husk":
			u = helling(s, side, at)
			u.fresh = false
			if state == "flock":
				var f := 1 if side == 0 else -1
				u.offsets = [v(0, 0), v(0, -f), v(f, 0)]
				u.hp = 3
				u.max_hp = 3
			elif state == "husk":
				u.form = "husk"
				u.hp = 2
				u.max_hp = 2
		_:
			u = s.king_of(side)
			s.place(u, at)
			match state:
				"hero king":
					p.faction = IRON
					u.faction = IRON
					s.make_hero(u, "Fighter")
				"egg", "bare egg":
					u.form = "egg"
					u.timer = 6
					u.egg_kind = "wings"
					u.armor = 2 if state == "egg" else 0
				"dragon", "dragoneye":
					u.egg_kind = "wings" if state == "dragon" else "eye"
					s.hatch(u)
				"megamech":
					u.faction = AET
					u.form = "megamech"
					u.offsets = [v(0, 0), v(1, 0), v(0, 1), v(1, 1)]
					u.parts = ["Tanker", "Fighter", "Archer"].map(func(r): return {"role": r, "hp": 3, "max": 3, "trap": ""})
	p.faction = was
	s.rebuild_grid()
	s.events.clear()
	return u

## What can be lost, in one line: [shield, scales, HP of all parts, HP, squares], or "gone".
func life(s: GameState, u: UnitState) -> String:
	if not s.units.has(u.id):
		return "gone"
	return "shield %d, scales %d, parts %d, hp %d, squares %d" % [u.shield, u.armor, parts_hp(u), u.hp, u.offsets.size()]

func parts_hp(u: UnitState) -> int:
	return u.parts.reduce(func(sum, p): return sum + p.hp, 0)

## What the rules promise to be left after `n` damage by an ability or a spell.
func life_after(u: UnitState, state: String, n: int) -> String:
	if state in BARE:
		n = 0
	var shield := maxi(0, u.shield - n)
	var rest := maxi(0, n - u.shield)
	var scales := maxi(0, u.armor - rest)
	var parts := parts_hp(u) - mini(rest, 3) if not u.parts.is_empty() else 0
	var hp := u.hp if u.armor > 0 or not u.parts.is_empty() else u.hp - rest
	if hp <= 0:
		return "gone"
	return "shield %d, scales %d, parts %d, hp %d, squares %d" % [shield, scales, parts, hp, hp if u.form == "helling" else u.offsets.size()]

## A hero of any faction, whatever the player is.
func hero(s: GameState, side: int, faction: String, base: String, role: String, at: Vector2i) -> UnitState:
	var was := s.players[side].faction
	s.players[side].faction = faction
	var u: UnitState
	if base == "King":
		u = s.king_of(side)
		s.place(u, at)
		u.faction = faction
		s.make_hero(u, role)
	else:
		u = s.add_hero(side, base, role, at)
	s.players[side].faction = was
	s.events.clear()
	return u

## The text of an ability as the panel shows it.
func text_of(s: GameState, u: UnitState, skill: String) -> String:
	for k in s.skill_list(u):
		if k.id == skill:
			return k.text
	return ""

func number(text: String, pattern: String) -> int:
	var m := RegEx.create_from_string(pattern).search(text)
	return int(m.get_string(1)) if m != null else -1

## Every panel text of a piece in one string.
func panel(s: GameState, u: UnitState, viewer := 0) -> String:
	var out := ""
	for part in Dossier.of(s, u, viewer).sections:
		for e in part.entries:
			out += "%s: %s\n" % [e.title, e.text]
	return out

## What the pointer says before an action is done.
func foretold(s: GameState, a: Dictionary) -> String:
	var t := Chronicle.foresee(s, a)
	return "\n".join(Chronicle.preview(s, a, t)) if t != null else ""
