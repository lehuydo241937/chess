## The short hints for somebody who plays a faction for the first time.
extends ViewCase

func test_the_first_match_explains_itself() -> void:
	Session.known = []
	var w := open([IRON, DRG], [false, true])
	yes(w.ui.coach.visible, "it is there")
	yes("2 actions" in w.ui.coach.text(), "turn 1: " + w.ui.coach.text())
	var first := w.ui.coach.text()
	w.state.turn_number = 2
	w.ui.refresh()
	no(w.ui.coach.text() == first, "turn 2 has something else to say")
	w.ui.coach.dismiss()
	w.state.turn_number = 3
	w.ui.refresh()
	no(w.ui.coach.visible, "closed is closed")
	close(w)

func test_the_hint_does_not_cover_the_own_tag() -> void:
	for known in [[], [ELD]]:
		Session.known = known
		var w := open([IRON, DRG], [false, true])
		for i in 3:
			await tree().process_frame
		var box: Rect2 = w.ui.coach.get_global_rect()
		var tag: Rect2 = w.ui._plates[0].get_global_rect()
		yes(box.end.y <= tag.position.y, "it ends above it: %s and %s" % [box, tag])
		yes(box.size.y < 260.0, "no higher than its text: %s" % box.size.y)
		close(w)

func test_a_new_faction_only_explains_its_plan() -> void:
	Session.known = [IRON]
	var w := open([ELD, DRG], [false, true])
	eq(w.ui.coach.text(), Coach.PLAN[ELD], "the plan at once")
	w.state.turn_number = 2
	w.ui.refresh()
	no(w.ui.coach.visible, "and nothing more")
	close(w)

func test_who_knows_the_faction_is_left_alone() -> void:
	Session.known = [IRON]
	var w := open([IRON, DRG], [false, true])
	no(w.ui.coach.visible, "no hints")
	close(w)
	Session.known = []
	w = open([IRON, DRG], [true, true])
	no(w.ui.coach.visible, "nor for the computer")
	close(w)

func test_a_finished_match_makes_a_faction_known() -> void:
	Session.known = []
	Session.unlocked = [IRON]
	Session.finish_match([IRON])
	eq(Session.known, [IRON], "known")
	Session.finish_match([IRON])
	eq(Session.known, [IRON], "only once")

func test_what_is_known_is_saved() -> void:
	var file := "user://test_known.cfg"
	Session.known = [IRON, ELD]
	Session.level = 2
	Session.write(file)
	Session.known = []
	Session.level = 0
	Session.read(file)
	eq(Session.known, [IRON, ELD], "read again")
	eq(Session.level, 2, "and the strength")
	# A save from before: whoever has opened a faction knows the one before it.
	var old := ConfigFile.new()
	old.set_value("progress", "unlocked", [IRON, ELD])
	old.save(file)
	Session.read(file)
	eq(Session.known, [IRON], "from an old save")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	Session.known = []
	Session.unlocked = [IRON]
	Session.level = 0
