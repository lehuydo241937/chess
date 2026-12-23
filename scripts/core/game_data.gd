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

static func hero(faction: String, base: String, role: String) -> Dictionary:
	return pieces[faction][base][role]

static func styles(faction: String) -> Array:
	return decks[faction].keys()

static func deck_list(faction: String, style: String) -> Array:
	var out: Array = []
	var list: Dictionary = decks[faction][style].cards
	for card in list:
		for i in int(list[card]):
			out.append(card)
	return out
