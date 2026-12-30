extends TestCase

const STORE := "user://test_server"
const KNOCK := "GET / HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nSec-WebSocket-Version: 13\r\n\r\n"

var pid := 0
var port := 0

func start() -> void:
	port = 20000 + randi() % 20000
	var words := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "server/serve.gd", "--", "--port=%d" % port, "--bind=127.0.0.1", "--matches=" + ProjectSettings.globalize_path(STORE)]
	pid = OS.create_process(OS.get_executable_path(), words)

func stop() -> void:
	OS.kill(pid)
	for f in DirAccess.get_files_at(STORE) if DirAccess.dir_exists_absolute(STORE) else []:
		DirAccess.remove_absolute(STORE.path_join(f))
	DirAccess.remove_absolute(STORE)

func rest(seconds: float) -> void:
	await (Engine.get_main_loop() as SceneTree).create_timer(seconds).timeout

func line() -> WebSocketPeer:
	for i in 60:
		var w := WebSocketPeer.new()
		w.connect_to_url("ws://127.0.0.1:%d" % port)
		for k in 60:
			w.poll()
			if w.get_ready_state() != WebSocketPeer.STATE_CONNECTING:
				break
			await rest(0.02)
		if w.get_ready_state() == WebSocketPeer.STATE_OPEN:
			return w
		await rest(0.2)
	return null

func answer(w: WebSocketPeer, m: Dictionary, patience := 10.0) -> float:
	var began := Time.get_ticks_msec()
	w.send(var_to_bytes(m))
	while Time.get_ticks_msec() - began < patience * 1000.0:
		w.poll()
		if w.get_available_packet_count() > 0:
			w.get_packet()
			return (Time.get_ticks_msec() - began) / 1000.0
		await rest(0.01)
	return patience

func test_reports_of_a_stranger_do_not_stop_the_others() -> void:
	start()
	var bad: WebSocketPeer = await line()
	var good: WebSocketPeer = await line()
	yes(bad != null and good != null, "the server runs")
	if bad != null and good != null:
		for i in 15:
			var id := Crypto.new().generate_random_bytes(16).hex_encode()
			var text := '{"id":"%s","mode":"pve","moves":[%s{}]}' % [id, "{},".repeat(690000)]
			bad.send(var_to_bytes({"t": "report", "id": id, "data": text.to_utf8_buffer().compress(FileAccess.COMPRESSION_DEFLATE)}))
			bad.poll()
		await rest(0.1)
		var took: float = await answer(good, {"t": "play", "version": "x"})
		yes(took < 1.0, "somebody else is answered at once, not after %.1f seconds" % took)
	stop()

func test_whoever_ignores_the_goodbye_is_cut_off() -> void:
	start()
	var other: WebSocketPeer = await line()
	yes(other != null, "the server runs")
	var raw := StreamPeerTCP.new()
	raw.connect_to_host("127.0.0.1", port)
	while raw.get_status() == StreamPeerTCP.STATUS_CONNECTING:
		raw.poll()
		await rest(0.02)
	raw.put_data(KNOCK.to_ascii_buffer())
	await rest(0.5)
	for i in 60:
		raw.put_data(PackedByteArray([0x82, 0x81, 0, 0, 0, 0, 1]))
	var began := Time.get_ticks_msec()
	while raw.get_status() == StreamPeerTCP.STATUS_CONNECTED and Time.get_ticks_msec() - began < 8000:
		raw.poll()
		if raw.get_available_bytes() > 0:
			raw.get_data(raw.get_available_bytes())
		await rest(0.05)
	yes(raw.get_status() != StreamPeerTCP.STATUS_CONNECTED, "the place is free again")
	stop()

func hears(w: WebSocketPeer, what: String, patience := 5.0) -> Dictionary:
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < patience * 1000.0:
		w.poll()
		while w.get_available_packet_count() > 0:
			var m := Wire.unpack(w.get_packet())
			if m.t == what or what == "":
				return m
		await rest(0.01)
	return {}

func test_whoever_leaves_has_given_up_and_whoever_is_cut_off_has_not() -> void:
	start()
	for on_purpose in [true, false]:
		var a: WebSocketPeer = await line()
		var b: WebSocketPeer = await line()
		var wish := {"t": "play", "want": "open", "version": Wire.version(), "faction": IRON, "style": "Technology Advancing", "time": 0}
		a.send(var_to_bytes(wish))
		var code: String = (await hears(a, "wait")).get("code", "")
		b.send(var_to_bytes(wish.merged({"want": "join", "code": code}, true)))
		var token: String = (await hears(b, "start")).get("token", "")
		yes(token != "" and (await hears(a, "start")).has("side"), "they play")
		if on_purpose:
			b.send(var_to_bytes({"t": "quit"}))
			b.close()
			b.poll()
		else:
			b.close(-1)
			b = null
		var told: Dictionary = await hears(a, "")
		eq([told.get("t"), told.get("why", "")], ["over", "gave up"] if on_purpose else ["away", ""], "left on purpose: %s" % on_purpose)
		if not on_purpose:
			var c: WebSocketPeer = await line()
			c.send(var_to_bytes({"t": "back", "token": token}))
			yes((await hears(c, "start")).get("again"), "back again")
			eq((await hears(a, "")).get("t"), "here", "the other is told")
			c.close()
			c.poll()
			eq((await hears(a, "")).get("t"), "away", "a line too slow to come back is no surrender")
		a.close()
		a.poll()
	stop()

func test_the_server_is_locked_in() -> void:
	var run := FileAccess.get_file_as_string("res://server/run.sh")
	for must in ["--internal", "gateway_mode_ipv4=isolated", "--cap-drop ALL", "--read-only", "no-new-privileges", "--pids-limit", "--memory", "enable_ip_masquerade=false", "-p 127.0.0.1:8798:8798"]:
		yes(must in run, "run.sh: " + must)
	eq(run.count(":8798:8798"), 1, "only the gate has a door")
	var gate := FileAccess.get_file_as_string("res://server/gate.conf")
	for must in ["limit_conn lines", "limit_req zone=knocks", "real_ip_header X-Forwarded-For", "access_log off"]:
		yes(must in gate, "gate.conf: " + must)
	yes("gate.conf" in FileAccess.get_file_as_string("res://server/pack.sh"), "and it is packed")
