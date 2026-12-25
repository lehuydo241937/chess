## The real line to the server: a WebSocket.
class_name SocketLine
extends RefCounted

const ALIVE := 10.0  ## seconds between two signs of life

var _socket := WebSocketPeer.new()

func _init(address: String) -> void:
	_socket.inbound_buffer_size = 1 << 20
	_socket.heartbeat_interval = ALIVE
	if _socket.connect_to_url(address) != OK:
		push_warning("Not an address: " + address)

func is_open() -> bool:
	return _socket.get_ready_state() == WebSocketPeer.STATE_OPEN

func is_dead() -> bool:
	return _socket.get_ready_state() == WebSocketPeer.STATE_CLOSED

func poll() -> Array:
	_socket.poll()
	var out: Array = []
	while _socket.get_available_packet_count() > 0:
		var m := Wire.unpack(_socket.get_packet())
		if not m.is_empty():
			out.append(m)
	return out

func send(m: Dictionary) -> void:
	_socket.send(var_to_bytes(m))

func close() -> void:
	_socket.close()
