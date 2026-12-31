extends SceneTree

const POINTER := [Vector2(0, 0), Vector2(0, 40), Vector2(10, 31), Vector2(17, 47), Vector2(24, 44), Vector2(17, 28), Vector2(30, 28)]
const SCENES := ["undo", "piece_info", "free_move", "king", "no_use", "decks", "computers", "reports", "camera", "keywords", "stim", "targets", "safe_king", "saved", "page"]
const PAGE := {
	"01_dragon_breathes_fire": {"skill": "fire_breath", "wait": 0.55, "seed": 1001, "turn": -50.0, "tilt": -12.0, "far": 0.58, "near": 0.45,
		"factions": ["Dragon Soul", "Eldritch Pact"], "decks": ["Wings and Claws", "The Virus"]},
	"02_railgun": {"skill": "railgun", "wait": 0.5, "seed": 1, "turn": -48.0, "tilt": -12.0, "far": 0.60, "near": 0.3,
		"factions": ["Iron Sovereignty", "Eldritch Pact"], "decks": ["Technology Advancing", "Helling Spawner"]},
	"03_megamech": {"skill": "magnet", "wait": 0.45, "seed": 1001, "turn": 38.0, "tilt": -10.0, "far": 0.58, "near": 0.3,
		"factions": ["Aether-Mech", "Dragon Soul"], "decks": ["MegaMech Assembly", "The Eye and the Dragon Fist"]},
	"04_spore_burst": {"skill": "spore_burst", "wait": 0.5, "seed": 1004, "turn": -34.0, "tilt": -10.0, "far": 0.60, "near": 0.4,
		"factions": ["Eldritch Pact", "Dragon Soul"], "decks": ["The Virus", "Wings and Claws"]},
	"05_rook_becomes_abomination": {"rite": "rite_fighter", "at": Vector2i(0, 0), "wait": 2.1,
		"factions": ["Eldritch Pact", "Iron Sovereignty"], "decks": ["The Virus", "Stim Mania"]},
	"06_queen_becomes_matron": {"rite": "rite_tanker", "at": Vector2i(3, 0), "wait": 2.1,
		"factions": ["Iron Sovereignty", "Eldritch Pact"], "decks": ["Technology Advancing", "The Virus"]},
	"07_player_view": {"skill": "", "seed": 5, "wait": 0.0, "turn": 0.0, "tilt": 7.0, "far": 1.0, "near": 0.0,
		"factions": ["Dragon Soul", "Aether-Mech"], "decks": ["Wings and Claws", "MegaMech Assembly"]},
	"08_choose_decks": {"menu": "setup"},
	"09_compendium": {"menu": "compendium"},
	"10_title": {"menu": "title"},
}

var world: Node
var session: Node
var folder := ""
var pointer := Polygon2D.new()
var at := Vector2(300, 520)
var filming := false
var pictures: Array[Image] = []
var times: Array[int] = []

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2 or not args[1] in SCENES:
		print("film.gd -- <folder> <scene>, one of: ", ", ".join(SCENES))
		quit(1)
		return
	folder = args[0]
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(1920, 1080)
	session = root.get_node("Session")
	session.file = ""
	session.hints = false
	session.scenes = false
	session.turn_time = 0
	session.speed = 1.0
	session.effects = 0.0
	session.unlocked = GameData.FACTIONS.duplicate()
	session.known = GameData.FACTIONS.duplicate()
	root.get_node("Sound").set_music(0.0)
	_add_pointer()
	print("version ", ProjectSettings.get_setting("application/config/version"))
	await call(args[1])
	quit()

func _add_pointer() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 128
	root.add_child(layer)
	layer.add_child(pointer)
	pointer.polygon = PackedVector2Array(POINTER)
	var edge := Line2D.new()
	edge.points = pointer.polygon
	edge.closed = true
	edge.width = 3
	edge.default_color = Color.BLACK
	pointer.add_child(edge)

func wait(seconds: float) -> void:
	await create_timer(seconds).timeout

func settle() -> void:
	for i in 400:
		await wait(0.05)
		if not world.busy:
			return

func photo(name: String) -> void:
	pointer.visible = false
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, name])
	pointer.visible = true

func film(area: Rect2i, per_second := 12.0) -> void:
	filming = true
	pictures = []
	times = []
	var start := Time.get_ticks_msec()
	while filming:
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_msec() - start
		if now / 1000.0 * per_second >= pictures.size():
			var picture := root.get_texture().get_image().get_region(area)
			picture.convert(Image.FORMAT_RGB8)
			pictures.append(picture)
			times.append(now)

func cut(name: String) -> void:
	filming = false
	await wait(0.2)
	var into := folder.path_join(name)
	DirAccess.make_dir_recursive_absolute(into)
	var save := func(i: int): pictures[i].save_png("%s/%04d.png" % [into, i])
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(save, pictures.size()))
	FileAccess.open(into.path_join("times.txt"), FileAccess.WRITE).store_string(",".join(times))

func point(to: Vector2) -> void:
	at = to
	pointer.position = to
	var e := InputEventMouseMotion.new()
	e.position = to
	e.global_position = to
	root.push_input(e, true)
	await process_frame

func glide(to: Vector2, seconds := 0.45) -> void:
	var from := at
	var start := Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < seconds * 1000:
		await point(from.lerp(to, smoothstep(0, 1, (Time.get_ticks_msec() - start) / (seconds * 1000))))
	await point(to)

func click(to: Vector2, seconds := 0.45) -> void:
	await glide(to, seconds)
	await wait(0.12)
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.position = to
		e.global_position = to
		e.button_index = MOUSE_BUTTON_LEFT
		e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0
		e.pressed = down
		root.push_input(e, true)
		pointer.scale = Vector2.ONE * (0.8 if down else 1.0)
		await wait(0.07)

func square(x: int, y: int, up := 0.05) -> Vector2:
	return world.camera.camera.unproject_position(world.board.world(Vector2i(x, y)) + Vector3(0, up, 0))

func open_match(factions: Array, decks: Array, computers := [false, true]) -> void:
	session.factions = factions
	session.styles = decks
	session.computer = computers
	session.level = 0
	session.match_seed = 77
	world = load("res://scenes/world.tscn").instantiate()
	root.add_child(world)
	await wait(1.5)

func set_up(place: Callable) -> GameState:
	var s := GameState.blank(session.factions)
	s.add_piece(1, "King", Vector2i(4, 7))
	place.call(s)
	s.events.clear()
	world.load_state(s)
	await wait(1.0)
	return s

func give(s: GameState, actions: int, mana: int, hand: Array) -> void:
	s.players[0].ap = actions
	s.players[0].mana = mana
	s.players[0].hand = hand

func undo() -> void:
	await open_match(["Iron Sovereignty", "Dragon Soul"], ["Stim Mania", "Wings and Claws"])
	film(Rect2i(420, 130, 1500, 950))
	await wait(0.5)
	await click(square(4, 1, 1.0))
	await wait(0.3)
	await click(square(4, 3))
	await settle()
	await wait(0.3)
	await click(square(6, 0, 0.8))
	await wait(0.3)
	await click(square(5, 2))
	await settle()
	await wait(0.4)
	await click(world.ui.undo_button().get_global_rect().get_center(), 1.0)
	await wait(1.6)
	await cut("undo")

func piece_info() -> void:
	await open_match(["Eldritch Pact", "Dragon Soul"], ["Helling Spawner", "Wings and Claws"])
	await set_up(func(s: GameState):
		s.add_piece(0, "King", Vector2i(4, 0))
		s.add_piece(0, "Rook", Vector2i(2, 2))
		s.add_hero(0, "Knight", "Tanker", Vector2i(5, 3))
		give(s, 3, 6, ["rite_tanker", "insight"]))
	for show in [["plain", square(2, 2, 0.8)], ["hero", square(5, 3, 0.8)]]:
		await click(show[1])
		await point(Vector2(300, 520))
		await wait(1.0)
		await photo("piece_info_" + show[0])

func free_move() -> void:
	await open_match(["Iron Sovereignty", "Dragon Soul"], ["Stim Mania", "Wings and Claws"])
	var s: GameState = await set_up(func(s: GameState):
		s.add_piece(0, "King", Vector2i(4, 0))
		s.add_piece(0, "Knight", Vector2i(6, 0))
		s.add_hero(0, "Queen", "Fighter", Vector2i(3, 1))
		s.add_piece(1, "Bishop", Vector2i(3, 5))
		s.add_piece(1, "Pawn", Vector2i(5, 6))
		give(s, 2, 8, ["haste", "overdrive", "rite_archer"]))
	film(Rect2i(0, 60, 1920, 1020))
	await wait(0.5)
	await click(square(3, 1, 0.8))
	await wait(0.3)
	await click(square(3, 3))
	await settle()
	await wait(0.4)
	world.pick_card("haste")
	await wait(0.6)
	await click(square(3, 3, 0.6))
	await settle()
	print("actions left: ", s.players[0].ap, ", free moves: ", s.unit_at(Vector2i(3, 3)).free_moves)
	await glide(Vector2(300, 520))
	await wait(1.0)
	await click(square(3, 5, 0.6))
	await settle()
	await wait(1.4)
	await cut("free_move")

func keywords() -> void:
	await open_match(["Iron Sovereignty", "Dragon Soul"], ["Technology Advancing", "Wings and Claws"])
	await set_up(func(s: GameState):
		s.add_piece(0, "King", Vector2i(4, 0))
		var h := s.add_hero(0, "Rook", "Tanker", Vector2i(2, 2))
		h.items = ["iron_sword"]
		h.slots = ["rune_ward", "spike_trap"]
		s.add_hero(1, "Pawn", "Archer", Vector2i(5, 5))
		give(s, 3, 8, ["mend", "aegis", "war_banner", "counter_sigil", "rune_might", "overdrive", "rite_fighter"]))
	await click(square(2, 2, 0.8))
	for card in ["counter_sigil", "overdrive"]:
		world.ui.point_at_card(world.ui.hand_shown().find(card))
		await wait(1.0)
		await photo("keywords_" + card)
	pointer.visible = false
	var help: Node = load("res://scripts/ui/help_panel.gd").new("Iron Sovereignty")
	var layer := CanvasLayer.new()
	layer.layer = 50
	root.add_child(layer)
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(middle)
	middle.add_child(help)
	for shown in [["Fighting", "keywords_help"], ["Controls", "controls"]]:
		help.show_page(help.PAGES.find(help.PAGES.filter(func(p): return p[0] == shown[0])[0]))
		await wait(0.5)
		await photo(shown[1])

func stim() -> void:
	await open_match(["Iron Sovereignty", "Dragon Soul"], ["Stim Mania", "Wings and Claws"])
	var s: GameState = await set_up(func(s: GameState):
		s.add_piece(0, "King", Vector2i(4, 0))
		s.add_hero(0, "Queen", "Fighter", Vector2i(3, 1))
		s.add_piece(1, "Bishop", Vector2i(3, 4))
		s.add_piece(1, "Rook", Vector2i(6, 4))
		give(s, 2, 3, ["mend", "overdrive"]))
	film(Rect2i(0, 60, 1920, 1020))
	await wait(0.5)
	await click(square(3, 1, 0.8))
	await wait(0.4)
	await click(square(3, 4, 0.6))
	await settle()
	print("actions left before Stim Pack: ", s.players[0].ap)
	if world.selected == 0:
		await click(square(3, 4, 0.6))
		await wait(0.4)
	await click(world.ui.panel.row_spot("Stim Pack"))
	await wait(0.4)
	await click(square(3, 4, 0.6))
	await settle()
	print("actions left after Stim Pack: ", s.players[0].ap, ", free moves: ", s.unit_at(Vector2i(3, 4)).free_moves)
	await wait(0.6)
	await click(square(6, 4, 0.6))
	await settle()
	await point(Vector2(300, 520))
	print("actions left after the second attack: ", s.players[0].ap)
	await wait(1.2)
	await cut("stim")

func targets() -> void:
	await open_match(["Iron Sovereignty", "Dragon Soul"], ["Technology Advancing", "Wings and Claws"])
	await set_up(func(s: GameState):
		s.add_piece(0, "King", Vector2i(4, 0))
		s.add_hero(0, "Bishop", "Archer", Vector2i(6, 1))
		s.add_hero(1, "Pawn", "Tanker", Vector2i(4, 4))
		s.add_piece(1, "Knight", Vector2i(2, 4))
		var k := s.king_of(1)
		s.place(k, Vector2i(2, 5))
		k.form = "egg"
		k.egg_kind = "wings"
		s.hatch(k)
		give(s, 3, 5, ["mend", "insight"]))
	await click(square(6, 1, 0.6))
	await point(Vector2(300, 520))
	await wait(0.8)
	await photo("targets")
	world.pick_skill("railgun")
	await wait(0.6)
	await photo("targets_ability")

func safe_king() -> void:
	await open_match(["Iron Sovereignty", "Dragon Soul"], ["Technology Advancing", "Wings and Claws"])
	await set_up(func(s: GameState):
		s.add_piece(0, "King", Vector2i(4, 0))
		s.add_hero(0, "Bishop", "Archer", Vector2i(3, 3))
		s.add_hero(1, "Pawn", "Tanker", Vector2i(0, 3))
		var k := s.king_of(1)
		s.place(k, Vector2i(3, 5))
		k.form = "egg"
		k.egg_kind = "wings"
		s.hatch(k)
		k.armor = 0
		give(s, 3, 5, ["mend", "insight"]))
	await click(square(3, 3, 0.6))
	world.pick_skill("railgun")
	await wait(0.4)
	await click(square(3, 5, 0.6))
	await wait(0.6)
	await photo("safe_king")

func saved() -> void:
	await open_match(["Iron Sovereignty", "Iron Sovereignty"], ["Stim Mania", "Technology Advancing"])
	session.level = 1
	var s := GameState.blank(session.factions)
	for x in [0, 1, 2, 3, 5, 6, 7]:
		s.add_piece(0, "Pawn", Vector2i(x, 1))
	for x in [0, 2, 3, 4, 5, 6, 7]:
		s.add_piece(1, "Pawn", Vector2i(x, 6))
	for piece in [["Rook", 0, 0], ["Knight", 2, 2], ["Bishop", 2, 0], ["Queen", 5, 2], ["King", 6, 0], ["Rook", 5, 0]]:
		s.add_piece(0, piece[0], Vector2i(piece[1], piece[2]))
	for piece in [["Rook", 0, 7], ["Bishop", 2, 7], ["Queen", 3, 7], ["King", 4, 7], ["Bishop", 5, 7], ["Knight", 5, 5], ["Rook", 7, 7]]:
		s.add_piece(1, piece[0], Vector2i(piece[1], piece[2]))
	s.add_hero(0, "Bishop", "Fighter", Vector2i(2, 5))
	s.add_hero(1, "Pawn", "Archer", Vector2i(1, 6)).cooldowns.railgun = 2
	s.players[1].max_mana = 4
	s.players[1].hand = ["dimension", "blueprints", "mend", "plate_armor"]
	give(s, 1, 3, [])
	s.events.clear()
	world.load_state(s)
	await wait(1.0)
	await photo("saved_before")
	film(Rect2i(420, 60, 1080, 760), 10.0)
	await wait(0.5)
	world.end_turn()
	while s.turn == 0:
		await wait(0.1)
	while s.turn == 1:
		await wait(0.1)
	await settle()
	await wait(1.0)
	await cut("saved")
	await photo("saved_after")
	print("the King stands on ", MatchLog.square(s.king_of(1).pos))
	if s.king_of(1).pos != Vector2i(4, 7):
		return
	var hero := s.unit_at(Vector2i(2, 5))
	for a in [{"t": "move", "id": hero.id, "to": Vector2i(3, 6)}, {"t": "skill", "id": hero.id, "skill": "stim", "to": Vector2i(3, 6)}, {"t": "move", "id": hero.id, "to": Vector2i(4, 7)}]:
		world.do(a)
		await settle()
	await wait(2.0)
	await photo("saved_lost")
	print("winner: ", s.winner)

func king() -> void:
	await open_match(["Aether-Mech", "Eldritch Pact"], ["MegaMech Assembly", "The Virus"])
	var s: GameState = await set_up(func(s: GameState):
		s.add_piece(0, "King", Vector2i(4, 1))
		s.add_piece(0, "Pawn", Vector2i(3, 2))
		s.add_piece(0, "Rook", Vector2i(0, 0))
		give(s, 3, 9, ["rite_fighter", "mend", "insight"]))
	world.pick_card("rite_fighter")
	await glide(square(4, 1, 0.8))
	await wait(0.8)
	await photo("king_before")
	await click(square(4, 1, 0.8), 0.05)
	await settle()
	await wait(1.2)
	await point(Vector2(300, 520))
	await wait(0.4)
	await photo("king_after")
	print("actions left: ", s.players[0].ap, ", mana left: ", s.players[0].mana)

func no_use() -> void:
	await open_match(["Iron Sovereignty", "Dragon Soul"], ["Technology Advancing", "Wings and Claws"])
	await set_up(func(s: GameState):
		s.add_piece(0, "King", Vector2i(4, 0))
		s.add_hero(0, "Rook", "Tanker", Vector2i(2, 2)).hp -= 2
		s.add_hero(0, "Bishop", "Archer", Vector2i(5, 2))
		give(s, 3, 8, ["mend", "haste", "insight"]))
	world.pick_card("mend")
	await wait(0.5)
	await click(square(5, 2, 0.6))
	await wait(0.5)
	await photo("no_use")

func decks() -> void:
	for faction in GameData.FACTIONS:
		for deck in GameData.styles(faction):
			await open_match([faction, faction], [deck, deck], [false, false])
			var p: PlayerState = world.state.players[0]
			p.deck.append_array(p.hand)
			p.hand = []
			world.ui.open_deck(0)
			await wait(0.8)
			await photo("deck_" + deck.to_snake_case().replace(" ", "_"))
			world.queue_free()
			await process_frame

func reports() -> void:
	session.known = []
	var menu: Node = load("res://scenes/menu.tscn").instantiate()
	root.add_child(menu)
	await wait(2.5)
	await photo("title")
	var settings: Button = menu.find_children("*", "Button", true, false).filter(func(b): return b.text == "Settings")[0]
	await click(settings.get_global_rect().get_center())
	await wait(1.0)
	var own: CheckButton = menu.find_children("*", "CheckButton", true, false).filter(func(b): return b.text == "Send match reports")[0]
	await glide(own.get_global_rect().get_center())
	await wait(1.0)
	await photo("settings")

func pull(button: int, way: Vector2, seconds: float) -> void:
	var from := at
	for stage in 2:
		var e := InputEventMouseButton.new()
		e.button_index = button
		e.pressed = stage == 0
		e.position = at
		e.global_position = at
		root.push_input(e, true)
		var start := Time.get_ticks_msec()
		while stage == 0 and at != from + way:
			var part := minf(1.0, (Time.get_ticks_msec() - start) / (seconds * 1000))
			var to := from + way * smoothstep(0, 1, part) if part < 1.0 else from + way
			var m := InputEventMouseMotion.new()
			m.relative = to - at
			at = to
			pointer.position = to
			m.position = to
			m.global_position = to
			root.push_input(m, true)
			await process_frame

func press(action: String) -> void:
	var e := InputEventAction.new()
	e.action = action
	e.pressed = true
	root.push_input(e, true)

func camera() -> void:
	await open_match(["Aether-Mech", "Dragon Soul"], ["MegaMech Assembly", "Wings and Claws"])
	await play_until("", 5)
	var sign: Vector2 = world.ui.camera_button().get_global_rect().get_center()
	await point(Vector2(1500, 520))
	film(Rect2i(0, 0, 1920, 1080), 10.0)
	await wait(0.6)
	await pull(MOUSE_BUTTON_RIGHT, Vector2(-420, -60), 1.6)
	await wait(0.4)
	await pull(MOUSE_BUTTON_MIDDLE, Vector2(260, 140), 0.9)
	await wait(0.5)
	await glide(Vector2(1300, 420))
	press("camera_reset")
	await wait(1.0)
	await click(sign)
	await wait(1.3)
	await click(sign, 0.1)
	await wait(1.5)
	await click(sign, 0.1)
	await wait(1.2)
	await cut("camera")
	await glide(sign)
	await wait(1.0)
	await photo("camera_sign")
	for i in 2:
		world.camera.next_angle()
		await wait(1.4)
		await photo("camera_angle_%d" % (i + 1))

func play_until(skill: String, match_seed: int) -> Dictionary:
	for trial in range(match_seed, match_seed + 200):
		var s := GameState.new_match(session.factions, session.styles, trial)
		var steps := 0
		while s.winner == -1 and s.turn_number < 26:
			if s.turn == 0 and s.turn_number > 8 and s.tiles.size() == 64:
				var best := {}
				var most := 0
				for a in s.actions():
					if skill == "" or a.t == "skill" and a.skill == skill and (skill == "spore_burst" or s.units[a.id].offsets.size() > 1 or skill == "railgun"):
						var c := s.clone_light()
						c.apply(a)
						var harm := life(s) - life(c)
						if best.is_empty() or harm > most:
							best = a
							most = harm
				if not best.is_empty():
					s.events.clear()
					world.load_state(s)
					world.camera.frame(world.board.bounds())
					return best
			s.apply(ComputerPlayer.choose(s, 0, steps))
			steps += 1
	return {}

func life(s: GameState) -> int:
	var sum := 0
	for u in s.units.values():
		if u.side == 1:
			sum += 2 * u.hp + u.armor + u.shield - u.infection
	return sum

func page() -> void:
	session.known = []
	var wanted := OS.get_cmdline_user_args().slice(2)
	for name in PAGE.keys().filter(func(n): return wanted.is_empty() or n.get_slice("_", 0) in wanted):
		var shot: Dictionary = PAGE[name]
		var menu: Node = null
		if shot.has("menu"):
			session.known = ["Dragon Soul"] if shot.menu == "title" else GameData.FACTIONS.duplicate()
			session.factions = ["Dragon Soul", "Eldritch Pact"]
			session.styles = ["Wings and Claws", "The Virus"]
			menu = load("res://scenes/menu.tscn").instantiate()
			root.add_child(menu)
			if shot.menu == "title":
				menu.cover()._show("war")
			elif shot.menu == "setup":
				menu.open_setup()
			else:
				menu.open_compendium()
				var book: Node = menu.find_children("*", "PanelContainer", true, false).filter(func(n): return n.has_method("models_shown"))[0]
				book.open("Eldritch Pact", "Models")
				book.pick("Rook Fighter")
			await wait(2.0)
		else:
			session.scenes = shot.has("rite")
			await open_match(shot.factions, shot.decks, [false, name == "07_player_view"])
			if shot.has("rite"):
				var s: GameState = world.state
				give(s, 3, 12, [shot.rite, "insight", "mend"])
				world.ui.refresh()
				world.do({"t": "card", "card": shot.rite, "to": shot.at, "section": ""})
			else:
				var a := await play_until(shot.skill, shot.seed)
				var middle: Vector3 = world.camera.home
				var actor: Vector3 = world.board.world(world.state.units[a.id].pos) if shot.near > 0.0 else middle
				world.camera.view().merge({"turn": shot.turn, "tilt": shot.tilt, "far": shot.far, "move": (Vector3(actor.x, middle.y, actor.z) - middle) * shot.near}, true)
				await wait(1.6)
				if shot.skill == "":
					var hero: UnitState = world.state.units.values().filter(func(u): return u.side == 0 and u.form == "hero")[0]
					await click(square(hero.pos.x, hero.pos.y, 0.6))
					await point(Vector2(300, 520))
					await wait(0.8)
				else:
					world.do(a)
			await wait(shot.wait)
		pointer.visible = false
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%s.jpg" % [folder, name], 0.92)
		if menu != null:
			menu.queue_free()
		else:
			while world.busy:
				await process_frame
			world.queue_free()
		await process_frame

func computers() -> void:
	session.speed = 1.8
	var factions := ["Dragon Soul", "Iron Sovereignty"]
	var styles := ["The Eye and the Dragon Fist", "Stim Mania"]
	await open_match(factions, styles, [true, true])
	var s := GameState.new_match(factions, styles, 5)
	while s.turn_number < 6:
		s.apply(ComputerPlayer.choose(s, 1, 3))
	s.events.clear()
	world.load_state(s)
	pointer.visible = false
	world._next_step()
	film(Rect2i(330, 90, 1260, 860), 10.0)
	await wait(14.0)
	await cut("computers")
