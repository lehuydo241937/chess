## The server of Chess War: takes in players over WebSocket and hands what they say to the Lobby.
## godot --headless --path <folder made by server/pack.sh> -s serve.gd -- [--port=8798] [--bind=*]
extends SceneTree

const PORT := 8798
const PLAYERS := 300
const LARGEST := 4096       ## bytes: a player never has more to say at once
const TALKATIVE := 40       ## messages in one second are too many
const GREETING := 10.0      ## seconds to finish the handshake
const IDLE := 60.0          ## seconds without a room or a match
const ALIVE := 10.0         ## seconds between two signs of life

class Player:
	var socket := WebSocketPeer.new()
	var age := 0.0   ## seconds without a room or a match
	var said := 0    ## messages in this second

var _door := TCPServer.new()
var _players := {}  ## number -> Player
var _next := 1
var _lobby := Lobby.new()
var _second := 0.0
var _report := 0.0

func _initialize() -> void:
	Engine.max_fps = 30
	var port := int(_option("port", str(PORT)))
	var problem := _door.listen(port, _option("bind", "*"))
	if problem != OK:
		printerr("Cannot listen on port %d: %s" % [port, error_string(problem)])
		quit(1)
		return
	_lobby.send = _send
	print("Chess War server, rules %s, port %d" % [Wire.version(), port])

func _option(name: String, usual: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % name):
			return a.trim_prefix("--%s=" % name)
	return usual

func _process(delta: float) -> bool:
	while _door.is_connection_available():
		_let_in(_door.take_connection())
	_second += delta
	var new_second := _second >= 1.0
	for who in _players.keys():
		var p: Player = _players[who]
		if new_second:
			p.said = 0
		_listen_to(who, p, delta)
	if new_second:
		_lobby.tick(_second)
		_second = 0.0
	_report += delta
	if _report > 3600.0:
		_report = 0.0
		print("%d players, %d matches" % [_players.size(), _lobby.matches().size()])
	return false

func _let_in(line: StreamPeerTCP) -> void:
	if _players.size() >= PLAYERS:
		line.disconnect_from_host()
		return
	var p := Player.new()
	p.socket.inbound_buffer_size = LARGEST * 4
	p.socket.outbound_buffer_size = 1 << 18
	p.socket.max_queued_packets = 64
	p.socket.heartbeat_interval = ALIVE
	if p.socket.accept_stream(line) == OK:
		_players[_next] = p
		_next += 1

func _listen_to(who: int, p: Player, delta: float) -> void:
	p.socket.poll()
	p.age = 0.0 if _lobby.is_busy(who) else p.age + delta
	match p.socket.get_ready_state():
		WebSocketPeer.STATE_CONNECTING:
			if p.age > GREETING:
				_players.erase(who)
		WebSocketPeer.STATE_OPEN:
			while p.socket.get_available_packet_count() > 0:
				var bytes := p.socket.get_packet()
				p.said += 1
				if bytes.size() > LARGEST or p.said > TALKATIVE:
					p.socket.close(1008, "Too much")
					return
				_lobby.hear(who, Wire.read(bytes))
			if p.age > IDLE:
				p.socket.close(1000, "Idle")
		WebSocketPeer.STATE_CLOSED:
			_players.erase(who)
			_lobby.leave(who)

func _send(who: int, m: Dictionary) -> void:
	if _players.has(who):
		_players[who].socket.send(Wire.pack(m))
