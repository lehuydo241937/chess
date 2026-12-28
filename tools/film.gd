extends SceneTree

const POINTER := [Vector2(0, 0), Vector2(0, 40), Vector2(10, 31), Vector2(17, 47), Vector2(24, 44), Vector2(17, 28), Vector2(30, 28)]
const SCENES := ["undo", "piece_info", "free_move", "king", "no_use", "decks", "computers", "reports"]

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
