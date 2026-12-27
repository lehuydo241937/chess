## One piece as pure data. Arrays and dictionaries in here are never changed in
## place, only replaced, so copy() can share them between game states.
class_name UnitState
extends RefCounted

var id := 0
var side := 0
var base := "Pawn"
## normal, hero, thrall, helling, husk, egg, dragon, dragoneye, megamech
var form := "normal"
var faction := ""
var role := ""
var pos := Vector2i.ZERO
var offsets: Array = [Vector2i.ZERO]

var hp := 1
var max_hp := 1
## Dragon scales or egg shell on top of the King's single HP.
var armor := 0
var shield := 0
var next_bonus := 0
var infection := 0
var stunned := 0

var has_moved := false
var acted := false
## Moves or attacks it may still make this turn after its own one.
var extra := 0
## How many of the moves it can still make this turn cost no action, because a card gave them.
var free_moves := 0
## Came into play or changed sides this turn, and so has to wait for the next one.
var fresh := false
var guard_ready := true
var charge_used := false
var cooldowns: Dictionary = {}

var items: Array = []
var slots: Array = []
## Ids of enemies that damaged this piece ("assistants" for the Virus).
var hitters: Array = []

var scrap := 0
var evolved := false
var lives := 0
var timer := 0
var egg_kind := ""
## MegaMech body: [{role, hp, max, trap}]
var parts: Array = []
## Roles of the parts it has lost and could get back.
var lost: Array = []
## Items, runes and traps the King keeps until he climbs out of the MegaMech.
var stowed: Array = []

func copy() -> UnitState:
	var u := UnitState.new()
	u.id = id
	u.side = side
	u.base = base
	u.form = form
	u.faction = faction
	u.role = role
	u.pos = pos
	u.offsets = offsets
	u.hp = hp
	u.max_hp = max_hp
	u.armor = armor
	u.shield = shield
	u.next_bonus = next_bonus
	u.infection = infection
	u.stunned = stunned
	u.has_moved = has_moved
	u.acted = acted
	u.extra = extra
	u.free_moves = free_moves
	u.fresh = fresh
	u.guard_ready = guard_ready
	u.charge_used = charge_used
	u.cooldowns = cooldowns
	u.items = items
	u.slots = slots
	u.hitters = hitters
	u.scrap = scrap
	u.evolved = evolved
	u.lives = lives
	u.timer = timer
	u.egg_kind = egg_kind
	u.parts = parts
	u.lost = lost
	u.stowed = stowed
	return u

func is_king() -> bool:
	return base == "King"

func is_token() -> bool:
	return form == "helling" or form == "husk"

## Has the bigger item and trap capacity of a hero.
func is_heroic() -> bool:
	return form == "hero" or form == "dragon" or form == "dragoneye"

## A King with nothing left on top of its 1 HP: only an attack may touch it.
func is_bare_king() -> bool:
	return base == "King" and armor <= 0 and parts.is_empty()

## Infection does something to it: it may change sides, or it has scales to lose.
func can_be_infected() -> bool:
	return armor > 0 or not (base == "King" or is_token() or form == "thrall")

func config() -> Dictionary:
	return GameData.hero(faction, base, role) if form == "hero" else {}

## What it is in the words of chess, as it is called in messages: "Rook Archer".
func plain_name() -> String:
	return "%s %s" % [base, role] if form == "hero" else title()

func title() -> String:
	match form:
		"hero": return config().name
		"thrall": return "Thrall " + base
		"helling": return "Helling" if offsets.size() == 1 else "Helling Flock"
		"husk": return "Husk"
		"egg": return "Dragon Egg"
		"dragon": return "Elder Dragon"
		"dragoneye": return "The Dragon-Eyed"
		"megamech": return "MegaMech"
	return base
