class_name MatchMonitor
extends Node3D

signal settled
signal reported(report: Dictionary, over: bool)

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
var pieces: Dictionary = {}
var viewer := 0
var selected := 0
var tool := {}
var busy := false

var online: Connection
var cause := ""
var _asked := false
var _missing := false
var turn_time: int:
	get: return online.time if online != null else Session.turn_time

var entrance := Entrance.new()
var history: Array = []

var _choices: Dictionary = {}
var _thread: Thread
var _hover_cell := Vector2i(999, 999)
var _mouse := Vector2(-1, -1)
var _lunged := 0
var _volley := {}
var _seconds := 0.0
var opened: Array = []
var _counted := false
var _mood := Mood.new()
var _salt := randi() % 100000
var _rewind := Rewind.new()
var _log: MatchLog
var _told := false

@onready var board: Board = $Board
@onready var camera: CameraPivot = $CameraPivot
@onready var effects: Effects = $Effects
@onready var ui: GameUI = $UI
@onready var _pieces_node: Node3D = $Pieces
@onready var _hover: Node3D = $Hover

func _ready() -> void:
	ui.setup(self)
	camera.clicked.connect(cancel)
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
		var fresh := GameState.new_match(Session.factions, Session.styles, match_seed)
		_begin_log(fresh, match_seed)
		load_state(fresh)
	if not Session.instant:
		Models.prepare(state.players.map(func(p): return p.faction))
	Sound.side(state.players[state.turn].faction, "turn")
	_next_step()

func _exit_tree() -> void:
	_tell_log(true)
	if _thread != null and _thread.is_started():
		_thread.wait_to_finish()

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
	camera.begin(viewer)
	board.show_names(viewer)
	_sync()
	_add_landmarks()
	_rewind = Rewind.new()
	_mark_turn()
	cancel()

func is_computer(side: int) -> bool:
	return online == null and Session.computer[side]

func is_away(side: int) -> bool:
	return side != online.side if online != null else Session.computer[side]

func against_computer() -> bool:
	return is_computer(0) != is_computer(1)

func threats() -> Array:
	var over := state.winner != -1 or state.is_draw
	return [] if over or busy or is_away(state.turn) else state.king_danger(state.turn)

func may_act() -> bool:
	return not busy and state.winner == -1 and not state.is_draw and not is_away(state.turn) and not ui.curtain_is_up() and not (online != null and online.lost)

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

func _needs_no_choice(card: String, options: Array) -> bool:
	var target: String = GameData.cards[card].target
	return target in UNTARGETED or target == "section" and options.size() == 1

func plays_at_once() -> bool:
	return tool.has("card") and _needs_no_choice(tool.card, CardRules.options(state, tool.card))

func pick_section(section: String) -> void:
	if may_act() and tool.has("card"):
		do({"t": "card", "card": tool.card, "to": Vector2i.ZERO, "section": section})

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

func _explain(u: UnitState) -> bool:
	if u == null or not may_act() or tool.is_empty():
		return false
	var why := CardRules.why_not_on(state, tool.card, u) if tool.has("card") else SkillRules.why_not_on(state, state.units[selected], tool.skill, u)
	if why == "":
		return false
	ui.toast(why)
	return true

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
		for c in _choices.keys():
			var t := state.unit_at(c)
			if t != null:
				for part in state.cells_of(t):
					if not _choices.has(part):
						_choices[part] = _choices[c]
		board.mark(kind, _choices.keys())
		if kind == "card" and GameData.cards[tool.card].has("reach"):
			board.mark("range", _range_of(tool.card))
	elif may_act() and u != null and state.can_move(u):
		var o := MoveFunctions.options(state, u)
		var walks := MoveFunctions.by_square(state, u, o.moves)
		var strikes := MoveFunctions.by_square(state, u, o.attacks, true)
		for list in [walks, strikes]:
			for c in list:
				_choices[c] = {"t": "move", "id": u.id, "to": list[c]}
		for c in strikes:
			for part in state.cells_of(state.unit_at(c)) if state.unit_at(c) != null else []:
				if not _choices.has(part):
					_choices[part] = _choices[c]
		board.mark("move", walks.keys())
		board.mark("attack", _choices.keys().filter(func(c): return not walks.has(c)))
	var danger: Array = []
	for t in threats():
		danger += state.cells_of(t)
	board.mark("threat", danger)
	ui.refresh()
	show_area({})
	if board.squares.has(_hover_cell):
		point_at_square(_hover_cell)

func aims() -> Dictionary:
	var out := {}
	for c in _choices:
		var u := state.unit_at(c)
		if u != null and u.side != state.turn:
			out[u.id] = "Ability" if tool.has("skill") else GameData.cards[tool.card].type if tool.has("card") else "Attack"
	return out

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

func time_left() -> float:
	return clampf(_seconds / turn_time, 0.0, 1.0) if turn_time > 0 else -1.0

func tick(delta: float) -> void:
	if turn_time <= 0:
		return
	if online != null and is_away(state.turn) and not busy and state.winner == -1 and not state.is_draw:
		_seconds -= delta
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
	_log.before(state, a)
	if not state.apply(a):
		return false
	if not is_away(by):
		_rewind.note(a)
	var list := state.events.duplicate()
	state.events.clear()
	_log.after(state, a, list)
	if state.winner == -1 and not state.is_draw:
		if a.t == "end":
			_tell_log(false)
		else:
			Reports.save(_log.report(state, "left"))
	await _play_back(a, about, list)
	return true

func _about(a: Dictionary) -> Dictionary:
	var out := {"entry": {}, "names": Chronicle.names(state, state.turn), "actor": a.get("id", 0)}
	if a.t != "end" and (not a.has("id") or state.units.has(a.id)):
		out.entry = Chronicle.entry(state, a)
	if a.t == "card" and a.card in ["haste", "overdrive"]:
		out.actor = state.unit_at(a.to).id
	return out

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
	if not entry.is_empty():
		entry.more = Chronicle.results(list, about.names, state)
	_sync()
	busy = false
	if a.t == "end":
		_mark_turn()
	if a.t != "end" and state.units.has(actor) and may_act() and state.can_move(state.units[actor]):
		selected = actor
	_show_choices()
	settled.emit()
	_next_step()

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
		"start", "refused":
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

func trouble() -> String:
	if online == null or state.winner != -1 or state.is_draw:
		return ""
	if online.lost:
		return "Connection lost. Trying to get back into the match."
	return "The enemy has lost the connection. If they do not come back soon, you win." if _missing else ""

func _mark_turn() -> void:
	if against_computer() and not is_away(state.turn) and state.winner == -1 and not state.is_draw:
		_rewind.turn_begins(state, history, _log.moves.size() if _log != null else 0)

func can_undo() -> bool:
	var over := state.winner != -1 or state.is_draw
	var mine := not is_away(state.turn) if not over else state.winner == -1 or is_away(state.winner)
	return against_computer() and mine and not busy and _rewind.is_open()

func undo_text() -> String:
	return _rewind.text(is_away(state.turn) or state.winner != -1 or state.is_draw)

func undo() -> void:
	if not can_undo():
		return
	tool = {}
	selected = 0
	var land := state.tiles
	var then := _rewind.back()
	state = then.state
	history = then.history
	_log.back_to(then.moves)
	_told = false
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

func _add_landmarks() -> void:
	for side in 2:
		for section in state.players[side].sections:
			board.add_landmarks(state.players[side].faction, GameState.section_cells(side, section))

func _tell_land(events: Array) -> void:
	var ill := {}
	for e in events:
		if e.e == "convert":
			return
		if e.e == "infect" and state.units.has(e.id) and state.units[e.id].side == viewer:
			ill[e.id] = true
	if state.turn != viewer and not ill.is_empty():
		ui.toast("Eldritch land infects %d of your pieces." % ill.size())

func _begin_log(s: GameState, match_seed: int) -> void:
	_log = MatchLog.new(s, {
		"game": ProjectSettings.get_setting("application/config/version", ""), "rules": Wire.version(),
		"build": "editor" if OS.has_feature("editor") else "offline" if Connection.address() == "" else "full",
		"mode": "pve" if against_computer() else "local", "level": ComputerPlayer.LEVELS[Session.level] if against_computer() else "",
		"turn_time": Session.turn_time, "seed": match_seed,
		"by": [0, 1].map(func(side): return "computer" if is_computer(side) else "person"),
	})

func _tell_log(over: bool) -> void:
	if _log == null or _told or _log.moves.is_empty():
		return
	_told = over
	var report := _log.report(state, "" if state.winner != -1 or state.is_draw else "left")
	reported.emit(report, over)
	Reports.hold(report)
	if over:
		Reports.finish()

func _next_step() -> void:
	if state.winner != -1 or state.is_draw:
		_tell_log(true)
		if not _counted:
			_counted = true
			if cause == "":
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

func _wait(seconds: float) -> void:
	if Session.instant:
		return
	var t := create_tween()
	t.tween_interval(seconds / Session.speed)
	await t.finished

func _set_music() -> void:
	var name: String = Dress.SETS[state.players[viewer].faction].key
	if state.winner != -1 or state.is_draw:
		Sound.want({name + "_calm": 0.35})
	else:
		Sound.want({name + "_calm": 1.0, name + "_battle": _mood.battle(), "danger": 1.0 if state.king_threatened(viewer) else 0.0})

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
	return state.can_move(u) or SkillRules.ids(u).any(func(id): return SkillRules.why_not(state, u, id) == "")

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
				_rebuild(e.id)
		"evolve":
			await _show_change(e.id, Color("53f0ff"))
		"egg":
			await _show_entrance(e.id, Color("ff8a2b"))
		"hatch":
			var mine: bool = p.info.side == viewer
			ui.toast("%s egg has hatched. %s" % ["Your" if mine else "The enemy", "The King is an Elder Dragon now, with 4 scales." if e.form == "dragon" else "The King has 2 scales, and all %s heroes +1 HP, attack damage and ability power." % ("your" if mine else "enemy")])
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
			ui.toast("Research: all %s heroes now have %s." % ["your" if e.side == viewer else "enemy", ["", "+1 HP (not a King)", "+1 ability power", "+1 attack damage"][e.tier]])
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

func _input(event: InputEvent) -> void:
	if event is InputEventMouse:
		_mouse = event.position

func pointer() -> Vector2:
	return _mouse

func pointed_cell() -> Vector2i:
	return _hover_cell

func _unhandled_input(event: InputEvent) -> void:
	if ui.is_blocking():
		return
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			var c := cell_under(event.position)
			if board.squares.has(c):
				click_cell(c)
			else:
				camera.grab(MOUSE_BUTTON_LEFT)
	elif event.is_action_pressed("end_turn"):
		end_turn()
	elif event.is_action_pressed("undo"):
		undo()

func _process(delta: float) -> void:
	Models.poll()
	camera.asleep = ui.is_blocking()
	if not Session.instant:
		tick(delta)
		listen()
	var c := Vector2i(999, 999)
	if get_viewport().gui_get_hovered_control() == null and not ui.is_blocking() and not camera.is_dragging():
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

func show_area(entry: Dictionary) -> void:
	var found := {"reach": [], "step": [], "friend": [], "foe": [], "new": [], "scrap": []}
	var u: UnitState = state.units.get(ui.panel.data.get("id", 0))
	var chosen: UnitState = state.units.get(selected)
	if entry.is_empty() and chosen != null and chosen.side != viewer:
		u = chosen
		entry = {"title": "Moves"}
	if u != null and entry.get("title", "") == "Moves":
		var o := MoveFunctions.options(state, u)
		found["step" if u.side == viewer else "reach"] = MoveFunctions.by_square(state, u, o.moves).keys()
		found.foe = MoveFunctions.by_square(state, u, o.attacks, true).keys()
	elif u != null and not entry.is_empty() and (tool.get("skill", "") == "" or entry.skill.get("id", "") != tool.skill):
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
