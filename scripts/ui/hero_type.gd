## What kind of hero a piece becomes, for players who do not know the names yet. The medal tells
## its class at a glance: support, range, melee or tank. Two words and a line tell the rest.
class_name HeroType
extends RefCounted

const TYPES := {
	"healer": {"name": "Healer", "text": "Heals other pieces."},
	"caster": {"name": "Spell caster", "text": "Blesses a piece with a shield and a stronger attack."},
	"collector": {"name": "Scrap collector", "text": "Turns Scrap into mana."},
	"scholar": {"name": "Scholar", "text": "Researches or makes a card instead of moving."},
	"spawner": {"name": "Helling spawner", "text": "Spawns Hellings."},
	"gunner": {"name": "Rail-gunner", "text": "Shoots two enemies in one line."},
	"spore": {"name": "Spore shooter", "text": "Shoots, and infects enemies that stand together."},
	"flame": {"name": "Fire shooter", "text": "Shoots, and burns every enemy in a line."},
	"rocket": {"name": "Missile launcher", "text": "Shoots, and fires missiles at the nearest enemies."},
	"striker": {"name": "Melee striker", "text": "Can move or attack twice in a turn."},
	"devourer": {"name": "Melee devourer", "text": "Bites and infects an enemy, and heals itself."},
	"slasher": {"name": "Melee sweeper", "text": "Hits all enemies next to it at once."},
	"charger": {"name": "Melee charger", "text": "Flies at an enemy from a distance."},
	"guard": {"name": "Shield guard", "text": "Protects your pieces next to it."},
	"roarer": {"name": "Pushing guard", "text": "Pushes enemies next to it away."},
	"magnet": {"name": "Pulling guard", "text": "Pulls an enemy close."},
	"husker": {"name": "Husk spawner", "text": "Spawns Husks."},
	"tower": {"name": "Spawning tower", "text": "A building. Spawns Hellings."},
	"wall": {"name": "Living wall", "text": "A building. Hits enemies next to it and spawns Husks."},
}
const MEDAL := {"Supporter": "support", "Archer": "range", "Fighter": "melee", "Tanker": "tank"}
## In the order of GameData.ROLES: Supporter, Archer, Fighter, Tanker.
const OF := {
	"Iron Sovereignty": ["healer", "gunner", "striker", "guard"],
	"Eldritch Pact": ["tower", "spore", "devourer", "wall"],
	"Dragon Soul": ["caster", "flame", "slasher", "roarer"],
	"Aether-Mech": ["collector", "rocket", "charger", "magnet"],
}

## The Eldritch King does not take root like his pieces do.
const WALKS := {"tower": "spawner", "wall": "husker"}

## One type, or two for the Bishops of the Iron Sovereignty.
static func of(faction: String, base: String, role: String) -> Array:
	var type: String = OF[faction][GameData.ROLES.find(role)]
	var out := [WALKS.get(type, type) if base == "King" else type]
	if faction == "Iron Sovereignty" and base == "Bishop":
		out.append("scholar")
	return out

static func art(role: String) -> String:
	return Dress.DIR + "type/%s.png" % MEDAL[role]

static func names(types: Array) -> String:
	return ", ".join(types.map(func(t): return TYPES[t].name))

static func texts(types: Array) -> String:
	return " ".join(types.map(func(t): return TYPES[t].text))
