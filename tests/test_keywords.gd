extends ViewCase

const ASKED := {
	"attack": ["Attack", "damage", "red"], "attacks": ["Attack", "damage", "red"], "attacked": ["Attack", "damage", "red"],
	"ability": ["Ability", "ability", "blue"], "Abilities": ["Ability", "ability", "blue"], "ability power": ["Ability", "ability", "blue"],
	"spell": ["Spell", "spell", "orange"], "spells": ["Spell", "spell", "orange"],
	"3 HP": ["HP", "hp", "green"], "health": ["HP", "hp", "green"], "shield": ["Shield", "shield", "grey"], "2 shield": ["Shield", "shield", "grey"],
}

func hue(c: Color) -> String:
	if c.s < 0.16:
		return "grey"
	var h := c.h * 360.0
	return "red" if h < 14.0 or h > 345.0 else "orange" if h < 40.0 else "green" if h > 90.0 and h < 160.0 else "blue" if h > 200.0 and h < 245.0 else "%d" % h

func stripped(text: String) -> String:
	var out := RegEx.create_from_string("\\[color=white\\].\\[/color\\]").sub(text, "", true)
	return RegEx.create_from_string("\\[/?(color|b)[^\\]]*\\]").sub(out, "", true).replace(Keywords.SPACE, " ")

func signs_in(text: String) -> Array:
	return Keywords.WORDS.map(func(w): return w.name).filter(func(n): return Keywords.letter_of(n) in text)

func test_the_keywords_the_player_asked_for_have_their_colour_and_sign() -> void:
	for word in ASKED:
		var found := Keywords.of("Say %s now." % word)
		eq(found.size(), 1, word + " is one keyword")
		if found.is_empty():
			continue
		eq([found[0].name, found[0].sign, found[0].at, found[0].text], [ASKED[word][0], Keywords.sign_of(ASKED[word][0]), 4, word], word)
		yes(Keywords.sign_of(ASKED[word][0]).get_file().begins_with(ASKED[word][1]), "%s has the sign %s" % [word, found[0].sign])
		eq(hue(found[0].color), ASKED[word][2], word + " is " + ASKED[word][2])

func test_every_keyword_has_a_sign_of_its_own() -> void:
	var signs := {}
	for w in Keywords.WORDS:
		var file := Keywords.sign_of(w.name)
		yes(ResourceLoader.exists(file), "%s: %s" % [w.name, file])
		no(signs.has(file), w.name + " shares no sign")
		signs[file] = true
		yes(load(file).get_image().has_mipmaps(), w.name + " stays clear when it is small")
	for a in Keywords.WORDS:
		for b in Keywords.WORDS:
			if a.name < b.name:
				yes(Vector3(a.color.r - b.color.r, a.color.g - b.color.g, a.color.b - b.color.b).length() > 0.12, "%s and %s differ in colour" % [a.name, b.name])

func test_words_that_only_look_like_keywords_stay_plain() -> void:
	for text in ["The attacker dies.", "Your reaction counts.", "An interaction.", "Itemised.", "A trapdoor.", "Prune it.", "They scale up.", "Misspelled.", "Manage it."]:
		eq(Keywords.of(text), [], text)

func test_a_number_belongs_to_its_keyword() -> void:
	eq(Keywords.of("Heal a piece for 3 HP.").map(func(k): return k.text), ["3 HP"], "3 HP")
	eq(Keywords.of("Get +1 attack damage.").map(func(k): return [k.name, k.text]), [["Attack", "+1 attack damage"]], "the number beside the sword")
	eq(Keywords.of("Get +1 ability power.").map(func(k): return k.text), ["+1 ability power"], "and beside the swirl")
	eq(Keywords.of("Whoever kills it is infected by 2.").map(func(k): return k.text), ["infected by 2"], "infected by 2")
	eq(Keywords.of("+1 HP, +2 damage and 1 new shield, 2 actions, +1 mana.").map(func(k): return k.text), ["+1 HP", "+2 damage", "1 new shield", "2 actions", "+1 mana"], "all numbers")

func test_whatever_raises_the_number_beside_the_sword_calls_it_attack_damage() -> void:
	var s := GameState.blank(["Iron Sovereignty", "Dragon Soul"])
	s.add_piece(0, "King", Vector2i(4, 0))
	s.add_piece(1, "King", Vector2i(4, 7))
	var u := s.add_hero(0, "Knight", "Fighter", Vector2i(2, 2))
	u.next_bonus = 1
	var now: Array = Dossier.of(s, u, 0).sections.filter(func(x): return x.name == "Right now")[0].entries.map(func(e): return e.text)
	var texts: Array = [GameData.cards.war_cry.text, GameData.cards.war_banner.text, GameData.cards.iron_sword.text, GameData.cards.rune_might.text, Dossier.GIFT.Fighter]
	texts.append_array(now.filter(func(t): return "counted" in t))
	eq(texts.size(), 6, "all sources of attack damage")
	for t in texts:
		yes(Keywords.of(t).any(func(k): return k.name == "Attack" and k.text.ends_with("attack damage")), t)
		no(Keywords.of(t).any(func(k): return k.name == "Damage"), "no second sign for the same number: " + t)

func test_only_the_look_of_a_text_changes() -> void:
	var texts: Array = load("res://tests/test_words.gd").new().all_texts()
	var with := 0
	for t in texts:
		var rich := Keywords.dressed(t[1])
		eq(stripped(rich), stripped(t[1]), t[0])
		var names := {}
		for k in Keywords.of(RegEx.create_from_string("\\[[^\\]]*\\]").sub(t[1], "|", true)):
			names[k.name] = true
		eq(signs_in(rich).size(), names.size(), t[0] + ": every keyword has its sign")
		if not signs_in(rich).is_empty():
			with += 1
	yes(with > 120, "texts with signs: %d" % with)
	var help := Keywords.dressed("[b]HP[/b] and [color=#ff0000]attack[/color]")
	yes(help.begins_with("[b][color="), "inside of marks as well: " + help)
	yes("[lb]" in Wording.new("a [b]", 20).text, "a bracket in a plain text is no mark")

func test_a_wording_knows_its_plain_text_and_its_size() -> void:
	var w := Wording.new("Heal a piece for 3 HP.", 20)
	tree().root.add_child(w)
	w.size.x = 90
	eq(w.said, "Heal a piece for 3 HP.", "what it says")
	yes(w.get_combined_minimum_size().y > 40.0, "it wraps and is as high as its lines: %s" % w.get_combined_minimum_size())
	w.said = "Attack"
	eq(signs_in(w.text), ["Attack"], "a new text gets its signs")
	yes(w.get_combined_minimum_size().y < 40.0, "and its own height: %s" % w.get_combined_minimum_size())
	w.free()
	var line := Wording.line("The attack deals 2 damage.", 22)
	tree().root.add_child(line)
	yes(line.get_combined_minimum_size().x > 200.0, "a line is as wide as its text: %s" % line.get_combined_minimum_size())
	yes(line.get_combined_minimum_size().y < 45.0, "and one line high")
	line.free()

func test_a_sign_never_leaves_its_word() -> void:
	var w := Wording.new("At the start of your turn: 1 new shield. A King needs scales for it, and an attack deals 2 damage.", 20)
	tree().root.add_child(w)
	var shown := w.get_parsed_text()
	for wide in range(160, 400, 5):
		w.size.x = wide
		w.get_content_height()
		for i in shown.length():
			if shown.unicode_at(i) >= Keywords.FIRST_SIGN and shown.unicode_at(i) < Keywords.FIRST_SIGN + Keywords.WORDS.size():
				eq(w.get_character_line(i), w.get_character_line(i - 1), "%d wide, letter %d" % [wide, i])
	w.free()

func test_what_a_piece_carries_is_shown_in_signs_over_it() -> void:
	var w := open([IRON, ELD])
	var s := duel(IRON, ELD)
	var h := s.add_hero(0, "Pawn", "Fighter", sq("d4"))
	h.items = ["iron_sword"]
	h.slots = ["rune_might", "spike_trap"]
	h.infection = 2
	h.next_bonus = 1
	var foe := s.add_hero(1, "Pawn", "Fighter", sq("d6"))
	foe.slots = ["spore_sac"]
	set_up(w, s)
	eq(w.ui.overlay.notes_of(h).map(func(n): return [n.sign, n.text]), [["Infection", "2/5"], ["Attack", "+1"], ["Item", ""], ["Rune", ""], ["Trap", ""]], "own piece")
	eq(w.ui.overlay.notes_of(foe), [], "the trap of the enemy stays secret")
	close(w)

func test_a_card_that_stops_an_attack_tells_what_still_hits() -> void:
	for card in ["counter_sigil", "emp"]:
		var s := duel()
		var h := s.add_hero(1, "Pawn", "Tanker", sq("d6"))
		h.slots = [card]
		s.add_hero(0, "Pawn", "Archer", sq("d4"))
		var hp := h.hp
		yes(use(s, s.unit_at(sq("d4")), "railgun", h.pos), card)
		eq(h.hp, hp - 2, card + ": an ability still hits")
		yes("Abilities still hit." in GameData.card_text(card, IRON), card + " says so: " + GameData.card_text(card, IRON))

func test_every_card_text_fits_its_card() -> void:
	for f in GameData.FACTIONS:
		for card in GameData.cards:
			if not GameData.cards[card].faction in ["", f]:
				continue
			var v := CardView.new(card, f)
			tree().root.add_child(v)
			var words: Wording = v.find_children("*", "RichTextLabel", true, false)[0]
			eq(words.said, GameData.card_text(card, f), card + " says its text")
			yes(words.get_content_height() <= words.size.y + 1.0, "%s of %s: %d in %d" % [card, f, words.get_content_height(), words.size.y])
			yes(words.letters >= 17, "%s of %s can be read: %d" % [card, f, words.letters])
			v.free()

func test_keywords_have_signs_wherever_the_game_explains_something() -> void:
	var w := open([IRON, DRG])
	var s := duel(IRON, DRG)
	var h := s.add_hero(0, "Queen", "Fighter", sq("d4"))
	set_up(w, s)
	w.click_cell(h.pos)
	var shown := func(n: Node, part: String) -> bool:
		return n.find_children("*", "RichTextLabel", true, false).any(func(l): return l is Wording and part in l.said and not signs_in(l.text).is_empty())
	yes(shown.call(w.ui.panel, "The next attack deals"), "piece panel")
	var row: Control = w.ui.panel.find_children("*", "PanelContainer", true, false).filter(func(r): return "action" in r.tooltip_text)[0]
	var tip: Object = row.call("_make_custom_tooltip", row.tooltip_text)
	yes(tip is Wording and not signs_in(tip.text).is_empty(), "tip at the mouse")
	yes(tip.get_combined_minimum_size().x > 100.0, "with a size: %s" % tip.get_combined_minimum_size())
	tip.free()
	close(w)
	var c := Coach.new()
	tree().root.add_child(c)
	c.refresh(IRON, 1, [], true)
	yes(shown.call(c, "Every move, attack, card or ability costs one"), "first steps")
	c.free()
	var help := HelpPanel.new()
	tree().root.add_child(help)
	for i in HelpPanel.PAGES.size():
		help.show_page(i)
		var page: RichTextLabel = help.find_children("*", "RichTextLabel", true, false).filter(func(l): return not l is Wording)[0]
		eq(signs_in(page.text).is_empty(), HelpPanel.PAGES[i][0] in ["Controls", "Land"], "help: " + HelpPanel.PAGES[i][0])
		yes(page.get_content_height() <= page.size.y + 1.0 or not page.is_inside_tree() or page.size.y < 50.0, "it fits: %s %d in %d" % [HelpPanel.PAGES[i][0], page.get_content_height(), page.size.y])
	help.free()
