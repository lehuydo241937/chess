## Read-only game data: heroes, abilities, cards and decks, loaded once from JSON.
class_name GameData
extends RefCounted

const FACTIONS := ["Iron Sovereignty", "Eldritch Pact", "Dragon Soul", "Aether-Mech"]
const ROLES := ["Supporter", "Archer", "Fighter", "Tanker"]

static var pieces: Dictionary = _load("res://scripts/piece_config.json")
static var skills: Dictionary = _load("res://data/skills.json")
static var _cards_file: Dictionary = _load("res://data/cards.json")
static var cards: Dictionary = _cards_file.cards
static var decks: Dictionary = _cards_file.decks
static var rite_cost: Dictionary = _cards_file.rite_cost

static func _load(path: String) -> Dictionary:
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	assert(data is Dictionary, "Broken data file: " + path)
	return data

## Squares a hero stands on, from its anchor: "occupy" in piece_config.json, written as
## [sideways, forward] for White and turned around for Black.
static var _shapes: Dictionary = _load_shapes()
const DRAGON := [[0, 0], [1, 0], [0, -1], [1, -1]]

static func _turned(occupy: Array, side: int) -> Array:
	var f := 1 if side == 0 else -1
	return occupy.map(func(o): return Vector2i(int(o[0]) * f, int(o[1]) * f))

static func _load_shapes() -> Dictionary:
	var out := {"dragon": [_turned(DRAGON, 0), _turned(DRAGON, 1)]}
	for faction in FACTIONS:
		for base in pieces[faction]:
			for role in pieces[faction][base]:
				var occupy: Array = pieces[faction][base][role].get("occupy", [[0, 0]])
				out[faction + base + role] = [_turned(occupy, 0), _turned(occupy, 1)]
	return out

static func shape(faction: String, base: String, role: String, side: int) -> Array:
	return _shapes[faction + base + role][side]

static func dragon_shape(side: int) -> Array:
	return _shapes.dragon[side]

## Width by depth, so "1x2" is long and "2x1" is wide; empty for a single square.
static func size_text(offsets: Array) -> String:
	if offsets.size() < 2:
		return ""
	var box := Rect2i(offsets[0], Vector2i.ONE)
	for o in offsets:
		box = box.merge(Rect2i(o, Vector2i.ONE))
	return "%dx%d" % [box.size.x, box.size.y]

## The size as players read it. How the squares lie is shown on the board and the small maps.
static func squares_text(offsets: Array) -> String:
	return "%d squares" % offsets.size() if offsets.size() > 1 else ""

## Squares wide x squares deep, for a body that is a full rectangle of up to 2x2.
static func size_name(offsets: Array) -> String:
	var box := Rect2i(offsets[0], Vector2i.ONE)
	for c: Vector2i in offsets:
		box = box.merge(Rect2i(c, Vector2i.ONE))
	return "%dx%d" % [box.size.x, box.size.y] if box.get_area() == offsets.size() and box.size.x < 3 and box.size.y < 3 else ""

static func hero(faction: String, base: String, role: String) -> Dictionary:
	return pieces[faction][base][role]

## What a card says. Rites and land say what they do for this faction.
static func card_text(card: String, faction: String) -> String:
	return cards[card].get("texts", {}).get(faction, cards[card].text)

static func styles(faction: String) -> Array:
	return decks[faction].keys()

static func deck_list(faction: String, style: String) -> Array:
	var out: Array = []
	var list: Dictionary = decks[faction][style].cards
	for card in list:
		for i in int(list[card]):
			out.append(card)
	return out
