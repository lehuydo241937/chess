## The words of the game that mean something exact, each in a sentence or two. They are shown
## beside a card or a line of the piece panel that uses them. The help lists the common ones and
## the compendium those of a faction.
class_name Glossary
extends RefCounted

## {name, of: the faction it belongs to, if any, find: how the word looks in a text, text}
const WORDS := [
	{"name": "Attack", "find": "", "text": "A piece strikes with its own move or shot. Cards and abilities also deal damage, but they are not attacks."},
	{"name": "When attacked", "find": "When attacked", "text": "Only an attack by a piece sets it off, not a card or an ability. It works once. If the attacker dies from it, the attack does not happen."},
	{"name": "Next to", "find": "next to", "text": "The 8 squares around a piece, diagonals too."},
	{"name": "Line", "find": "lines?", "text": "Squares in a row, in any of the 8 directions."},
	{"name": "Shield", "find": "shield", "text": "Takes damage first. Adds up to 4. It is gone at the start of its owner's next turn."},
	{"name": "Scales", "of": "Dragon Soul", "find": "scales?", "text": "Armour of a dragon King. They take damage before he does, and they do not grow back."},
	{"name": "Bodyguard", "find": "Bodyguard", "text": "A Tanker takes the hit when a piece next to it is attacked, once per enemy turn. It also guards the King, but not another Tanker, and not against cards or abilities."},
	{"name": "Stunned", "find": "stunned", "text": "Cannot act on its next turn. A stunned Tanker does not guard."},
	{"name": "Ability power", "find": "ability power", "text": "The number in the text of an ability, such as damage, shield or infection. Research and Synthesize stay the same."},
	{"name": "Research", "of": "Iron Sovereignty", "find": "research", "text": "Makes all Iron heroes better at 3, 7 and 12 points: +1 HP, then +1 ability power, then +1 damage."},
	{"name": "Infection", "of": "Eldritch Pact", "find": "[Ii]nfect(s|ed|ion)?", "text": "Adds up and never heals. A plain piece changes sides at 3, a hero at 5, and is then a Thrall with 1 HP. Hellings, Husks, Thralls and Kings cannot be infected."},
	{"name": "Thrall", "of": "Eldritch Pact", "find": "Thralls?", "text": "A piece that has changed sides. It has 1 HP, goes 2 squares at most, and cannot become a hero or carry items. When it dies, nobody gets mana."},
	{"name": "Virus host", "of": "Eldritch Pact", "find": "Virus hosts?", "text": "An Eldritch Archer or Fighter, but not a King. Whoever kills it is infected by 2, whoever hurt it before by 1. It returns once, 2 turns later, so losing it that time gives no mana."},
	{"name": "Building", "of": "Eldritch Pact", "find": "buildings?", "text": "An Eldritch Supporter or Tanker, but not a King. It never moves, and no card can move it."},
	{"name": "Helling", "of": "Eldritch Pact", "find": "Hellings?", "text": "A small monster: 1 HP, 1 damage, one square in any direction. It can act the turn after it appears. Killing it gives no mana."},
	{"name": "Flock", "of": "Eldritch Pact", "find": "flocks?", "text": "Hellings that have merged. 1 HP for each, and 2 damage from 2 Hellings on, 3 from 4 on, 4 with 6."},
	{"name": "Husk", "of": "Eldritch Pact", "find": "Husks?", "text": "A walking body: 1 damage, one square in any direction. It can act the turn after it appears. Killing it gives no mana."},
	{"name": "Egg", "of": "Dragon Soul", "find": "egg", "text": "The King in a shell of 2 scales. He cannot move until he hatches. If he was a hero, he is one no longer."},
	{"name": "Scrap", "of": "Aether-Mech", "find": "Scrap", "text": "A dead piece leaves 1, a dead hero 2. Hellings, Husks and Thralls leave none. Aether heroes collect it by ending a move on it, and heal 1 HP. With 3 they evolve."},
	{"name": "Evolve", "of": "Aether-Mech", "find": "evolves?", "text": "+1 HP (not a King), +1 damage and +1 ability power, for good."},
	{"name": "MegaMech", "of": "Aether-Mech", "find": "MegaMech", "text": "The King inside 3 or 4 heroes, on 2x2 squares. Each hero is a part with its own HP and ability, and stands on one of the squares. A hit hurts the part on that square."},
]

static var _finders := {}

static func find(name: String) -> Dictionary:
	for w in WORDS:
		if w.name == name:
			return w
	return {}

## The words of one faction, or with "" those that all of them share.
static func words_of(faction: String) -> Array:
	return WORDS.filter(func(w): return w.get("of", "") == faction)

## The words that a text uses.
static func of_text(text: String) -> Array:
	return WORDS.filter(func(w): return w.find != "" and _finder(w).search(text) != null)

static func _finder(w: Dictionary) -> RegEx:
	if not _finders.has(w.name):
		_finders[w.name] = RegEx.create_from_string("\\b(%s)\\b" % w.find)
	return _finders[w.name]

## For a tooltip: every word with its sentence, in short lines because tooltips do not wrap.
static func tip(text: String) -> String:
	return "\n".join(of_text(text).map(func(w): return _wrapped("%s: %s" % [w.name, w.text])))

static func _wrapped(text: String, wide := 58) -> String:
	var lines: Array[String] = [""]
	for word in text.split(" "):
		if lines[-1].length() + word.length() + 1 > wide:
			lines.append("")
		lines[-1] += ("" if lines[-1] == "" else " ") + word
	return "\n".join(lines)
