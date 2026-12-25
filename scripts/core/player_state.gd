class_name PlayerState
extends RefCounted

var faction := ""
var style := ""
var ap := 3
var mana := 0
var max_mana := 0
## Mana earned during the enemy turn, paid out when this player's turn starts.
var momentum := 0
var hand: Array = []
var deck: Array = []
var discard: Array = []
var research := 0
var tier := 0
var dragon_eye := false
var war_cry := false
## Virus hosts waiting to return: [{base, role, lives, turns}]
var respawns: Array = []
## Land this player shaped: {"home": level, "left": level, ...}
var sections: Dictionary = {}
## Traps of this player that whoever has this copy of the match only knows to exist, see Wire.
var hidden_traps := 0

func copy() -> PlayerState:
	var p := PlayerState.new()
	p.faction = faction
	p.style = style
	p.ap = ap
	p.mana = mana
	p.max_mana = max_mana
	p.momentum = momentum
	p.hand = hand
	p.deck = deck
	p.discard = discard
	p.research = research
	p.tier = tier
	p.dragon_eye = dragon_eye
	p.war_cry = war_cry
	p.respawns = respawns
	p.sections = sections
	p.hidden_traps = hidden_traps
	return p
