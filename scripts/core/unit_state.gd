class_name UnitState
extends RefCounted

var id := 0
var side := 0
var base := "Pawn"
var form := "normal"
var faction := ""
var role := ""
var pos := Vector2i.ZERO
var offsets: Array = [Vector2i.ZERO]

var hp := 1
var max_hp := 1
var armor := 0
var shield := 0
var next_bonus := 0
var infection := 0
var stunned := 0

var has_moved := false
var acted := false
var extra := 0
var free_moves := 0
var fresh := false
var guard_ready := true
var charge_used := false
var cooldowns: Dictionary = {}

var items: Array = []
var slots: Array = []
var hitters: Array = []

var scrap := 0
var evolved := false
var lives := 0
var timer := 0
var egg_kind := ""
var parts: Array = []
var lost: Array = []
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

func is_heroic() -> bool:
	return form == "hero" or form == "dragon" or form == "dragoneye"

func is_bare_king() -> bool:
	return base == "King" and armor <= 0 and parts.is_empty()

func can_be_infected() -> bool:
	return armor > 0 or not (base == "King" or is_token() or form == "thrall")

func config() -> Dictionary:
	return GameData.hero(faction, base, role) if form == "hero" else {}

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
