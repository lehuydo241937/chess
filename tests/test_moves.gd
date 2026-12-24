extends ViewCase
## Pieces breathe while they stand, and fight and cast with their whole body.

func playing(p: ChessPiece) -> Array:
	return p.players().map(func(a: AnimationPlayer): return str(a.current_animation))

## Waits until the piece does `what`; false if it does not within a second.
func does(p: ChessPiece, what: String) -> bool:
	var from := Time.get_ticks_msec()
	while Time.get_ticks_msec() - from < 1000:
		if is_instance_valid(p) and what in playing(p):
			return true
		await tree().process_frame
	return false

func match_with(s: GameState, factions: Array, speed := 1.0) -> MatchMonitor:
	var w := open(factions)
	set_up(w, s)
	Session.instant = false
	Session.scenes = false
	Session.speed = speed
	return w

func end(w: MatchMonitor) -> void:
	if w.busy:
		await w.settled
	Session.instant = true
	Session.scenes = true
	Session.speed = 1.0
	close(w)

func test_everyone_breathes_at_their_own_pace() -> void:
	var w := open([IRON, DRG])
	var at := {}
	for p: ChessPiece in w.pieces.values():
		eq(playing(p), ["idle"], p.info.title())
		at[snappedf(p.players()[0].current_animation_position, 0.01)] = true
	yes(at.size() > 16, "32 pieces in %d places of their breath" % at.size())
	close(w)

func test_the_parts_of_a_megamech_move_as_one() -> void:
	var s := duel(AET, IRON)
	for h in [["Tanker", "d2"], ["Fighter", "e2"], ["Archer", "f2"]]:
		s.add_hero(0, "Pawn", h[0], sq(h[1]))
	var w := open([AET, IRON])
	set_up(w, s)
	yes(await w.do({"t": "skill", "id": w.state.king_of(0).id, "skill": "assemble", "to": sq("a1")}), "assembled")
	var mech: ChessPiece = w.pieces[w.state.king_of(0).id]
	eq(mech.players().size(), 4, "a body and three parts")
	for i in 5:
		await tree().process_frame
	var at := mech.players().map(func(a: AnimationPlayer): return snappedf(a.current_animation_position, 0.001))
	eq(at, [at[0], at[0], at[0], at[0]], "in step")
	close(w)

func test_an_attack_is_a_blow_and_not_a_push() -> void:
	var s := duel(IRON, DRG)
	var u := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	var foe := s.add_hero(1, "Rook", "Tanker", sq("d5"))
	var w := match_with(s, [IRON, DRG])
	var p: ChessPiece = w.pieces[u.id]
	w.do({"t": "move", "id": u.id, "to": sq("d5")})
	yes(await does(p, "attack"), "it swings")
	var hp: int = w.pieces[foe.id].info.hp + w.pieces[foe.id].info.armor
	var landed := -1.0
	while w.busy and landed < 0.0:
		if w.pieces[foe.id].info.hp + w.pieces[foe.id].info.armor < hp:
			landed = p.players()[0].current_animation_position
		await tree().process_frame
	yes(absf(landed - Models.STRIKE) < 0.12, "the blow lands when the weapon does, at %.2f" % landed)
	yes(await does(p, "idle"), "and it stands at ease again")
	await end(w)

func test_skills_are_cast_with_the_whole_body() -> void:
	var s := duel(ELD, IRON)
	var u := s.add_hero(0, "Bishop", "Supporter", sq("d4"))
	s.events.clear()
	var w := match_with(s, [ELD, IRON])
	var p: ChessPiece = w.pieces[u.id]
	w._show_event({"e": "skill", "id": u.id, "skill": "blessing", "to": sq("d4")})
	yes(await does(p, "skill"), "it casts")
	yes(await does(p, "idle") or "skill" in playing(p), "then rests")
	await end(w)

func test_a_piece_stands_still_while_it_is_transformed() -> void:
	var s := duel(IRON, DRG)
	var u := s.add_piece(0, "Pawn", sq("d4"))
	var w := match_with(s, [IRON, DRG])
	Session.scenes = true
	var next := u.copy()
	next.form = "hero"
	next.role = "Fighter"
	var p: ChessPiece = w.pieces[u.id]
	w.entrance.play(p, next, "transform", Color.WHITE)
	await tree().process_frame
	eq(playing(p), [""], "nothing moves by itself while the armour flies in")
	for sk: Skeleton3D in p.find_children("*", "Skeleton3D", true, false):
		for b in sk.get_bone_count():
			if not sk.get_bone_pose(b).is_equal_approx(sk.get_bone_rest(b)):
				yes(false, "bone %s is out of place" % sk.get_bone_name(b))
	w.entrance.skip()
	for i in 3:
		await tree().process_frame
	eq(playing(p), ["idle"], "afterwards it breathes")
	await end(w)

func test_the_hero_shows_off_when_it_is_complete() -> void:
	var s := duel(IRON, DRG)
	var u := s.add_piece(0, "Pawn", sq("d4"))
	var w := match_with(s, [IRON, DRG], 4.0)
	Session.scenes = true
	var next := u.copy()
	next.form = "hero"
	next.role = "Fighter"
	var p: ChessPiece = w.pieces[u.id]
	w.entrance.play(p, next, "transform", Color.WHITE)
	yes(await does(p, "skill"), "it strikes a pose")
	while w.entrance.is_playing():
		await tree().process_frame
	yes(await does(p, "idle"), "and breathes")
	await end(w)

func test_landmarks_are_alive() -> void:
	var w := open([IRON, ELD])
	w.board.add_landmarks(IRON, [Vector2i(0, 3), Vector2i(7, 4)])
	for l in w.board._landmarks:
		eq(Models.players(l[1]).map(func(a: AnimationPlayer): return str(a.current_animation)), ["idle"], "smoke and flames")
	yes(w.board._landmarks.size() > 0, "there are some")
	close(w)

func colour(m: MeshInstance3D, what: String) -> Color:
	var c: Variant = m.get_instance_shader_parameter(what)
	return c if c != null else Color.TRANSPARENT

func test_pieces_and_squares_wear_their_colours() -> void:
	var w := open([IRON, DRG])
	for p: ChessPiece in w.pieces.values():
		for m: MeshInstance3D in p.meshes():
			eq(colour(m, "side_color"), ChessPiece.TEAM[p.info.side], p.info.title())
			eq(colour(m, "ring_color"), ChessPiece.RING[p.info.side], p.info.title() + "'s ring")
	for n in ["a1", "b1"]:
		var q: Square = w.board.squares[sq(n)]
		for m: MeshInstance3D in q._model.find_children("*", "MeshInstance3D", true, false):
			eq(colour(m, "side_color"), Square.TOPS[""][0 if n == "a1" else 1], n)
	var pawn: ChessPiece = w.pieces[w.state.unit_at(sq("a2")).id]
	pawn.set_ready(false)
	var dim: float = pawn.meshes()[0].get_instance_shader_parameter("ring_power")
	pawn.set_ready(true)
	yes(dim < 0.3 * float(pawn.meshes()[0].get_instance_shader_parameter("ring_power")), "the ring goes dark when it has acted")
	close(w)
