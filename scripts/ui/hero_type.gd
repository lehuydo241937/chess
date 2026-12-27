## What kind of hero a piece becomes, for players who do not know the names yet: a medal, two
## words and a line. The colour of the medal is its group: green helps, blue shoots, red fights
## at close range, amber protects, violet is a building.
class_name HeroType
extends RefCounted

const TYPES := {
	"healer": {"name": "Healer", "group": "support", "text": "Heals other pieces."},
	"caster": {"name": "Spell caster", "group": "support", "text": "Blesses a piece with a shield and a stronger attack."},
	"collector": {"name": "Scrap collector", "group": "support", "text": "Turns Scrap into mana."},
	"scholar": {"name": "Scholar", "group": "support", "text": "Researches or makes a card instead of moving."},
	"spawner": {"name": "Helling spawner", "group": "support", "text": "Spawns Hellings."},
	"gunner": {"name": "Rail-gunner", "group": "shooter", "text": "Shoots two enemies in one line."},
	"spore": {"name": "Spore shooter", "group": "shooter", "text": "Shoots, and infects enemies that stand together."},
	"flame": {"name": "Fire shooter", "group": "shooter", "text": "Shoots, and burns every enemy in a line."},
	"rocket": {"name": "Missile launcher", "group": "shooter", "text": "Shoots, and fires missiles at the nearest enemies."},
	"striker": {"name": "Melee striker", "group": "melee", "text": "Can move or attack twice in a turn."},
	"devourer": {"name": "Melee devourer", "group": "melee", "text": "Bites and infects an enemy, and heals itself."},
	"slasher": {"name": "Melee sweeper", "group": "melee", "text": "Hits all enemies next to it at once."},
	"charger": {"name": "Melee charger", "group": "melee", "text": "Flies at an enemy from a distance."},
	"guard": {"name": "Shield guard", "group": "guard", "text": "Protects your pieces next to it."},
	"roarer": {"name": "Pushing guard", "group": "guard", "text": "Pushes enemies next to it away."},
	"magnet": {"name": "Pulling guard", "group": "guard", "text": "Pulls an enemy close."},
	"husker": {"name": "Husk spawner", "group": "guard", "text": "Spawns Husks."},
	"tower": {"name": "Spawning tower", "group": "tower", "text": "A building. Spawns Hellings."},
	"wall": {"name": "Living wall", "group": "tower", "text": "A building. Hits enemies next to it and spawns Husks."},
}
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

static func art(type: String) -> String:
	return Dress.DIR + "type/%s.png" % type

static func names(types: Array) -> String:
	return ", ".join(types.map(func(t): return TYPES[t].name))

static func texts(types: Array) -> String:
	return " ".join(types.map(func(t): return TYPES[t].text))
