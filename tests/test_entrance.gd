extends ViewCase

var _shown := []

func live(factions: Array, s: GameState, speed := 60.0) -> MatchMonitor:
	var w := open(factions)
	set_up(w, s)
	_shown = []
	w.entrance.shown.connect(func(title, full): _shown.append("%s %s" % [title, "full" if full else "short"]))
	Session.instant = false
	Session.speed = speed
	return w

func end(w: Node) -> void:
	Session.instant = true
	Session.speed = 1.0
	Session.scenes = true
	close(w)

func pawns(faction: String) -> GameState:
	var s := duel(faction, DRG if faction != DRG else IRON)
	for n in ["b2", "d2", "f2"]:
		s.add_piece(0, "Pawn", sq(n))
	s.players[0].hand = ["rite_fighter", "rite_fighter", "rite_archer"]
	s.players[0].ap = 9
	return s

func rite(w: MatchMonitor, card: String, n: String) -> void:
	await w.do({"t": "card", "card": card, "to": sq(n), "section": ""})

func leftovers(w: MatchMonitor) -> String:
	var bad: Array[String] = []
	for p: ChessPiece in w.pieces.values():
		if p.posing or p._body.transform != Transform3D.IDENTITY or p.scale != Vector3.ONE:
			bad.append("%s is still posed" % p.info.title())
		for m: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false):
			if m.is_queued_for_deletion() or m.mesh == null:
				continue
			if m.transparency != 0.0 or not p.visible:
				bad.append("%s is still faded" % p.info.title())
			if m.extra_cull_margin != 0.0:
				bad.append("%s keeps its cull margin" % p.info.title())
			var look := m.get_active_material(0) as ShaderMaterial
			if m.material_override == null and (look == null or look.shader != Models.LOOK):
				bad.append("%s keeps the scene's material" % p.info.title())
	if w.entrance.is_playing():
		bad.append("still playing")
	if w.camera.focus != 0.0:
		bad.append("camera is still close")
	if not is_equal_approx((w.get_node("Surroundings/Sun") as Light3D).light_energy, 1.45):
		bad.append("sun is dimmed")
	if not is_equal_approx((w.get_node("Surroundings/WorldEnvironment") as WorldEnvironment).environment.ambient_light_energy, 0.7):
		bad.append("sky light is dimmed")
	if w.ui.title_card.visible or w.ui.overlay.modulate.a != 1.0:
		bad.append("titles are still up")
	return ", ".join(bad)

func test_a_hero_gets_the_full_scene_once_per_match() -> void:
	var w := live([IRON, DRG], pawns(IRON))
	await rite(w, "rite_fighter", "b2")
	await rite(w, "rite_fighter", "d2")
	await rite(w, "rite_archer", "f2")
	eq(_shown, ["Stim Trooper full", "Stim Trooper short", "Rifle Conscript full"], "scenes")
	Session.instant = true
	set_up(w, pawns(IRON))
	Session.instant = false
	await rite(w, "rite_fighter", "b2")
	eq(_shown[-1], "Stim Trooper full", "a new match starts over")
	end(w)

func test_loading_a_match_ends_the_scene_of_the_last_one() -> void:
	var w := live([IRON, DRG], pawns(IRON), 1.0)
	rite(w, "rite_fighter", "b2")
	for i in 60:
		if w.entrance.is_playing():
			break
		await tree().process_frame
	yes(w.entrance.is_playing(), "a scene is on")
	w.load_state(pawns(IRON))
	no(w.entrance.is_playing(), "it stops")
	for i in 3:
		await tree().process_frame
	eq(leftovers(w), "", "nothing is left of it")
	no(w.busy, "the new match can be played")
	end(w)

func test_the_same_role_on_another_piece_is_another_hero() -> void:
	var s := pawns(DRG)
	s.add_piece(0, "Bishop", sq("c3"))
	var w := live([DRG, IRON], s)
	await rite(w, "rite_fighter", "b2")
	await rite(w, "rite_fighter", "c3")
	eq(_shown, ["Claw Initiate full", "Monk of the Fang full"], "scenes")
	end(w)

func test_everything_is_back_to_normal_after_the_scene() -> void:
	for f in [IRON, ELD, DRG, AET]:
		var w := live([f, DRG if f != DRG else IRON], pawns(f))
		var before := w.camera.camera.global_transform
		await rite(w, "rite_fighter", "b2")
		w.camera._shake = 0.0
		w.camera._apply()
		eq(leftovers(w), "", f)
		eq(mismatches(w), "", f + ": view and rules agree")
		yes(w.camera.camera.global_transform.is_equal_approx(before), f + ": same view as before")
		eq(w.state.unit_at(sq("b2")).form, "hero", f + ": transformed")
		end(w)

func test_the_piece_faces_the_player_from_every_angle() -> void:
	for angle in 3:
		for turned in [0.0, 400.0]:
			var w := live([IRON, DRG], pawns(IRON))
			for i in angle:
				w.camera.next_angle()
			w.camera.turn(Vector2(turned, 0))
			w.camera._ease(1.0)
			w.camera._apply()
			var yaw := deg_to_rad(-90.0 + w.camera.view().turn)
			var eye := Vector3(-cos(yaw), 0, sin(yaw))
			await rite(w, "rite_fighter", "b2")
			var front := Vector3(0, 0, 1).rotated(Vector3.UP, w.entrance._turned)
			yes(front.dot(eye) > 0.0, "angle %d, turned by %d: it looks at the player" % [angle, turned])
			end(w)

func test_the_scene_can_be_skipped() -> void:
	var w := live([IRON, DRG], pawns(IRON), 1.0)
	var u := w.state.unit_at(sq("b2"))
	w.do({"t": "card", "card": "rite_fighter", "to": sq("b2"), "section": ""})
	var from := Time.get_ticks_msec()
	while not w.ui.title_card.visible and Time.get_ticks_msec() - from < 3000:
		await tree().process_frame
	yes(w.entrance.is_playing(), "scene is running")
	eq(w.ui.title_card.title(), "Stim Trooper", "title")
	yes(w.camera.focus > 0.0, "camera moves in")
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = Vector2(400, 300)
	Input.parse_input_event(press)
	from = Time.get_ticks_msec()
	while w.entrance.is_playing() and Time.get_ticks_msec() - from < 3000:
		await tree().process_frame
	yes(Time.get_ticks_msec() - from < 400, "over at once, not after %d ms" % (Time.get_ticks_msec() - from))
	if w.busy:
		await w.settled
	eq(leftovers(w), "", "nothing left behind")
	eq(mismatches(w), "", "view and rules agree")
	eq(w.pieces[u.id].info.form, "hero", "it is a hero")
	eq(w.selected, 0, "the click only skipped the scene")
	end(w)

func test_clicks_belong_to_the_menu_while_it_is_open() -> void:
	var w := live([IRON, DRG], pawns(IRON), 1.0)
	w.do({"t": "card", "card": "rite_fighter", "to": sq("b2"), "section": ""})
	var from := Time.get_ticks_msec()
	while not w.ui.title_card.visible and Time.get_ticks_msec() - from < 3000:
		await tree().process_frame
	w.ui.open_pause()
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = Vector2(4, 4)
	Input.parse_input_event(press)
	for i in 5:
		await tree().process_frame
	yes(w.entrance.is_playing(), "the scene goes on behind the menu")
	w.ui.close_dialog()
	w.entrance.skip()
	if w.busy:
		await w.settled
	end(w)

func test_pieces_in_front_of_the_stage_make_way() -> void:
	var s := duel(IRON, DRG)
	var star := s.add_piece(0, "Pawn", sq("d4"))
	var near := s.add_piece(0, "Queen", sq("d3"))
	var behind := s.add_piece(1, "Queen", sq("d6"))
	var aside := s.add_piece(0, "Rook", sq("h4"))
	s.players[0].hand = ["rite_fighter"]
	var w := live([IRON, DRG], s, 1.0)
	w.do({"t": "card", "card": "rite_fighter", "to": sq("d4"), "section": ""})
	var from := Time.get_ticks_msec()
	while w.camera.focus < 0.99 and Time.get_ticks_msec() - from < 4000:
		await tree().process_frame
	no(w.pieces[near.id].visible, "the piece in front is out of the way")
	yes(w.pieces[behind.id].visible, "the one behind stays")
	yes(w.pieces[aside.id].visible, "the one at the side stays")
	yes(w.pieces[star.id].visible, "the star is there")
	w.entrance.skip()
	if w.busy:
		await w.settled
	eq(leftovers(w), "", "nothing left behind")
	end(w)

func test_bars_are_only_drawn_for_pieces_the_camera_can_see() -> void:
	var s := duel(IRON, DRG)
	var star := s.add_piece(0, "Pawn", sq("d6"))
	var w := open([IRON, DRG])
	set_up(w, s)
	for p: ChessPiece in w.pieces.values():
		yes(w.ui.overlay.shows(p), "%s from the player's seat" % p.info.title())
	w.camera.focus_at = w.pieces[star.id].foot()
	w.camera.focus_zoom = 0.2
	w.camera.focus = 1.0
	w.camera._apply()
	no(w.ui.overlay.shows(w.pieces[s.king_of(0).id]), "the King behind the camera")
	yes(w.ui.overlay.shows(w.pieces[star.id]), "the star")
	w.pieces[star.id].posing = true
	no(w.ui.overlay.shows(w.pieces[star.id]), "not while it transforms")
	close(w)

func test_the_scene_can_be_switched_off() -> void:
	var w := live([IRON, DRG], pawns(IRON))
	Session.scenes = false
	await rite(w, "rite_fighter", "b2")
	eq(_shown, ["Stim Trooper short"], "scenes")
	eq(leftovers(w), "", "nothing left behind")
	end(w)

func test_special_forms_have_their_scene_too() -> void:
	var s := duel(DRG, IRON)
	s.players[0].hand = ["egg_wings", "incubate", "incubate", "incubate", "incubate"]
	s.players[0].mana = 99
	s.players[0].ap = 9
	var w := live([DRG, IRON], s)
	await rite(w, "egg_wings", "a1")
	s = w.state
	s.king_of(0).timer = 4
	for i in 4:
		await rite(w, "incubate", "a1")
	eq(_shown, ["Dragon Egg full", "Elder Dragon full"], "scenes")
	eq(leftovers(w), "", "nothing left behind")
	eq(mismatches(w), "", "view and rules agree")
	end(w)

func test_a_megamech_is_put_together_on_stage() -> void:
	var s := duel(AET, IRON)
	for h in [["Tanker", "d2"], ["Fighter", "e2"], ["Archer", "f2"]]:
		s.add_hero(0, "Pawn", h[0], sq(h[1]))
	var w := live([AET, IRON], s)
	yes(await w.do({"t": "skill", "id": s.king_of(0).id, "skill": "assemble", "to": sq("a1")}), "assembled")
	eq(_shown, ["MegaMech full"], "scenes")
	eq(leftovers(w), "", "nothing left behind")
	eq(mismatches(w), "", "view and rules agree")
	end(w)

func test_a_promoted_pawn_gets_a_scene() -> void:
	var s := duel(IRON, DRG)
	s.add_piece(0, "Pawn", sq("c7"))
	var w := live([IRON, DRG], s)
	await w.do({"t": "move", "id": s.unit_at(sq("c7")).id, "to": sq("c8")})
	eq(_shown, ["Queen full"], "scenes")
	eq(leftovers(w), "", "nothing left behind")
	end(w)

func test_leaving_the_match_during_the_scene_is_safe() -> void:
	var w := live([IRON, DRG], pawns(IRON), 1.0)
	var env: Environment = (w.get_node("Surroundings/WorldEnvironment") as WorldEnvironment).environment
	w.do({"t": "card", "card": "rite_fighter", "to": sq("b2"), "section": ""})
	var from := Time.get_ticks_msec()
	while Time.get_ticks_msec() - from < 700:
		await tree().process_frame
	yes(w.entrance.is_playing(), "scene is running")
	end(w)
	yes(is_equal_approx(env.ambient_light_energy, 0.7), "light restored: %.2f" % env.ambient_light_energy)

func test_two_kinds_of_hero_never_share_a_scene_name() -> void:
	var keys := {}
	for f in Look.FACTIONS:
		for b in ["Pawn", "Rook", "Knight", "Bishop", "Queen", "King"]:
			for r in ["Supporter", "Archer", "Fighter", "Tanker"]:
				var s := duel(f)
				keys[Entrance.key(s.add_hero(0, b, r, sq("d4")))] = true
	eq(keys.size(), 96, "different scenes")

func test_every_faction_transforms_in_its_own_way() -> void:
	var s := duel(IRON)
	var ways := {}
	for f in [IRON, ELD, DRG, AET]:
		for b in ["Pawn", "Rook", "Knight", "Bishop", "Queen", "King"]:
			for r in ["Supporter", "Archer", "Fighter", "Tanker"]:
				var u := duel(f).add_hero(0, b, r, sq("d4"))
				ways["%s %s %s" % [f, b, r]] = Entrance.way(u)
	for h in ways:
		if h.begins_with(IRON):
			eq(ways[h], "armoury", h)
		elif h.begins_with(AET):
			eq(ways[h], "unfold", h)
	eq(ways[ELD + " Pawn Fighter"], "infest", "a ghoul bursts out of the piece")
	eq(ways[ELD + " Knight Archer"], "infest", "so does a beast")
	eq(ways[ELD + " Bishop Supporter"], "ritual", "a shrine is called from below")
	eq(ways[ELD + " King Tanker"], "ritual", "so is a king")
	eq(ways[DRG + " Pawn Fighter"], "warrior", "a warrior is dressed by a dragon")
	eq(ways[DRG + " Knight Fighter"], "rider", "a rider's dragon comes flying")
	eq(ways[DRG + " Rook Tanker"], "become", "the dragon turtle grows out of the piece")
	var king := s.king_of(0)
	king.form = "dragon"
	eq(Entrance.way(king), "become", "Elder Dragon")
	king.form = "megamech"
	eq(Entrance.way(king), "unfold", "MegaMech")
	king.form = "normal"
	eq(Entrance.way(king), "armoury", "a crowned pawn follows its faction")

func test_the_old_piece_is_part_of_the_scene() -> void:
	for f in [IRON, ELD, DRG, AET]:
		var w := live([f, DRG if f != DRG else IRON], pawns(f), 1.0)
		w.do({"t": "card", "card": "rite_fighter", "to": sq("b2"), "section": ""})
		var from := Time.get_ticks_msec()
		while w.camera.focus < 0.5 and Time.get_ticks_msec() - from < 3000:
			await tree().process_frame
		var old: ChessPiece = w.entrance.old_piece()
		yes(old != null, f + ": the old piece is still there")
		if old != null:
			eq(old.info.form, "normal", f + ": and it is the pawn")
			yes(old.meshes().size() > 0, f + ": with a body")
		w.entrance.skip()
		if w.busy:
			await w.settled
		for i in 3:
			await tree().process_frame
		eq(w.entrance.old_piece(), null, f + ": gone afterwards")
		eq(leftovers(w), "", f)
		end(w)

func test_a_scene_has_a_time_for_every_kind_of_part() -> void:
	for how in Entrance.TIMES:
		for kind in ModelParts.KINDS:
			yes(Entrance.TIMES[how].has(kind), "%s: %s" % [how, kind])
			var t: Vector2 = Entrance.TIMES[how].get(kind, Vector2(0, 1))
			yes(t.x >= 0.0 and t.y > 0.0 and t.x + t.y <= 1.0, "%s: %s is done by the end, %s" % [how, kind, t])

func rings(p: ChessPiece) -> Array:
	return p.meshes().filter(func(m): return m.material_override != null)

func test_the_ring_of_an_evolved_unit_waits_until_the_model_is_there() -> void:
	var s := pawns(AET)
	var pawn := s.unit_at(sq("b2"))
	s.make_hero(pawn, "Fighter")
	pawn.evolved = true
	s.events.clear()
	var w := live([AET, IRON], s, 1.0)
	var piece: ChessPiece = w.pieces[pawn.id]
	var next := pawn.copy()
	next.role = "Tanker"
	w.entrance.play(piece, next, Color.WHITE)
	await tree().process_frame
	var old := rings(w.entrance.old_piece())
	var now := rings(piece)
	eq([old.size(), now.size()], [1, 1], "both forms have a ring")
	yes(not old.any(func(r): return r.visible), "the old one does not hang in the air")
	yes(not now.any(func(r): return r.visible), "nor does the new one before its model is there")
	w.entrance.skip()
	for i in 3:
		await tree().process_frame
	yes(now.all(func(r): return r.visible), "it is back afterwards")
	eq(leftovers(w), "", "nothing else is left")
	end(w)

func test_a_scene_ends_cleanly_when_its_piece_is_gone() -> void:
	var s := pawns(AET)
	var pawn := s.unit_at(sq("b2"))
	s.make_hero(pawn, "Fighter")
	pawn.evolved = true
	s.events.clear()
	var w := live([AET, IRON], s, 1.0)
	var piece: ChessPiece = w.pieces[pawn.id]
	var next := pawn.copy()
	next.role = "Tanker"
	w.entrance.play(piece, next, Color.WHITE)
	await tree().process_frame
	w.pieces.erase(pawn.id)
	piece.free()
	w.entrance.skip()
	for i in 3:
		await tree().process_frame
	eq(w.entrance.is_playing(), false, "it is over")
	eq(w.entrance.old_piece(), null, "and the stage is empty")
	end(w)
