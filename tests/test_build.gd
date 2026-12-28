extends TestCase

const SMALLEST_ICON := 50000
const GAMES := ["res://build/ChessWar.exe", "res://build/itch/ChessWar.exe"]

func room_for_the_icon(path: String) -> int:
	var head := FileAccess.open(path, FileAccess.READ).get_buffer(4096)
	for i in range(0, head.size() - 20, 4):
		if head.slice(i, i + 5).get_string_from_ascii() == ".rsrc":
			return head.decode_u32(i + 16)
	return 0

func test_a_finished_game_has_its_icon() -> void:
	for path in GAMES.filter(FileAccess.file_exists):
		yes(room_for_the_icon(path) >= SMALLEST_ICON, "%s has its icon" % path)
