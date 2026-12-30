extends ViewCase

const FOLDER := "user://test_reports"
const STORE := "user://test_matches"

class Line extends RefCounted:
	var sent: Array = []
	var answers: Array = []
	var open := true
	var dead := false
	func is_open() -> bool: return open
	func is_dead() -> bool: return dead
	func poll() -> Array:
		var out := answers
		answers = []
		return out
	func send(m: Dictionary) -> void: sent.append(m)
	func close() -> void: pass

var lines: Array = []
var is_on := true

func box() -> Reporter:
	wipe(FOLDER)
	var b := Reporter.new()
	b.folder = FOLDER
	b.enabled = func() -> bool: return is_on
	b.make_line = func() -> RefCounted:
		lines.append(Line.new())
		return lines[-1]
	b.step(Reporter.REST + 0.1)
	return b

func wipe(folder: String) -> void:
	for f in DirAccess.get_files_at(folder) if DirAccess.dir_exists_absolute(folder) else []:
		DirAccess.remove_absolute(folder.path_join(f))
	DirAccess.remove_absolute(folder)

func done(b: Reporter) -> void:
	b.free()
	wipe(FOLDER)

func files(folder := FOLDER) -> int:
	return DirAccess.get_files_at(folder).size() if DirAccess.dir_exists_absolute(folder) else 0

func report(more := {}) -> Dictionary:
	var s := GameState.new_match([IRON, DRG], [GameData.styles(IRON)[0], GameData.styles(DRG)[0]], 5)
	var l := MatchLog.new(s, {"mode": "pve", "seed": 5, "by": ["person", "computer"]})
	var a := {"t": "move", "id": s.unit_at(sq("e2")).id, "to": sq("e4")}
	l.before(s, a)
	s.apply(a)
	l.after(s, a, s.events)
	return l.report(s, "left").merged(more, true)

func test_a_report_is_kept_until_it_has_arrived() -> void:
	var b := box()
	var r := report()
	b.hold(r)
	b.finish()
	eq(files(), 1, "written down first")
	b.step(0.1)
	b.step(0.1)
	eq([lines[0].sent[0].t, lines[0].sent[0].id], ["report", r.id], "sent")
	eq(files(), 1, "still there")
	lines[0].answers = [{"t": "got", "id": r.id}]
	b.step(0.1)
	eq(files(), 0, "gone once it has arrived")
	done(b)

func test_without_a_connection_it_is_tried_again() -> void:
	var b := box()
	b.hold(report())
	b.finish()
	b.step(0.1)
	lines[0].open = false
	lines[0].dead = true
	b.step(0.1)
	eq(files(), 1, "not lost")
	b.step(1.0)
	eq(lines.size(), 1, "not at once")
	b.step(Reporter.PAUSE + 1.0)
	eq(lines.size(), 2, "but later")
	done(b)

func test_what_an_earlier_start_has_left_is_sent() -> void:
	var b := box()
	b.hold(report())
	b.free()
	var c := Reporter.new()
	c.folder = FOLDER
	c.enabled = func() -> bool: return true
	c.make_line = func() -> RefCounted:
		lines.append(Line.new())
		return lines[-1]
	c.step(0.1)
	eq(lines.size(), 0, "not in the first moment")
	c.step(Reporter.REST + 0.1)
	c.step(0.1)
	c.step(0.1)
	eq(lines[-1].sent.size(), 1, "a match that was cut off arrives at the next start")
	done(c)

func start() -> Reporter:
	var b := Reporter.new()
	b.folder = FOLDER
	b.enabled = func() -> bool: return true
	b.make_line = func() -> RefCounted:
		lines.append(Line.new())
		return lines[-1]
	return b

func test_a_match_without_internet_is_sent_at_a_later_start_with_internet() -> void:
	var b := box()
	var r := report()
	b.hold(r)
	b.finish()
	b.free()
	for again in 2:
		b = start()
		b.step(Reporter.REST + 0.1)
		lines[-1].open = false
		lines[-1].dead = true
		b.step(0.1)
		b.free()
		eq(files(), 1, "start %d without internet: it is kept" % (again + 1))
	b = start()
	b.step(Reporter.REST + 0.1)
	b.step(0.1)
	eq(Archive.unpacked(lines[-1].sent[0].data).moves.size(), r.moves.size(), "with internet the whole report is sent")
	lines[-1].answers = [{"t": "got", "id": r.id}]
	b.step(0.1)
	eq(files(), 0, "and only then it is deleted")
	done(b)

func test_a_line_that_never_answers_loses_nothing() -> void:
	var b := box()
	b.hold(report())
	b.finish()
	b.step(0.1)
	b.step(0.1)
	eq(lines[0].sent.size(), 1, "sent into nowhere")
	b.step(Reporter.PATIENCE + 1.0)
	eq(files(), 1, "kept")
	b.step(Reporter.PAUSE + 1.0)
	b.step(0.1)
	eq(lines[-1].sent.size(), 1, "and sent again")
	done(b)

func test_a_server_without_room_is_asked_again_later() -> void:
	var b := box()
	var r := report()
	b.hold(r)
	b.finish()
	b.step(0.1)
	b.step(0.1)
	lines[0].answers = [{"t": "no", "why": "full", "id": r.id}]
	b.step(0.1)
	eq(files(), 1, "kept")
	b.step(1.0)
	eq(lines.size(), 1, "not at once")
	b.step(Reporter.PAUSE + 1.0)
	eq(lines.size(), 2, "but later")
	done(b)

func test_what_the_server_cannot_read_is_not_sent_for_ever() -> void:
	var b := box()
	var r := report()
	b.hold(r)
	b.finish()
	b.step(0.1)
	b.step(0.1)
	lines[0].answers = [{"t": "no", "why": "report", "id": r.id}]
	b.step(0.1)
	eq(files(), 0, "it would never be taken")
	done(b)

func test_closing_the_game_while_it_writes_does_not_break_the_saved_report() -> void:
	var b := box()
	var r := report()
	b.hold(r)
	eq(Array(DirAccess.get_files_at(FOLDER)), [r.id + ".json"], "nothing half written stays")
	b.free()
	var half := FileAccess.open(FOLDER.path_join(r.id + ".part"), FileAccess.WRITE)
	half.store_string("{\"id\": ")
	half.close()
	b = start()
	b.step(Reporter.REST + 0.1)
	b.step(0.1)
	eq(Archive.unpacked(lines[-1].sent[0].data).id, r.id, "the last whole one is sent")
	eq(files(), 1, "the half one is gone")
	b.free()
	DirAccess.rename_absolute(FOLDER.path_join(r.id + ".json"), FOLDER.path_join(r.id + ".part"))
	b = start()
	b.step(Reporter.REST + 0.1)
	b.step(0.1)
	eq(Archive.unpacked(lines[-1].sent[0].data).id, r.id, "one that only missed its last step is sent too")
	done(b)

func test_a_match_is_saved_after_every_move() -> void:
	wipe(FOLDER)
	var own: Reporter = Online.get_parent().get_node("Reports")
	var before := [own.folder, own.enabled, own.make_line]
	own.folder = FOLDER
	own.enabled = func() -> bool: return true
	own.make_line = func() -> RefCounted: return Line.new()
	var w := open([IRON, DRG])
	w.do({"t": "move", "id": w.state.unit_at(sq("e2")).id, "to": sq("e4")})
	eq(files(), 1, "in the middle of the first turn")
	w.do({"t": "move", "id": w.state.unit_at(sq("d2")).id, "to": sq("d4")})
	var kept: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FOLDER.path_join(DirAccess.get_files_at(FOLDER)[0])))
	eq([kept.moves.size(), kept.result.how], [2, "left"], "every move, if the game breaks off now")
	close(w)
	own.folder = before[0]
	own.enabled = before[1]
	own.make_line = before[2]
	own._waiting = {}
	wipe(FOLDER)

func test_a_running_match_is_sent_again_with_every_turn() -> void:
	var b := box()
	var r := report()
	b.hold(r)
	b.step(0.1)
	b.step(0.1)
	b.hold(r.merged({"turns": 2}, true))
	lines[0].answers = [{"t": "got", "id": r.id}]
	b.step(0.1)
	eq(files(), 1, "the newer one has not arrived yet")
	b.step(0.1)
	b.step(0.1)
	var last: Dictionary = lines[-1].sent[-1]
	eq(int(Archive.unpacked(last.data).turns), 2, "the newer one follows")
	lines[-1].answers = [{"t": "got", "id": r.id}]
	b.step(0.1)
	eq(files(), 1, "and stays while the match goes on")
	b.finish()
	done(b)

func test_nothing_is_written_or_sent_when_it_is_turned_off() -> void:
	is_on = false
	var b := box()
	b.hold(report())
	b.step(5.0)
	eq([files(), lines.size()], [0, 0], "nothing leaves the game")
	done(b)
	eq(Online.get_parent().get_node("Reports").enabled.call(), false, "and never in tests")

func test_the_archive_keeps_a_report() -> void:
	wipe(STORE)
	var a := Archive.new(STORE)
	var r := report()
	eq(a.answer({"t": "report", "id": r.id, "data": Archive.packed(r)}), {"t": "got", "id": r.id}, "taken")
	var kept: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(STORE.path_join(r.id + ".json")))
	eq([kept.id, kept.moves.size(), kept.moves[0].text, kept.sides[1].faction, kept.pieces.Black.size()], [r.id, 1, "Pawn e2 to e4", DRG, 16], "with all it said")
	yes(kept.received > 1700000000, "and when it came")
	a.answer({"t": "report", "id": r.id, "data": Archive.packed(r.merged({"turns": 9}, true))})
	eq(files(STORE), 1, "a newer one takes the place of the older")
	wipe(STORE)

func test_the_archive_takes_no_nonsense() -> void:
	wipe(STORE)
	var a := Archive.new(STORE)
	var r := report()
	for bad in [{}, {"id": 5}, {"id": "../../evil", "data": Archive.packed(r)}, {"id": r.id, "data": "text"}, {"id": r.id, "data": PackedByteArray([1, 2, 3])},
			{"id": r.id, "data": "[1,2]".to_utf8_buffer().compress(FileAccess.COMPRESSION_DEFLATE)}, {"id": "0".repeat(32), "data": Archive.packed(r)},
			{"id": r.id, "data": Archive.packed(r.merged({"mode": "online"}, true))}]:
		eq(a.answer({"t": "report"}.merged(bad)).t, "no", "refused: %s" % str(bad).left(60))
	eq(files(STORE), 0, "nothing was written")
	var odd := r.duplicate(true)
	odd.secret = "x"
	odd.game = "v".repeat(5000)
	odd.moves[0].text = 7
	a.answer({"t": "report", "id": r.id, "data": Archive.packed(odd)})
	var kept: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(STORE.path_join(r.id + ".json")))
	no(kept.has("secret"), "only what belongs there")
	eq([kept.game.length(), kept.moves[0].text], [Archive.LONGEST, ""], "and nothing too long or of another kind")
	wipe(STORE)

func test_the_archive_does_not_unpack_everything() -> void:
	for text in ["[%s0]" % "{},".repeat(690000), "[%s0]" % "0,".repeat(1000000), "[%s0]" % "[],".repeat(60000), '["%s"]' % "x".repeat(1 << 20)]:
		eq(Archive.unpacked(text.to_utf8_buffer().compress(FileAccess.COMPRESSION_DEFLATE)), null, "too much: %s" % text.left(12))
	var large := report()
	var some: Dictionary = large.moves[0]
	large.moves = range(2000).map(func(_i): return some)
	yes(Archive.unpacked(Archive.packed(large)) is Dictionary, "but far more than the longest match")

func test_reports_take_only_a_little_of_the_time() -> void:
	wipe(STORE)
	var a := Archive.new(STORE)
	var said := []
	for i in 400:
		var r := report()
		r.moves = range(1500).map(func(_i): return r.moves[0]) if r.moves.size() == 1 else r.moves
		said.append(a.answer({"t": "report", "id": r.id, "data": Archive.packed(r)}).get("why", "got"))
		if said[-1] == "full":
			break
	eq(said[-1], "full", "then they have to wait")
	yes(said.size() > 2, "some are read: %d" % said.size())
	a.rest(30.0)
	var late := report()
	eq(a.answer({"t": "report", "id": late.id, "data": Archive.packed(late)}).t, "got", "later there is time again")
	wipe(STORE)

func test_strangers_leave_room_for_the_matches_of_the_server() -> void:
	wipe(STORE)
	var a := Archive.new(STORE)
	a.per_hour = 1
	var said := []
	for i in 2:
		var r := report()
		said.append(a.answer({"t": "report", "id": r.id, "data": Archive.packed(r)}).get("why", "got"))
	eq(said, ["got", "full"], "enough from outside for this hour")
	yes(a.keep(report()), "the server still writes down its own")
	a = Archive.new(STORE)
	a.room = Archive.FOR_MATCHES
	var r := report()
	eq(a.answer({"t": "report", "id": r.id, "data": Archive.packed(r)}).why, "full", "the last space is not for strangers")
	yes(a.keep(report()), "but for the matches of the server")
	wipe(STORE)

func test_the_archive_can_be_full() -> void:
	wipe(STORE)
	var a := Archive.new(STORE)
	a.room = 1000
	var large := report()
	eq(a.answer({"t": "report", "id": large.id, "data": Archive.packed(large)}).why, "full", "no space")
	a = Archive.new(STORE)
	a.per_hour = 2
	var said := []
	for i in 3:
		var r := report()
		said.append(a.answer({"t": "report", "id": r.id, "data": Archive.packed(r)}).get("why", "got"))
	eq(said, ["got", "got", "full"], "not more than so many in an hour")
	wipe(STORE)

func seen(w: MatchMonitor) -> Array:
	var got: Array = []
	w.reported.connect(func(r, over): got.append([r, over]))
	return got

func test_a_match_against_the_computer_reports_every_turn_and_its_end() -> void:
	var w := open([IRON, DRG], [false, true])
	var got := seen(w)
	w.do({"t": "move", "id": w.state.unit_at(sq("e2")).id, "to": sq("e4")})
	eq(got.size(), 0, "nothing in the middle of a turn")
	w.do({"t": "end"})
	for i in 60:
		await tree().process_frame
		if w.may_act():
			break
	yes(got.size() >= 2, "both turns: %d" % got.size())
	var r: Dictionary = got[-1][0]
	eq([r.mode, r.sides[0].by, r.sides[1].by, r.result.how, got[-1][1]], ["pve", "person", "computer", "left", false], "how it stands")
	eq(r.moves[0].text, "Pawn e2 to e4", "with the moves")
	yes(r.moves.any(func(m): return m.side == "Black"), "of both sides")
	w.state.winner = 0
	w._next_step()
	eq([got[-1][0].result.finished, got[-1][0].result.winner, got[-1][1]], [true, "White", true], "and the end")
	close(w)

func test_a_match_that_is_left_is_reported() -> void:
	var w := open([IRON, DRG])
	var got := seen(w)
	w.do({"t": "move", "id": w.state.unit_at(sq("e2")).id, "to": sq("e4")})
	close(w)
	eq([got.size(), got[0][0].mode, got[0][0].result.how, got[0][1]], [1, "local", "left", true], "somebody went away")
	w = open([IRON, DRG])
	got = seen(w)
	close(w)
	eq(got.size(), 0, "a match without a single move is none")

func test_undo_takes_moves_out_of_the_report() -> void:
	var w := open([IRON, DRG], [false, true])
	var got := seen(w)
	w.do({"t": "move", "id": w.state.unit_at(sq("e2")).id, "to": sq("e4")})
	w.undo()
	w.do({"t": "move", "id": w.state.unit_at(sq("d2")).id, "to": sq("d4")})
	close(w)
	eq([got[-1][0].moves.size(), got[-1][0].moves[0].text, got[-1][0].undos], [1, "Pawn d2 to d4", 1], "only what counted")

func test_the_settings_say_what_is_sent_and_turn_it_off() -> void:
	var p := SettingsPanel.new()
	tree().root.add_child(p)
	var b: CheckButton = p.find_children("*", "CheckButton", true, false).filter(func(x): return x.text == "Send match reports")[0]
	yes(b.button_pressed, "on at first")
	yes(b.tooltip_text.contains("Nothing about you"), "it says what is sent")
	b.button_pressed = false
	eq(Session.reports, false, "off")
	Session.reports = true
	p.free()

func test_a_new_player_is_told_before_the_first_match() -> void:
	var known := Session.known
	Session.known = []
	var m: MainMenu = load("res://scenes/menu.tscn").instantiate()
	tree().root.add_child(m)
	yes(m.report_note() != null and m.report_note().text.contains("sent"), "a line on the title")
	var behind := m.report_note().get_theme_stylebox("normal") as StyleBoxFlat
	yes(behind != null and behind.bg_color.a > 0.75 and behind.bg_color.v < 0.2, "on a dark ground, so that it can be read on every cover")
	Session.known = [IRON]
	m.open_title()
	eq(m.report_note(), null, "gone after the first match")
	Session.known = known
	m.free()

func test_the_page_of_the_matches_never_measures_an_empty_list() -> void:
	var page := FileAccess.get_file_as_string("res://tools/matches.html")
	var bare := RegEx.create_from_string("Math\\.(max|min)\\(\\.\\.\\.[^)]*")
	eq(bare.search_all(page).map(func(m): return m.get_string()), [], "every largest and smallest number has a value to start from")
