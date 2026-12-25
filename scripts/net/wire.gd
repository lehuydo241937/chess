## What goes over the network: a match as one player may know it, in plain data, and back.
## The server and the game both use this file, so they always speak the same language.
class_name Wire
extends RefCounted

## Goes up when the messages or the rules in the scripts change. Changes in the data files are noticed by themselves.
const PROTOCOL := 1
const FILES := ["res://data/cards.json", "res://data/skills.json", "res://scripts/piece_config.json"]
const LARGEST := 4 << 20  ## bytes: no message unpacks to more than this

static var _version := ""

## The same on both ends if they play by the same rules.
static func version() -> String:
	if _version == "":
		var all := str(PROTOCOL)
		for f in FILES:
			all += FileAccess.get_file_as_string(f).replace("\r", "")
		_version = all.sha256_text().left(12)
	return _version

# --- Bytes ---------------------------------------------------------------

## From the server, which has much to tell.
static func pack(m: Dictionary) -> PackedByteArray:
	return var_to_bytes(m).compress(FileAccess.COMPRESSION_DEFLATE)

static func unpack(bytes: PackedByteArray) -> Dictionary:
	return read(bytes.decompress_dynamic(LARGEST, FileAccess.COMPRESSION_DEFLATE)) if not bytes.is_empty() else {}

## Plain bytes, as the players send them. Nonsense gives {}.
static func read(bytes: PackedByteArray) -> Dictionary:
	if bytes.size() < 8 or bytes.decode_u32(0) & 0xff != TYPE_DICTIONARY:
		return {}
	var m = bytes_to_var(bytes)
	return m if m is Dictionary else {}

# --- A match -------------------------------------------------------------

## The match as `side` may know it. Of the enemy's cards and traps only the number is told,
## and nothing about what comes next: not the dice, not the order of their own deck.
static func view(s: GameState, side: int) -> Dictionary:
	var units := {}
	var hidden := 0
	for id in s.units:
		var u := _plain(s.units[id])
		if u.side != side:
			hidden += u.slots.size() + u.parts.filter(func(p): return p.trap != "").size()
			u.slots = u.slots.filter(func(c): return GameData.cards[c].type != "Trap")
			hidden -= u.slots.size()
			u.parts = u.parts.map(func(p): return {"role": p.role, "hp": p.hp, "max": p.max, "trap": ""})
		units[id] = u
	var players: Array = s.players.map(func(p): return _plain(p))
	players[side].deck = players[side].deck.duplicate()
	players[side].deck.sort()
	var foe: Dictionary = players[1 - side]
	foe.hidden_traps = hidden
	for pile in ["hand", "deck", "discard"]:
		foe[pile] = foe[pile].map(func(_card): return "")
	return {"units": units, "players": players, "tiles": s.tiles, "scrap": s.scrap, "en_passant": s.en_passant, "turn": s.turn,
		"turn_number": s.turn_number, "winner": s.winner, "is_draw": s.is_draw, "next_id": s.next_id}

static func open(d: Dictionary) -> GameState:
	var s := GameState.new()
	for id in d.units:
		s.units[id] = _filled(UnitState.new(), d.units[id])
	s.players = [_filled(PlayerState.new(), d.players[0]), _filled(PlayerState.new(), d.players[1])]
	for what in ["tiles", "scrap", "en_passant", "turn", "turn_number", "winner", "is_draw", "next_id"]:
		s.set(what, d[what])
	s.rebuild_grid()
	return s

static func _plain(o: Object) -> Dictionary:
	var out := {}
	for p in o.get_property_list():
		if p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
			out[p.name] = o.get(p.name)
	return out

static func _filled(o: Object, d: Dictionary) -> Object:
	for what in d:
		o.set(what, d[what])
	return o

# --- What has happened ---------------------------------------------------

static func _is_secret(card: String) -> bool:
	return GameData.cards[card].type == "Trap"

## The events as `side` may see them. A card without a name lies face down.
static func told(events: Array, side: int) -> Array:
	var out: Array = []
	for e in events:
		match e.e:
			"draw", "burn":
				if e.side != side:
					continue
			"card":
				if e.side != side and _is_secret(e.card):
					# What follows it is only the trap that is set, and where.
					return out + [{"e": "card", "side": e.side, "card": "", "id": 0, "to": Vector2i.ZERO}]
		out.append(e)
	return out

## An action of `by` as `side` may see it.
static func told_action(a: Dictionary, by: int, side: int) -> Dictionary:
	if a.t == "card" and by != side and _is_secret(a.card):
		return {"t": "card", "card": "", "to": Vector2i.ZERO, "section": ""}
	return a

## An action that came over the network, with nothing in it but what belongs there; {} if it
## is none. Whether it is allowed is for the rules to say.
static func clean(a: Variant) -> Dictionary:
	if not a is Dictionary or not a.get("t") is String:
		return {}
	if a.t == "end":
		return {"t": "end"}
	if not a.get("to") is Vector2i:
		return {}
	match a.t:
		"move":
			if a.get("id") is int:
				return {"t": "move", "id": a.id, "to": a.to}
		"skill":
			if a.get("id") is int and a.get("skill") is String and GameData.skills.has(a.skill):
				return {"t": "skill", "id": a.id, "skill": a.skill, "to": a.to}
		"card":
			if a.get("card") is String and GameData.cards.has(a.card) and a.get("section", "") is String:
				return {"t": "card", "card": a.card, "to": a.to, "section": a.get("section", "")}
	return {}
