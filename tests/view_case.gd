## Helpers for tests that run the real match scene without a window.
class_name ViewCase
extends TestCase

func tree() -> SceneTree:
	return Engine.get_main_loop()

## The match scene with animations switched off. `computer` says who is played by it.
func open(factions: Array, computer := [false, false], match_seed := 5) -> MatchMonitor:
	Session.instant = true
	Session.factions = factions
	Session.styles = [GameData.styles(factions[0])[0], GameData.styles(factions[1])[0]]
	Session.computer = computer
	Session.level = 0
	Session.match_seed = match_seed
	Session.turn_time = 0
	var w: MatchMonitor = load("res://scenes/world.tscn").instantiate()
	tree().root.add_child(w)
	return w

func close(w: Node) -> void:
	w.free()

## Replaces the match with a hand-made position.
func set_up(w: MatchMonitor, s: GameState) -> void:
	s.events.clear()
	w.load_state(s)

func marks(w: MatchMonitor, kind: String) -> String:
	return names(w.board.marked(kind))

## Everything on screen that disagrees with the rules engine.
func mismatches(w: MatchMonitor) -> String:
	var bad: Array[String] = []
	var s := w.state
	if w.pieces.size() != s.units.size():
		bad.append("%d pieces shown, %d exist" % [w.pieces.size(), s.units.size()])
	for id in s.units:
		var u: UnitState = s.units[id]
		var p: ChessPiece = w.pieces.get(id)
		if p == null:
			bad.append("%s is missing" % u.title())
			continue
		if p.position.distance_to(Board.world(u.pos)) > 0.01:
			bad.append("%s stands in the wrong place" % u.title())
		if p.info.side != u.side or p.info.form != u.form or p.info.hp != u.hp or p.info.offsets != u.offsets:
			bad.append("%s looks wrong" % u.title())
	if w.board.squares.size() != s.tiles.size():
		bad.append("%d squares shown, %d exist" % [w.board.squares.size(), s.tiles.size()])
	for c in s.tiles:
		if w.board.squares.has(c) and w.board.squares[c].board_type != s.tiles[c].env:
			bad.append("land %s is wrong" % c)
	if w.board.scrap_shown() != s.scrap:
		bad.append("scrap is wrong")
	return ", ".join(bad)

## The line with this title in what `side` 0 reads about a piece.
func entry(s: GameState, u: UnitState, title: String) -> Dictionary:
	for part in Dossier.of(s, u, 0).sections:
		for e in part.entries:
			if e.title == title:
				return e
	return {"text": "", "skill": {}}
