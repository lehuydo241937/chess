## Replays matches written out by fast.cpp in the real game and compares every step: the
## legal actions, the judgement of the computer player and the whole state afterwards.
## With "think" it also asks the real computer player what it would have done (slow).
## godot --headless --path . -s tools/sim/check.gd -- <think 0/1> <trace file>...
extends SceneTree

func _initialize() -> void:
	ComputerPlayer.parallel = false
	var a := OS.get_cmdline_user_args()
	for path in a.slice(1):
		_check(path, a[0] == "1")
	quit()

func _check(path: String, think: bool) -> void:
	var file := FileAccess.open(path, FileAccess.READ)
	var head := file.get_line().split("\t")
	var s := GameState.new_match([head[0], head[1]], [head[2], head[3]], int(head[4]))
	s.recording = false
	var steps := 0
	var same := 0
	while not file.eof_reached():
		var w := file.get_line().split("\t")
		if w.size() < 4:
			continue
		steps += 1
		var list := ""
		for a in s.actions():
			list += _say(a) + ";"
		if list != w[2]:
			_wrong(path, steps, w[0], "actions", list, w[2])
			return
		var score := ComputerPlayer.score(s, s.turn)
		if absf(score - float(w[1])) > 0.00001:
			_wrong(path, steps, w[0], "score", str(score), w[1])
			return
		if think and _say(ComputerPlayer.choose(s, int(head[5]), int(head[4]) + 1)) == w[0]:
			same += 1
		if not s.apply(_read(w[0])):
			_wrong(path, steps, w[0], "refused", "", "")
			return
		var now := _show(s)
		if now != w[3]:
			_wrong(path, steps, w[0], "state", now, w[3])
			return
	print("SAME %s steps %d%s" % [path.get_file(), steps, " thought alike %d" % same if think else ""])

func _wrong(path: String, step: int, action: String, what: String, real: String, fast: String) -> void:
	print("DIFFERENT %s step %d after '%s': %s" % [path.get_file(), step, action, what])
	var x := real.split("|" if what == "state" else ";")
	var y := fast.split("|" if what == "state" else ";")
	var shown := 0
	for i in maxi(x.size(), y.size()):
		var p: String = x[i] if i < x.size() else "-"
		var q: String = y[i] if i < y.size() else "-"
		if p != q and shown < 4:
			shown += 1
			print("   game %s\n   fast %s" % [p, q])

func _say(a: Dictionary) -> String:
	match a.t:
		"move": return "%s %d %d %d" % ["h" if a.has("hit") else "m", a.id, a.to.x, a.to.y]
		"skill": return "s %d %s %d %d" % [a.id, a.skill, a.to.x, a.to.y]
		"card": return "c %s %d %d %s" % [a.card, a.to.x, a.to.y, a.section if a.section != "" else "-"]
	return "e"

func _read(text: String) -> Dictionary:
	var w := text.split(" ")
	match w[0]:
		"h", "m": return {"t": "move", "id": int(w[1]), "to": Vector2i(int(w[2]), int(w[3]))}
		"s": return {"t": "skill", "id": int(w[1]), "skill": w[2], "to": Vector2i(int(w[3]), int(w[4]))}
		"c": return {"t": "card", "card": w[1], "to": Vector2i(int(w[2]), int(w[3])), "section": w[4] if w[4] != "-" else ""}
	return {"t": "end"}

func _show(s: GameState) -> String:
	var o := PackedStringArray()
	o.append("T%d %d %d %d %d" % [s.turn, s.turn_number, s.winner, s.next_id, s.rng_state])
	for p in s.players:
		var hosts := ""
		for r in p.respawns:
			hosts += "%s%s%d%d," % [r.base, r.role, r.lives, r.turns]
		var land := ""
		for key in p.sections:
			land += "%s%d," % [key, p.sections[key]]
		o.append("P%d %d %d %d %d %d %d%d h%s d%s x%s r%s l%s" % [p.ap, p.mana, p.max_mana, p.momentum, p.research, p.tier, int(p.dragon_eye), int(p.war_cry),
			",".join(p.hand), ",".join(p.deck), ",".join(p.discard), hosts, land])
	for u in s.units.values():
		var body := ""
		for c in u.offsets:
			body += "%d:%d," % [c.x, c.y]
		var cooling := ""
		for id in GameData.skills:
			if u.cooldowns.has(id):
				cooling += "%s%d," % [id, u.cooldowns[id]]
		var hitters := ""
		for id in u.hitters:
			hitters += "%d," % id
		var parts := ""
		for part in u.parts:
			parts += "%s%d/%d%s," % [part.role, part.hp, part.max, part.trap]
		o.append("U%d %d %s %s %s %d,%d %s %d/%d %d %d %d %d %d %d%d%d%d%d%d%d%d c%s i%s s%s h%s %d %d %d p%s k%d %d" % [u.id, u.side, u.base, u.form, u.role, u.pos.x, u.pos.y, body,
			u.hp, u.max_hp, u.armor, u.shield, u.next_bonus, u.infection, u.stunned, int(u.has_moved), int(u.acted), int(u.fresh), int(u.guard_ready),
			int(u.charge_used), int(u.evolved), u.extra, u.free_moves, cooling, ",".join(u.items), ",".join(u.slots), hitters, u.scrap, u.lives, u.timer, parts, u.lost.size(), u.stowed.size()])
	var scrap := "S"
	for c in s.scrap:
		scrap += "%d:%d=%d," % [c.x, c.y, s.scrap[c]]
	o.append(scrap)
	return "|".join(o)
