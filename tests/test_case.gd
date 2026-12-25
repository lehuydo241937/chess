class_name TestCase
extends RefCounted

const IRON := "Iron Sovereignty"
const ELD := "Eldritch Pact"
const DRG := "Dragon Soul"
const AET := "Aether-Mech"

var failures: Array[String] = []
var checks := 0

func eq(got, want, what: String) -> void:
	checks += 1
	if typeof(got) != typeof(want) or got != want:
		failures.append("%s: got %s, want %s" % [what, str(got), str(want)])

func near(got: float, want: float, what: String) -> void:
	checks += 1
	if absf(got - want) > 0.001:
		failures.append("%s: got %f, want %f" % [what, got, want])

func yes(cond, what: String) -> void:
	eq(bool(cond), true, what)

func no(cond, what: String) -> void:
	eq(bool(cond), false, what)

func v(x: int, y: int) -> Vector2i:
	return Vector2i(x, y)

## "e4" -> (4, 3)
func sq(n: String) -> Vector2i:
	return Vector2i(n.unicode_at(0) - 97, int(n.substr(1)) - 1)

func names(cells: Array) -> String:
	var out: Array[String] = []
	for c in cells:
		out.append(String.chr(97 + c.x) + str(c.y + 1))
	out.sort()
	return " ".join(out)

## Two kings in the corners, everything else empty, White to act with plenty of mana.
func duel(white := IRON, black := IRON) -> GameState:
	var s := GameState.blank([white, black])
	s.add_piece(0, "King", sq("a1"))
	s.add_piece(1, "King", sq("h8"))
	s.players[0].mana = 20
	s.players[1].mana = 20
	return s

func moves(s: GameState, n: String) -> String:
	return names(MoveFunctions.options(s, s.unit_at(sq(n))).moves)

func hits(s: GameState, n: String) -> String:
	return names(MoveFunctions.options(s, s.unit_at(sq(n))).attacks)

func go(s: GameState, a: String, b: String) -> bool:
	return s.apply({"t": "move", "id": s.unit_at(sq(a)).id, "to": sq(b)})

func use(s: GameState, u: UnitState, skill: String, to = null) -> bool:
	return s.apply({"t": "skill", "id": u.id, "skill": skill, "to": u.pos if to == null else to})

## Puts the card in the active player's hand and plays it.
func play(s: GameState, card: String, to = null, section := "") -> bool:
	s.players[s.turn].hand = s.players[s.turn].hand + [card]
	return s.apply({"t": "card", "card": card, "to": to if to != null else Vector2i.ZERO, "section": section})

## The squares this card could be played on right now.
func targets(s: GameState, card: String) -> String:
	return names(CardRules.options(s, card).map(func(a): return a.to))

func pass_turns(s: GameState, n: int) -> void:
	for i in n:
		s.apply({"t": "end"})

## A Helling that is ready to move.
func helling(s: GameState, side: int, pos: Vector2i) -> UnitState:
	var u := s.spawn_helling(side, pos)
	u.acted = false
	return u
