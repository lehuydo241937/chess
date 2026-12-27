## Runs a match on screen. The rules live in GameState; this scene turns clicks into
## actions, hands them to the rules, then plays back the events they produced.
class_name MatchMonitor
extends Node3D

## An action has been played back completely.
signal settled

const SKILL_COLOR := {
	"triage": Color("7dffa0"), "railgun": Color("8fe4ff"), "stim": Color("ff9d3b"), "fortify": Color("a8dcff"), "research": Color("8fe4ff"), "synthesize": Color("8fe4ff"),
	"spawn_helling": Color("b06bff"), "spawn_husk": Color("b06bff"), "spore_burst": Color("c2ff5e"), "devour": Color("d05bff"), "join": Color("b06bff"),
	"blessing": Color("ffd257"), "flame_line": Color("ff8a2b"), "claw_sweep": Color("ff5a3c"), "roar": Color("ffb03b"), "fire_breath": Color("ff8a2b"), "dragon_fist": Color("ffd257"),
	"salvage": Color("53f0ff"), "missiles": Color("ff7a4d"), "rocket_dash": Color("ff8a2b"), "magnet": Color("d98bff"), "assemble": Color("53f0ff"), "reconnect": Color("53f0ff"),
}
const ATTACK_COLOR := {"Iron Sovereignty": Color("ffd98a"), "Eldritch Pact": Color("c2ff5e"), "Dragon Soul": Color("ff9a3d"), "Aether-Mech": Color("53f0ff")}
const PIECE := preload("res://scenes/piece.tscn")
const UNTARGETED := ["none", "dead_host"]

var state: GameState
var pieces: Dictionary = {}  ## id -> ChessPiece
## Whose hand and point of view is on screen.
var viewer := 0
var selected := 0
## The picked ability or card: {"skill": id} or {"card": id}.
var tool := {}
var busy := false

## The line to the server if the other player sits somewhere else; null if not.
var online: Connection
## How a match on the server has ended, if not on the board: "gave up", "left" or "gone".
var cause := ""
var _asked := false    ## the server has not answered to the last action yet
var _missing := false  ## the enemy has lost the connection
## Seconds a player has for each turn; 0 for as long as they like.
var turn_time: int:
	get: return online.time if online != null else Session.turn_time

var entrance := Entrance.new()
## The last moves of both players, see Chronicle. The newest is at the end.
var history: Array = []

var _choices: Dictionary = {}  ## square -> action
var _thread: Thread
var _hover_cell := Vector2i(999, 999)
var _mouse := Vector2(-1, -1)
var _lunged := 0
var _volley := {}
var _seconds := 0.0  ## left on the clock of this turn
var opened: Array = []  ## factions that this match has unlocked
var _counted := false
var _mood := Mood.new()
var _salt := randi() % 100000
var _rewind := Rewind.new()

@onready var board: Board = $Board
@onready var camera: CameraPivot = $CameraPivot
@onready var effects: Effects = $Effects
@onready var ui: GameUI = $UI
@onready var _pieces_node: Node3D = $Pieces
@onready var _hover: Node3D = $Hover

func _ready() -> void:
	ui.setup(self)
	entrance.setup(self)
	add_child(entrance)
	if Online.stage == Connection.PLAYING:
		online = Online
		online.changed.connect(ui.refresh)
		var m := online.next()
		load_state(Wire.open(m.state))
		_seconds = m.left
	else:
		var match_seed: int = Session.match_seed if Session.match_seed != 0 else randi()
		load_state(GameState.new_match(Session.factions, Session.styles, match_seed))
	if not Session.instant:
		Models.prepare(state.players.map(func(p): return p.faction))
	Sound.side(state.players[state.turn].faction, "turn")
	_next_step()

func _exit_tree() -> void:
	if _thread != null and _thread.is_started():
		_thread.wait_to_finish()

## Shows a match from scratch.
func load_state(s: GameState) -> void:
	entrance.forget()
	state = s
	busy = false
	for id in pieces:
		pieces[id].queue_free()
	pieces.clear()
	board.clear()
	history = []
	_mood = Mood.new()
	opened = []
	_counted = false
	_seconds = turn_time
	viewer = s.turn
	if is_away(viewer) and not is_away(1 - viewer):
		viewer = 1 - viewer
	camera.look_from(viewer, true)
	board.show_names(viewer)
	_sync()
	_add_landmarks()
	_rewind = Rewind.new()
	_mark_turn()
	cancel()

func is_computer(side: int) -> bool:
	return online == null and Session.computer[side]

## Nobody at this screen plays this side: the computer does, or somebody on the server.
func is_away(side: int) -> bool:
	return side != online.side if online != null else Session.computer[side]

## One person against the computer.
func against_computer() -> bool:
	return is_computer(0) != is_computer(1)

## The enemies that could kill the King of whoever plays now; only told to people.
func threats() -> Array:
	var over := state.winner != -1 or state.is_draw
	return [] if over or busy or is_away(state.turn) else state.king_danger(state.turn)

## The person at the screen may act now.
func may_act() -> bool:
	return not busy and state.winner == -1 and not state.is_draw and not is_away(state.turn) and not ui.curtain_is_up() and not (online != null and online.lost)

# --- Choosing ------------------------------------------------------------

func click_cell(c: Vector2i) -> void:
	if may_act() and _choices.has(c):
		do(_choices[c])
		return
	var u := state.unit_at(c)
	if _explain(u):
		return
	if u == null or u.id == selected and tool.is_empty():
		cancel()
		return
	select(u)

func select(u: UnitState) -> void:
	tool = {}
	selected = u.id
	Sound.act(u, "select")
	_show_choices()

func cancel() -> void:
	tool = {}
	selected = 0
	_show_choices()

func pick_skill(id: String) -> void:
	var u: UnitState = state.units.get(selected)
	if u == null or not may_act() or u.side != state.turn:
		return
	if tool.get("skill", "") == id:
		if _choices.size() > 0 and GameData.skills[id].target.begins_with("self"):
			do(_choices.values()[0])
			return
		tool = {}
		_show_choices()
		return
	if SkillRules.why_not(state, u, id) != "":
		return
	var cells := SkillRules.targets(state, u, id)
	if cells.is_empty():
		return
	tool = {"skill": id}
	_show_choices()

func pick_card(card: String) -> void:
	if not may_act() or state.turn != viewer:
		return
	var options := CardRules.options(state, card)
	if options.is_empty():
		ui.toast(card_problem(card))
		return
	var at_once := _needs_no_choice(card, options)
	if tool.get("card", "") == card:
		if at_once:
			do(options[0])
		else:
			cancel()
		return
	selected = 0
	tool = {"card": card}
	Sound.play("card")
	_show_choices()

## A card that is played as it is: it has no target, or only one land to shape.
func _needs_no_choice(card: String, options: Array) -> bool:
	var target: String = GameData.cards[card].target
	return target in UNTARGETED or target == "section" and options.size() == 1

## The picked card is played with a click on itself.
func plays_at_once() -> bool:
	return tool.has("card") and _needs_no_choice(tool.card, CardRules.options(state, tool.card))

func pick_section(section: String) -> void:
	if may_act() and tool.has("card"):
		do({"t": "card", "card": tool.card, "to": Vector2i.ZERO, "section": section})

## A card was dragged out of the hand and let go at this point of the screen.
func drop_card(at: Vector2) -> void:
	if not may_act() or not tool.has("card"):
		return
	var options := CardRules.options(state, tool.card)
	if _needs_no_choice(tool.card, options):
		do(options[0])
		return
	var c := cell_under(at)
	if _choices.has(c):
		do(_choices[c])
	else:
		_explain(state.unit_at(c))

## Says why the picked card cannot go on this piece.
func _explain(u: UnitState) -> bool:
	if u == null or not may_act() or not tool.has("card"):
		return false
	var why := CardRules.why_not_on(state, tool.card, u)
	if why == "":
		return false
	ui.toast(why)
	return true

## Why a card cannot be played right now, in a few words.
func card_problem(card: String) -> String:
	return CardRules.why_not(state, card)

func _show_choices() -> void:
	board.clear_marks()
	_choices.clear()
	for p: ChessPiece in pieces.values():
		p.selected = p.info.id == selected
	var u: UnitState = state.units.get(selected)
	if u != null:
		board.mark("select", state.cells_of(u))
	if may_act() and not tool.is_empty():
		var kind := "skill" if tool.has("skill") else "card"
		if kind == "skill":
			for c in SkillRules.targets(state, u, tool.skill):
				_choices[c] = {"t": "skill", "id": u.id, "skill": tool.skill, "to": c}
		elif not GameData.cards[tool.card].target in UNTARGETED + ["section"]:
			for a in CardRules.options(state, tool.card):
				_choices[a.to] = a
		# A big piece can be picked by any of its squares.
		for c in _choices.keys():
			var t := state.unit_at(c)
			if t != null:
				for part in state.cells_of(t):
					if not _choices.has(part):
						_choices[part] = _choices[c]
		board.mark(kind, _choices.keys())
		if kind == "card" and GameData.cards[tool.card].has("reach"):
			board.mark("range", _range_of(tool.card))
	elif may_act() and u != null and state.can_act(u) and state.players[state.turn].ap > 0:
		var o := MoveFunctions.options(state, u)
		var walks := MoveFunctions.by_square(state, u, o.moves)
		var strikes := MoveFunctions.by_square(state, u, o.attacks, true)
		for list in [walks, strikes]:
			for c in list:
				_choices[c] = {"t": "move", "id": u.id, "to": list[c]}
		# An enemy that covers several squares can be clicked on any of them.
		for c in strikes:
			for part in state.cells_of(state.unit_at(c)) if state.unit_at(c) != null else []:
				if not _choices.has(part):
					_choices[part] = _choices[c]
		board.mark("move", walks.keys())
		board.mark("attack", strikes.keys())
	var danger: Array = []
	for t in threats():
		danger += state.cells_of(t)
	board.mark("threat", danger)
	ui.refresh()
	show_area({})
	if board.squares.has(_hover_cell):
		point_at_square(_hover_cell)  # what a click there does has changed

## The free squares and enemies around the pieces that a card with a range is used from.
func _range_of(card: String) -> Array:
	var out := {}
	for u in CardRules.sources(state, card, state.turn):
		for c in Reach.around(u.offsets, int(GameData.cards[card].reach)):
			var there := state.unit_at(u.pos + c)
			if state.tiles.has(u.pos + c) and (there == null or there.side != state.turn):
				out[u.pos + c] = true
	return out.keys()

func end_turn() -> void:
	if not may_act():
		return
	if threats().is_empty():
		do({"t": "end"})
		return
	Sound.play("warn")
	ui.ask("End your turn?", GameUI.danger_text(state, state.turn), "End turn", do.bind({"t": "end"}))

## The share of the time for this turn that is left, or -1 without a clock.
func time_left() -> float:
	return clampf(_seconds / turn_time, 0.0, 1.0) if turn_time > 0 else -1.0

## Runs the clock. It only runs while somebody at the screen can act, or somebody on the server.
func tick(delta: float) -> void:
	if turn_time <= 0:
		return
	if online != null and is_away(state.turn) and not busy and state.winner == -1 and not state.is_draw:
		_seconds -= delta  # only shown: the server ends their turn
		ui.timeline.show_time(time_left(), maxf(0.0, _seconds))
		return
	if not may_act() or ui.stops_the_clock():
		return
	var before := ceili(_seconds)
	_seconds -= delta
	if _seconds <= 0.0:
		ui.toast("Time is up. Your turn has ended.")
		Sound.play("warn")
		do({"t": "end"})
	elif ceili(_seconds) < before and Timeline.stage(time_left()) == "danger":
		Sound.play("tick")
	ui.timeline.show_time(time_left(), maxf(0.0, _seconds))

# --- Playing -------------------------------------------------------------

## Applies an action and plays back what happened. Returns once everything has settled.
## A match on the server is not touched here: the action is sent, and `listen` gets the answer.
func do(a: Dictionary) -> bool:
	if busy:
		return false
	if online != null:
		busy = true
		_asked = true
		cancel()
		online.act(a)
		return true
	var about := _about(a)
	var by := state.turn
	if not state.apply(a):
		return false
	if not is_away(by):
		_rewind.note(a)
	var list := state.events.duplicate()
	state.events.clear()
	await _play_back(a, about, list)
	return true

## What has to be known about an action from before it happens.
func _about(a: Dictionary) -> Dictionary:
	var out := {"entry": {}, "names": Chronicle.names(state, state.turn), "actor": a.get("id", 0)}
	if a.t != "end" and (not a.has("id") or state.units.has(a.id)):
		out.entry = Chronicle.entry(state, a)
	if a.t == "card" and a.card in ["haste", "overdrive"]:
		out.actor = state.unit_at(a.to).id
	return out

## Shows an action that `state` already contains.
func _play_back(a: Dictionary, about: Dictionary, list: Array) -> void:
	busy = true
	var entry: Dictionary = about.entry
	var actor: int = about.actor
	if not entry.is_empty():
		history = (history + [entry]).slice(-Chronicle.KEEP)
	cancel()
	for e in list:
		await _show_event(e)
	await _bring_back_attacker()
	_volley = {}
	if a.t == "end":
		_tell_land(list)
	if not entry.is_empty():  # told when it has been seen
		entry.more = Chronicle.results(list, about.names, state)
	_sync()
	busy = false
	if a.t == "end":
		_mark_turn()
	# Whoever has got a second move is about to make it.
	if a.t != "end" and state.units.has(actor) and may_act() and state.players[state.turn].ap > 0 and state.can_act(state.units[actor]):
		selected = actor
	_show_choices()
	settled.emit()
	_next_step()

## Takes the next piece of news from the server, unless something is still being shown.
func listen() -> void:
	if online == null or busy and not _asked:
		return
	var m := online.next()
	if m.is_empty():
		return
	match m.t:
		"did":
			var about := _about(m.action)
			_asked = false
			state = Wire.open(m.state)
			await _play_back(m.action, about, m.events)
		"start", "refused":  # the match as it really is
			var past := history
			load_state(Wire.open(m.state))
			history = past
			_asked = false
			_missing = false
			_seconds = m.left
			cancel()
			_next_step()
		"over":
			_asked = false
			busy = false
			cause = m.why
			state.winner = m.winner
			state.is_draw = m.winner == -1
			cancel()
			_next_step()
		"away", "here":
			_missing = m.t == "away"
			ui.refresh()

## What is wrong with the connection, "" if nothing is.
func trouble() -> String:
	if online == null or state.winner != -1 or state.is_draw:
		return ""
	if online.lost:
		return "Connection lost. Trying to get back into the match."
	return "The enemy has lost the connection. If they do not come back soon, you win." if _missing else ""

# --- Undo ----------------------------------------------------------------

## A turn of the person against the computer begins: this is where Undo leads back to.
func _mark_turn() -> void:
	if against_computer() and not is_away(state.turn) and state.winner == -1 and not state.is_draw:
		_rewind.turn_begins(state, history)

## Not while the computer plays, and not after a victory.
func can_undo() -> bool:
	var over := state.winner != -1 or state.is_draw
	var mine := not is_away(state.turn) if not over else state.winner == -1 or is_away(state.winner)
	return against_computer() and mine and not busy and _rewind.is_open()

func undo_text() -> String:
	return _rewind.text(is_away(state.turn) or state.winner != -1 or state.is_draw)

## Back to the beginning of the closest turn, see Rewind.
func undo() -> void:
	if not can_undo():
		return
	tool = {}
	selected = 0
	var land := state.tiles
	var then := _rewind.back()
	state = then.state
	history = then.history
	opened = []
	_mood = Mood.new()
	_seconds = turn_time
	board.mark("last", [])
	if land != state.tiles:
		board.clear()
		board.show_names(viewer)
	_sync()
	if land != state.tiles:
		_add_landmarks()
		camera.frame(board.bounds())
	cancel()
	Sound.side(state.players[state.turn].faction, "turn")
	ui.announce("Back to turn %d" % state.turn_number, viewer)

## The landmarks of all land that has been shaped.
func _add_landmarks() -> void:
	for side in 2:
		for section in state.players[side].sections:
			board.add_landmarks(state.players[side].faction, GameState.section_cells(side, section))

## Infection that comes from standing on Eldritch land is nobody's move, so it is told here.
func _tell_land(events: Array) -> void:
	var ill := {}
	for e in events:
		if e.e == "convert":
			return  # that has been told, and matters more
		if e.e == "infect" and state.units.has(e.id) and state.units[e.id].side == viewer:
			ill[e.id] = true
	if state.turn != viewer and not ill.is_empty():
		ui.toast("Eldritch land infects %d of your pieces." % ill.size())

func _next_step() -> void:
	if state.winner != -1 or state.is_draw:
		if not _counted:
			_counted = true
			if cause == "":  # else it was not played to its end
				opened = Session.finish_match([0, 1].filter(func(side): return not is_away(side)).map(func(side): return state.players[side].faction))
		ui.show_result()
	elif is_computer(state.turn):
		_computer_step.call_deferred()

func _computer_step() -> void:
	if busy or state.winner != -1 or state.is_draw or not is_computer(state.turn):
		return
	_salt += 1
	var act: Dictionary
	if Session.instant:
		act = ComputerPlayer.choose(state, Session.level, _salt)
	else:
		busy = true
		ui.refresh()
		_thread = Thread.new()
		_thread.start(ComputerPlayer.choose.bind(state, Session.level, _salt))
		await _wait(0.35)
		while _thread.is_alive():
			await _wait(0.03)
		act = _thread.wait_to_finish()
		busy = false
	do(act)

## Bound to this node, so leaving the match simply drops whatever was waiting.
func _wait(seconds: float) -> void:
	if Session.instant:
		return
	var t := create_tween()
	t.tween_interval(seconds / Session.speed)
	await t.finished

## The side at the screen hears its own faction: louder drums in a fight, and its King's heart if he is threatened.
func _set_music() -> void:
	var name: String = Dress.SETS[state.players[viewer].faction].key
	if state.winner != -1 or state.is_draw:
		Sound.want({name + "_calm": 0.35})
	else:
		Sound.want({name + "_calm": 1.0, name + "_battle": _mood.battle(), "danger": 1.0 if state.king_threatened(viewer) else 0.0})

## Makes the scene equal to the rules, whatever the animations did.
func _sync() -> void:
	for id in pieces.keys():
		if not state.units.has(id):
			pieces[id].queue_free()
			pieces.erase(id)
	for id in state.units:
		var u: UnitState = state.units[id]
		var p: ChessPiece = pieces.get(id)
		if p == null:
			p = _new_piece(u)
		p.show_unit(u, state.players[u.side].dragon_eye)
		p.place(u.pos)
		p.scale = Vector3.ONE
		p.set_ready(u.side != state.turn or _has_something_to_do(u))
	board.sync(state)
	_set_music()
	ui.refresh()

func _has_something_to_do(u: UnitState) -> bool:
	if u.stunned > 0 or state.players[u.side].ap < 1:
		return false
	return not u.acted or SkillRules.ids(u).any(func(id): return SkillRules.why_not(state, u, id) == "")

func _new_piece(u: UnitState) -> ChessPiece:
	var p: ChessPiece = PIECE.instantiate()
	(_pieces_node.get_child(u.side) as Node3D).add_child(p)
	pieces[u.id] = p
	p.show_unit(u, state.players[u.side].dragon_eye)
	p.place(u.pos)
	return p

func _bring_back_attacker() -> void:
	if _lunged != 0 and pieces.has(_lunged):
		await pieces[_lunged].return_to(pieces[_lunged].info.pos)
	_lunged = 0

## Takes the unit's final look and place from the rules.
func _rebuild(id: int) -> ChessPiece:
	var p: ChessPiece = pieces.get(id)
	if p != null and state.units.has(id):
		var u: UnitState = state.units[id]
		p.show_unit(u, state.players[u.side].dragon_eye)
		p.place(u.pos)
	return p

func _show_event(e: Dictionary) -> void:
	_mood.hear(e)
	_set_music()
	var p: ChessPiece = pieces.get(e.get("id", 0))
	if p == null and e.has("id") and not e.e in ["spawn", "card"]:
		return
	match e.e:
		"turn":
			await _show_turn(e.side)
		"move", "dash", "warp", "aside":
			var from := p.info.pos
			p.info.pos = e.to
			if e.id == _lunged:
				_lunged = 0
			if e.e == "warp":
				Sound.cast("warp")
				await p.warp_to(e.to)
			else:
				if e.e != "dash":
					Sound.act(p.info, "go")
				await p.walk_to(e.to, e.e)
				Sound.act(p.info, "step")
			if e.e != "aside":
				board.mark("last", p.info.offsets.map(func(o): return from + o) + p.info.offsets.map(func(o): return e.to + o))
		"swap":
			var q: ChessPiece = pieces.get(e["with"])
			var a := p.info.pos
			p.info.pos = q.info.pos
			q.info.pos = a
			Sound.cast("warp")
			p.warp_to(p.info.pos)
			await q.warp_to(q.info.pos)
		"attack":
			await _show_attack(p, e)
		"damage":
			await _show_damage(p, e)
		"blocked":
			p.info.shield -= e.n
			Sound.act(p.info, "block")
			effects.ring(p.chest(), Color("a8dcff"), 1.1)
			ui.overlay.float_text(p.head(), "Blocked", Color("d8f6ff"), 28)
			await _wait(0.15)
		"heal":
			p.info.hp = mini(p.info.max_hp, p.info.hp + e.n)
			Sound.act(p.info, "heal")
			effects.burst(p.foot(), Color("7dffa0"), 10, 2.0, 2.0)
			ui.overlay.float_text(p.head(), "+%d" % e.n, Look.GOOD)
			await _wait(0.06)
		"shield":
			p.info.shield = e.n
			Sound.act(p.info, "shield")
			effects.ring(p.foot() + Vector3(0, 0.3, 0), Color("a8dcff"), 1.2)
			await _wait(0.05)
		"death":
			Sound.act(p.info, "death")
			effects.burst(p.chest(), ChessPiece.TEAM[p.info.side].lightened(0.15), 22, 5.0)
			pieces.erase(e.id)
			p.die()
			if p.info.base == "King":
				camera.shake(1.2)
				await _wait(0.9)
			else:
				await _wait(0.22)
		"infect":
			p.info.infection = e.n
			Sound.cast("infect")
			effects.burst(p.chest(), Color("c2ff5e"), 12, 2.4)
			ui.overlay.float_text(p.head(), "Infected %d" % e.n, Look.SPORE, 26)
			await _wait(0.12)
		"convert":
			Sound.cast("convert")
			effects.burst(p.chest(), Color("b06bff"), 30, 4.5)
			_rebuild(e.id)
			p.swell()
			ui.overlay.float_text(p.head(), "Changes sides", Color("d9a8ff"), 28)
			ui.toast(ui.turned_text(p.info))
			await _wait(0.35)
		"stun":
			p.info.stunned = 2
			Sound.cast("stun")
			effects.burst(p.chest(), Color("9fe8ff"), 14, 3.0)
			ui.overlay.float_text(p.head(), "Stunned", Color("9fe8ff"), 28)
			await _wait(0.2)
		"guard":
			ui.overlay.float_text(p.head(), "Takes the hit", Look.IVORY, 28)
			effects.ring(p.foot() + Vector3(0, 0.2, 0), Color("ffffff"), 1.4)
			Sound.act(p.info, "shield")
			await _wait(0.2)
		"trap":
			Sound.cast("trap")
			effects.burst(p.chest(), Look.TYPE_COLOR.Trap, 26, 5.0)
			await ui.show_card(e.card, p.info.faction, false)
		"trap_set":
			effects.ring(p.foot() + Vector3(0, 0.1, 0), Look.GOLD)
		"equip":
			Sound.act(p.info, "buff")
			_rebuild(e.id)
			effects.ring(p.foot() + Vector3(0, 0.2, 0), Look.GOLD)
			p.swell()
			await _wait(0.15)
		"buff":
			Sound.act(p.info, "buff")
			effects.burst(p.foot(), Look.GOLD, 12, 2.2, 2.0)
			await _wait(0.12)
		"transform":
			await _show_entrance(e.id, Look.FACTIONS[p.info.faction].color)
		"promote":
			if state.winner == -1:
				await _show_entrance(e.id, Look.GOLD)
			else:
				_rebuild(e.id)  # the match is over: nothing may come before the result
		"evolve":
			await _show_change(e.id, Color("53f0ff"))
		"egg":
			await _show_entrance(e.id, Color("ff8a2b"))
		"hatch":
			var mine: bool = p.info.side == viewer
			ui.toast("%s egg has hatched. %s" % ["Your" if mine else "The enemy", "The King is an Elder Dragon now, with 4 scales." if e.form == "dragon" else "The King has 2 scales, and all %s heroes +1 HP, damage and ability power." % ("your" if mine else "enemy")])
			await _show_entrance(e.id, Color("ff8a2b"))
		"reshape":
			_rebuild(e.id)
		"part_lost":
			Sound.cast("part_lost")
			effects.burst(p.chest(), Color("53f0ff"), 30, 6.0)
			camera.shake(0.5)
			_rebuild(e.id)
			await _wait(0.2)
		"disassemble":
			Sound.act(p.info, "death")
			await _show_change(e.id, Color("53f0ff"))
		"assemble":
			for id in e.absorbed:
				if pieces.has(id):
					pieces[id].fly_into(p.chest() + Vector3(0, 1, 0))
					pieces.erase(id)
			await _wait(0.4)
			await _show_entrance(e.id, Color("53f0ff"))
		"join":
			for id in e.absorbed:
				if pieces.has(id):
					pieces[id].queue_free()
					pieces.erase(id)
			_rebuild(e.id)
			p.swell()
			await _wait(0.1)
		"spawn":
			if state.units.has(e.id):
				# At the start of a turn the scene is already up to date and has it.
				if p == null:
					p = _new_piece(state.units[e.id])
				Sound.act(p.info, "appear")
				effects.burst(p.foot(), Look.FACTIONS[p.info.faction].color, 12, 2.5)
				if p.info.form == "hero":
					ui.overlay.float_text(p.head(), "Is back", Look.IVORY, 28)
				await p.grow_in()
		"scrap":
			if e.n > 0:
				Sound.cast("scrap")
			board.set_scrap(e.to, e.n)
		"scrap_taken":
			Sound.cast("scrap_taken")
			effects.burst(p.foot(), Color("53f0ff"), 10, 2.0, 2.0)
			ui.overlay.float_text(p.head(), "+%d Scrap" % e.n, Color("53f0ff"), 28)
		"land":
			await _show_land(e)
		"tier":
			ui.toast("Research: all %s heroes now have %s." % ["your" if e.side == viewer else "enemy", ["", "+1 HP (not a King)", "+1 ability power", "+1 damage"][e.tier]])
			Sound.cast("tier")
			for q: ChessPiece in pieces.values():
				if q.info.side == e.side and q.info.form == "hero":
					effects.ring(q.foot() + Vector3(0, 0.2, 0), Color("8fe4ff"))
			await _wait(0.3)
		"draw":
			if e.side == viewer:
				Sound.play("draw")
		"burn":
			if e.side == viewer:
				ui.toast("You hold 8 cards already. %s is thrown away." % GameData.cards[e.card].name)
		"skill":
			await _show_skill(p, e)
		"card":
			await _show_card(p, e)

func _show_turn(side: int) -> void:
	_seconds = turn_time
	_sync()
	if not is_away(side):
		var swap := viewer != side
		viewer = side
		if swap or (not is_away(0) and not is_away(1)):
			ui.raise_curtain(side)
			if not Session.instant:
				await ui.curtain_closed
			camera.look_from(side)
			board.show_names(side)
			_sync()
	Sound.side(state.players[side].faction, "turn")
	ui.announce({"You": "Your turn", "Enemy": "Enemy turn"}.get(ui.who(side), "%s to move" % Look.SIDE_NAME[side]), side)
	await _wait(0.45)

## A piece becomes something new: a scene the first time, a short version after that.
func _show_entrance(id: int, color: Color) -> void:
	var u: UnitState = state.units.get(id)
	var p := pieces[id] as ChessPiece
	if Session.instant or u == null or Entrance.key(u) == Entrance.key(p.info):
		await _show_change(id, color)
		return
	await entrance.play(p, u, color)

func _show_change(id: int, color: Color) -> void:
	var p := pieces[id] as ChessPiece
	Sound.act(state.units.get(id, p.info), "change")
	effects.burst(p.chest(), color, 34, 5.0)
	effects.ring(p.foot() + Vector3(0, 0.15, 0), color, 2.2)
	await _wait(0.12)
	_rebuild(id)
	p.swell()
	await _wait(0.45)

func _show_attack(p: ChessPiece, e: Dictionary) -> void:
	var at := Board.world(e.to) + Vector3(0, 1.0, 0)
	if MoveFunctions.strikes_with_body(p.info) and not e.targets.is_empty() and pieces.has(e.targets[0]):
		at = pieces[e.targets[0]].chest()
	board.mark("last", p.info.offsets.map(func(o): return p.info.pos + o) + [Board.cell_at(at)])
	if e.ranged:
		await p.strike()
		Sound.act(p.info, "shot")
		p.recoil(at - p.chest())
		await effects.shoot(p.chest(), at, ATTACK_COLOR.get(p.info.faction, Color.WHITE), 0.35, 0.2)
	else:
		_lunged = e.id
		await p.lunge(at, "attack", Sound.act.bind(p.info, "swing"))

func _show_damage(p: ChessPiece, e: Dictionary) -> void:
	if not _volley.is_empty() and pieces.has(_volley.id):
		Sound.cast("missiles")
		await effects.shoot(pieces[_volley.id].head(), p.chest(), _volley.color, 1.4, 0.12)
	if p.info.armor > 0:
		p.info.armor = maxi(0, p.info.armor - e.n)
	elif p.info.form != "megamech":
		p.info.hp = maxi(0, p.info.hp - e.n)
	Sound.act(p.info, "hurt")
	effects.burst(p.chest(), Color("ffb08a"), 12, 4.0)
	ui.overlay.float_text(p.head(), "-%d" % e.n, Look.BAD, 40)
	p.shake()
	if e.n >= 3:
		camera.shake(0.35)
	await _wait(0.2)

func _show_land(e: Dictionary) -> void:
	Sound.side(state.players[e.side].faction, "land")
	var grew: bool = not board.squares.has(e.cells[0])
	for i in e.cells.size():
		var c: Vector2i = e.cells[i]
		var q := board.set_tile(c, state.tiles[c])
		if not Session.instant:
			var t := q.create_tween()
			var rest := q.position.y
			q.position.y = rest - (9.0 if grew else 0.8)
			t.tween_property(q, "position:y", rest, 0.7 if grew else 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			if i % 8 == 7:
				await _wait(0.05)
	board.add_landmarks(state.players[e.side].faction, e.cells)
	if grew:
		camera.frame(board.bounds())
	await _wait(0.5)

func _show_skill(p: ChessPiece, e: Dictionary) -> void:
	var color: Color = SKILL_COLOR[e.skill]
	var at := Board.world(e.to) + Vector3(0, 1.0, 0)
	ui.overlay.float_text(p.head(), GameData.skills[e.skill].name, color.lightened(0.3), 28)
	match e.skill:
		"railgun":
			await p.strike("skill")
			Sound.cast(e.skill)
			p.recoil(at - p.chest())
			effects.beam(p.chest(), at + (at - p.chest()).normalized() * 1.5, color)
			await _wait(0.2)
		"flame_line", "fire_breath":
			await p.strike("skill")
			Sound.cast(e.skill)
			var way := (at - p.chest()).normalized()
			var reach := 2.0 * float(GameData.skills[e.skill].range)
			effects.beam(p.chest(), p.chest() + way * reach, color, 0.3)
			for i in 4:
				effects.burst(p.chest() + way * reach * (i + 1) / 4.0, color, 12, 3.0)
				await _wait(0.05)
		"missiles":
			_volley = {"id": e.id, "color": color}
			await p.strike("skill")
		"spore_burst", "triage", "blessing":
			await p.strike("skill")
			Sound.cast(e.skill)
			await effects.shoot(p.head(), at, color, 1.2)
			effects.ring(at - Vector3(0, 0.8, 0), color, 3.0 if e.skill == "spore_burst" else 1.4)
		"devour", "dragon_fist":
			_lunged = e.id
			await p.lunge(at, "skill", Sound.cast.bind(e.skill))
		"rocket_dash":
			p.act("skill")
			Sound.cast(e.skill)
			effects.burst(p.foot(), color, 20, 3.0)
			await _wait(0.1)
		"magnet":
			await p.strike("skill")
			Sound.cast(e.skill)
			effects.beam(p.chest(), at, color, 0.18)
			await _wait(0.2)
		"claw_sweep", "roar":
			await p.strike("skill")
			Sound.cast(e.skill)
			effects.ring(p.foot() + Vector3(0, 0.4, 0), color, 3.2)
			camera.shake(0.3)
			await _wait(0.2)
		"assemble", "reconnect":
			Sound.cast(e.skill)
		_:
			await p.strike("skill")
			Sound.cast(e.skill)
			effects.burst(p.foot(), color, 16, 2.4, 2.4)
			effects.ring(p.foot() + Vector3(0, 0.2, 0), color)
			await _wait(0.15)

func _show_card(p: ChessPiece, e: Dictionary) -> void:
	var secret: bool = e.card == "" or GameData.cards[e.card].type == "Trap"
	Sound.play("card")
	if e.side != viewer or is_away(e.side):
		await ui.show_card(e.card, state.players[e.side].faction, secret)
	if e.card == "wyrmfire":
		Sound.cast("flame_line")
		effects.beam(p.chest() + Vector3(0, 9, 0), p.foot(), Color("ff8a2b"), 0.5)
		await _wait(0.12)

# --- Mouse and keys ------------------------------------------------------

func _input(event: InputEvent) -> void:
	if event is InputEventMouse:
		_mouse = event.position

## Where the mouse is on the screen.
func pointer() -> Vector2:
	return _mouse

## The square it points at.
func pointed_cell() -> Vector2i:
	return _hover_cell

func _unhandled_input(event: InputEvent) -> void:
	if ui.is_blocking():
		return
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			click_cell(cell_under(event.position))
		elif event.button_index == MOUSE_BUTTON_RIGHT and not event.pressed and not camera.was_dragged():
			cancel()
	elif event.is_action_pressed("end_turn"):
		end_turn()
	elif event.is_action_pressed("undo"):
		undo()

func _process(delta: float) -> void:
	Models.poll()
	if not Session.instant:
		tick(delta)
		listen()
	var c := Vector2i(999, 999)
	if get_viewport().gui_get_hovered_control() == null and not ui.is_blocking():
		c = cell_under(_mouse)
	if c != _hover_cell:
		point_at_square(c)

func point_at_square(c: Vector2i) -> void:
	_hover_cell = c
	var then := Chronicle.foresee(state, _choices.get(c, {}))
	_show_landing(c, then)
	var on: bool = board.squares.has(c)
	_hover.visible = on
	_hover.is_glow = on and _choices.has(c)
	if on:
		_hover.position = Board.world(c)
	ui.hover(state.unit_at(c) if on else null, _choices.get(c, {}), then)

## Marks on the board what a line of the piece panel is about. An empty line clears them,
## except that an enemy that has been clicked keeps showing where it can go.
func show_area(entry: Dictionary) -> void:
	var found := {"reach": [], "step": [], "friend": [], "foe": [], "new": [], "scrap": []}
	var u: UnitState = state.units.get(ui.panel.data.get("id", 0))
	var chosen: UnitState = state.units.get(selected)
	if entry.is_empty() and chosen != null and chosen.side != viewer:
		u = chosen
		entry = {"title": "Moves"}
	if u != null and entry.get("title", "") == "Moves":
		# These are not an example: they are the squares it can really reach now.
		# Those of an enemy are red: nobody can click there.
		var o := MoveFunctions.options(state, u)
		found["step" if u.side == viewer else "reach"] = MoveFunctions.by_square(state, u, o.moves).keys()
		found.foe = MoveFunctions.by_square(state, u, o.attacks, true).keys()
	elif u != null and not entry.is_empty() and (tool.get("skill", "") == "" or entry.skill.get("id", "") != tool.skill):
		# While the ability waits for a target, only the real targets are lit.
		var kinds := {"friend": "friend", "king": "friend", "block": "friend", "foe": "foe", "aim": "foe", "both": "step", "move": "step", "new": "new", "scrap": "scrap"}
		for c in entry.map.get("cells", {}):
			var kind: String = kinds[entry.map.cells[c]]
			var there := state.unit_at(u.pos + c)
			if kind == "new" and not state.is_free(u.pos + c) or kind == "foe" and there != null and (there.side == u.side or there.is_bare_king()):
				continue
			found[kind].append(u.pos + c)
		for c in entry.map.get("also", []):
			found.foe.append(u.pos + c)
		var touched := SkillRules.touched(state, u, entry.skill.get("id", ""))
		if not touched[0].is_empty():
			found.foe = touched[0]
		found.friend += touched[1]
	for kind in found:
		board.mark(kind, found[kind].filter(func(c): return board.squares.has(c)))

## Outlines where a big piece would stand after a move to the square pointed at, and where an
## ability or a card would put the pieces it moves. `then` is the match after it.
func _show_landing(c: Vector2i, then: GameState) -> void:
	var u: UnitState = state.units.get(selected)
	var a: Dictionary = _choices.get(c, {})
	var cells: Array = []
	if u != null and a.get("t", "") == "move" and MoveFunctions.strikes_with_body(u):
		cells = u.offsets.map(func(o): return a.to + o)
	elif then != null and a.t != "move":
		for id in then.units:
			if state.units.has(id) and then.cells_of(then.units[id]) != state.cells_of(state.units[id]):
				cells.append_array(then.cells_of(then.units[id]))
	if cells != board.marked("hover"):
		board.mark("hover", cells)

## The square meant by a point on the screen. Tall pieces hide squares behind them, so
## a square that can be chosen wins over one that cannot.
func cell_under(at: Vector2) -> Vector2i:
	var from := camera.camera.project_ray_origin(at)
	var way := camera.camera.project_ray_normal(at)
	var floor_cell := Vector2i(999, 999)
	if way.y < -0.001:
		floor_cell = Board.cell_at(from + way * ((2.0 - from.y) / way.y))
	var nearest := INF
	var body_cell := Vector2i(999, 999)
	for p: ChessPiece in pieces.values():
		var hit: Variant = p.touched_by(from, way)
		if hit != null and from.distance_to(hit) < nearest:
			nearest = from.distance_to(hit)
			body_cell = p.cell_near(hit)
	if body_cell == Vector2i(999, 999):
		return floor_cell
	if _choices.has(floor_cell) and not _choices.has(body_cell):
		return floor_cell
	return body_cell
