class_name MatchLog
extends RefCounted

const FORMAT := 1
const COLORS := ["White", "Black"]

var moves: Array = []
var undone := 0
var _about := {}
var _since := Time.get_ticks_msec()
var _names := {}
var _next := {}

func _init(s: GameState, about: Dictionary) -> void:
	_about = about.duplicate()
	var by: Array = about.get("by", ["person", "person"])
	_about.erase("by")
	_about.merge({"format": FORMAT, "id": Crypto.new().generate_random_bytes(16).hex_encode(), "started": int(Time.get_unix_time_from_system())})
	_about.sides = [0, 1].map(func(i): return {"color": COLORS[i], "faction": s.players[i].faction, "deck": s.players[i].style, "by": by[i]})

static func square(c: Vector2i) -> String:
	return String.chr(97 + c.x) + str(c.y + 1) if c.x >= 0 and c.x < 8 and c.y >= 0 and c.y < 8 else "%d,%d" % [c.x + 1, c.y + 1]

static func action(from: Dictionary) -> Dictionary:
	var a := {"t": from.t}
	if from.has("id"):
		a.id = int(from.id)
	if from.has("to"):
		a.to = Vector2i(int(from.to[0]), int(from.to[1]))
	for what in ["skill", "card", "section"]:
		if from.has(what):
			a[what] = from[what]
	return a

func before(s: GameState, a: Dictionary) -> void:
	_names = {}
	for id in s.units:
		_names[id] = _called(s.units[id])
	_next = {"turn": s.turn_number, "side": COLORS[s.turn], "kind": a.t, "text": "", "results": [], "do": _written(a)}
	match a.t:
		"end":
			_next.text = "ends the turn"
		"move", "skill":
			if not s.units.has(a.id):
				return
			var u: UnitState = s.units[a.id]
			_next.merge({"piece": u.plain_name(), "from": square(u.pos), "to": square(a.to)})
			var who := "%s %s" % [_next.piece, _next.from]
			if a.t == "skill":
				_next.kind = "ability"
				_next.ability = GameData.skills[a.skill].name
				_next.text = "%s uses %s" % [who, _next.ability]
				if a.to != u.pos:
					_next.text += " on " + _next.to
				return
			var victims := MoveFunctions.victims(s, u, a.to)
			if victims.is_empty():
				_next.text = "%s to %s" % [who, _next.to]
			else:
				_next.kind = "attack"
				_next.text = "%s attacks %s" % [who, ", ".join(victims.map(_called))]
		"card":
			var d: Dictionary = GameData.cards[a.card]
			_next.card = d.name
			_next.text = d.name
			if d.target in ["none", "dead_host"]:
				return
			if d.target == "section":
				_next.text += " (%s)" % a.get("section", "")
				return
			_next.to = square(a.to)
			var u := s.unit_at(a.to)
			_next.text += " on %s" % (_next.to if u == null else "%s %s" % [u.plain_name(), _next.to] if u.side == s.turn else _called(u))

func after(s: GameState, _a: Dictionary, events: Array) -> void:
	_next.results = _results(s, events)
	moves.append(_next)

func back_to(count: int) -> void:
	moves = moves.slice(0, count)
	undone += 1

func report(s: GameState, how := "") -> Dictionary:
	var over := s.winner != -1 or s.is_draw
	if over and how == "":
		how = "draw" if s.is_draw else "King captured"
	return _about.merged({
		"seconds": (Time.get_ticks_msec() - _since) / 1000,
		"result": {"finished": over, "winner": "draw" if s.is_draw else COLORS[s.winner] if over else "", "how": how},
		"turns": s.turn_number, "undos": undone, "moves": moves.duplicate(),
		"pieces": {"White": pieces(s, 0), "Black": pieces(s, 1)},
	})

static func pieces(s: GameState, side: int) -> Array:
	var out: Array = []
	for id in s.units:
		var u: UnitState = s.units[id]
		if u.side == side:
			out.append({"piece": u.plain_name(), "name": u.title(), "at": square(u.pos), "squares": u.offsets.map(func(o): return square(u.pos + o)), "hp": u.hp, "max_hp": u.max_hp,
				"shield": u.shield, "scales": u.armor, "infection": u.infection, "items": (u.items + u.slots).map(func(c): return GameData.cards[c].name)})
	return out

static func _called(u: UnitState) -> String:
	return "%s %s %s" % [COLORS[u.side], u.plain_name().trim_prefix("The "), square(u.pos)]

static func _written(a: Dictionary) -> Dictionary:
	var out := a.duplicate()
	if a.has("to"):
		out.to = [a.to.x, a.to.y]
	return out

func _results(s: GameState, events: Array) -> Array:
	var out: Array = []
	var hurt := {}
	for e in events:
		var id: int = e.get("id", 0)
		var now: String = s.units[id].plain_name() if s.units.has(id) else ""
		var who: String = _names.get(id, "%s %s" % [COLORS[s.units[id].side], now] if now != "" else "")
		match e.e:
			"damage": hurt[id] = hurt.get(id, 0) + e.n
			"death":
				hurt.erase(id)
				out.append("%s dies" % who)
			"convert": out.append("%s changes sides" % who)
			"transform", "promote", "egg", "hatch", "assemble": out.append("%s becomes %s" % [who, now])
			"evolve": out.append("%s evolves" % who)
			"heal": out.append("%s +%d HP" % [who, e.n])
			"blocked": out.append("%s: shield takes %d" % [who, e.n])
			"infect": out.append("%s infected %d" % [who, e.n])
			"stun": out.append("%s is stunned" % who)
			"guard": out.append("%s takes the hit" % who)
			"trap": out.append("Trap: %s" % GameData.cards[e.card].name)
			"part_lost": out.append("%s loses its %s part" % [who, e.role])
			"disassemble": out.append("%s climbs out" % who)
			"spawn": out.append("New: %s" % who)
			"scrap_taken": out.append("%s collects %d Scrap" % [who, e.n])
	for id in hurt:
		out.append("%s -%d HP" % [_names.get(id, "Somebody"), hurt[id]])
	return out
