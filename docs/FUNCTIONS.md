# The functions of the game

What the game can do, one entry for each function: what it is, what it does, where it is in the code, and
which tests watch it. The code follows this note. `docs/STRUCTURE.md` says how the parts work together.

- **A change of the code comes with a change here.** New function: new entry, or a name added to
  **Where**. Moved, renamed or removed: the entry changes with it, in the same commit.
- **Where** names the file and then its functions. Every script and every public function (a name without
  `_` in front) must be in here. `tests/test_notes.gd` compares both sides and fails if they differ.
- A script does only what its entries say. If something new fits none of them, write the entry first.

## The rules of a match

### A match
- **What:** Everything there is to know about a match, without any picture.
- **Does:** Holds board, pieces, players, land, scrap, turn and luck. Starts a match, and copies it for the computer, for Undo and for one player's eyes.
- **Where:** `scripts/core/game_state.gd` `blank` `new_match` `clone` `clone_light` `clone_seen_by`; `scripts/core/player_state.gd` `copy`; `scripts/core/unit_state.gd` `copy`
- **Tests:** `test_chess.gd`, `test_random_play.gd`

### Actions
- **What:** The one door through which a match changes.
- **Does:** Lists what the side to move may do, checks an action, carries it out and writes down every change as an event.
- **Where:** `scripts/core/game_state.gd` `actions` `apply` `ev` `can_act` `can_move` `can_go_on`
- **Tests:** `test_chess.gd`, `test_random_play.gd`, `test_effects_a.gd`

### Movement and attack patterns
- **What:** How each piece and each hero moves and strikes.
- **Does:** Gives the squares a piece can go to or hit, with castling, taking in passing, shooting and pieces of several squares. Says who would be hit.
- **Where:** `scripts/movements.gd` `forward` `move_pattern` `attack_pattern` `is_ranged` `is_rooted` `reaches` `strikes_with_body` `options` `taken_in_passing` `by_square` `victims`; `scripts/core/game_state.gd` `step_to`
- **Tests:** `test_chess.gd`, `test_moves.gd`, `test_big_pieces.gd`

### The board as a grid
- **What:** Who stands where.
- **Does:** Finds the piece on a square, free squares, distances, and room for large pieces. Puts pieces down, lets them grow and shrink.
- **Where:** `scripts/core/game_state.gd` `unit_at` `cells_of` `is_free` `fits` `room_for` `grow` `shrink` `dist` `unit_dist` `units_dist` `near` `free_cells_around` `random_free_cell` `home_cell_near` `place` `rebuild_grid`
- **Tests:** `test_big_pieces.gd`

### Pieces and heroes
- **What:** A piece with class, HP, items and state.
- **Does:** Adds pieces to a match, makes heroes out of them, and says what kind of piece it is and what it is called.
- **Where:** `scripts/core/game_state.gd` `add_piece` `add_hero` `make_hero` `is_host` `has_aether` `max_hp_of` `damage_of` `refresh_hp` `refresh_heroes`; `scripts/core/unit_state.gd` `is_king` `is_token` `is_heroic` `is_bare_king` `can_be_infected` `config` `plain_name` `title`
- **Tests:** `test_cards_and_heroes.gd`, `test_effects_b.gd`

### Fights
- **What:** Damage, guards, shields and death.
- **Does:** Hits a piece, lets a Bodyguard step in, uses up shields and scales, heals, and removes who has died.
- **Where:** `scripts/core/game_state.gd` `hit` `remove` `guard_of` `mend` `add_shield`
- **Tests:** `test_effects_c.gd`, `test_cards_and_heroes.gd`

### Danger of the King
- **What:** The warning that the King can die.
- **Does:** Finds every enemy that could take the King with the actions of one turn.
- **Where:** `scripts/core/game_state.gd` `king_of` `threatens_king` `king_threatened` `king_danger`
- **Tests:** `test_effects_d.gd` `test_d3_the_king_warning_is_right`, `test_words.gd` `test_the_king_warning_only_comes_when_he_could_really_die`

### Extra moves
- **What:** Moves that cards and abilities give on top of the 3 actions.
- **Does:** Counts who has moved, gives one more move, and makes that move free.
- **Where:** `scripts/core/game_state.gd` `spend_move` `grant_free_move`
- **Tests:** `test_extra_moves.gd`

### Mana, cards in hand and luck
- **What:** What a player has to spend.
- **Does:** Gives mana each turn and for kills, draws cards, shuffles decks. All luck comes from one number, so the same match can be played again. Online it comes from a secret word of 128 bits instead, so nobody can work out the cards of the other player from their own.
- **Where:** `scripts/core/game_state.gd` `next_mana` `gain_mana` `draw` `give_card` `roll` `shuffled`
- **Tests:** `test_cards_and_heroes.gd`, `test_undo.gd` `test_the_same_cards_and_luck_come_again`, `test_lobby.gd` `test_the_shuffle_cannot_be_worked_out`

### Land
- **What:** The five parts of the board that cards can change.
- **Does:** Knows the squares of a part, raises its level, says when Eldritch land wakes.
- **Where:** `scripts/core/game_state.gd` `section_cells` `shape_land` `land_wakes_on`
- **Tests:** `test_factions.gd`, `test_effects_b.gd` `test_b8_land`

### Infection and Hellings
- **What:** The way of the Eldritch Pact.
- **Does:** Infects pieces until they change sides, and brings Hellings that join into flocks.
- **Where:** `scripts/core/game_state.gd` `infect` `infection_limit` `spawn_helling`
- **Tests:** `test_factions.gd`, `test_effects_c.gd` `test_c2_infection`

### Dragon egg
- **What:** The way of Dragon Soul.
- **Does:** Lets the King become an egg, grow, and hatch into a dragon.
- **Where:** `scripts/core/game_state.gd` `advance_egg` `hatch`
- **Tests:** `test_factions.gd`, `test_big_pieces.gd` `test_the_dragon_hatches_on_four_squares`

### Scrap, evolution and research
- **What:** The ways of Aether-Mech and the Iron Sovereignty.
- **Does:** Leaves and collects scrap, evolves heroes, and counts research.
- **Where:** `scripts/core/game_state.gd` `add_scrap` `take_scrap` `evolve` `add_research`
- **Tests:** `test_factions.gd`, `test_effects_b.gd` `test_b9_evolve`

### Cards
- **What:** Every card of the game: rites, items, spells, traps, runes, land.
- **Does:** Says what a card costs, on whom it can be played and why not, and carries out its effect.
- **Where:** `scripts/core/card_rules.gd` `cost` `useless` `why_not` `why_not_on` `sources` `options` `sections` `random_card` `play`; `data/cards.json`
- **Tests:** `test_cards_and_heroes.gd`, `test_effects_b.gd`, `test_effects_c.gd`

### Abilities
- **What:** What heroes can do besides moving.
- **Does:** Says who has which ability, how strong it is, whom it reaches, why it cannot be used, and carries it out.
- **Where:** `scripts/core/skill_rules.gd` `ids` `power` `every` `why_not` `why_not_on` `list` `touched` `targets` `use`; `scripts/core/game_state.gd` `skill_list`; `data/skills.json`
- **Tests:** `test_effects_a.gd`, `test_effects_b.gd`, `test_factions.gd`

### Numbers and texts
- **What:** The data of cards, abilities, heroes and decks.
- **Does:** Reads the JSON files once, knows the size of each hero, fills numbers into texts, lists the decks.
- **Where:** `scripts/core/game_data.gd` `shape` `dragon_shape` `size_text` `squares_text` `size_name` `hero` `card_text` `styles` `deck_list`; `scripts/piece_config.json`
- **Tests:** `test_effects_a.gd`, `test_cards_and_heroes.gd`

### Reach
- **What:** The squares that a move, a card or an ability is about.
- **Does:** Works them out on an empty board, for the small maps.
- **Where:** `scripts/core/reach.gd` `around` `lines` `of_skill` `of_role` `of_card` `of_moves`
- **Tests:** `test_reach.gd`

### Computer player
- **What:** The opponent in PVE, on three levels.
- **Does:** Looks for a way to take the King, then rates what each action leads to and picks one. On Normal and Hard it also asks whether the enemy could take its own King in the next turn, and rather plays something else then; if none of its best plans is safe, it looks for any action that saves him, and then for two that do it together. In both questions it counts what several strikes do together, and what a hero does that strikes or walks, uses Stim Pack and strikes again, if need be after a strike of another piece. Easy does not think of Stim Pack. The rating is a little wrong on purpose: hardly on Normal, a lot on Easy, and there by a number of its own for each deck, so that all decks are equally strong.
- **Where:** `scripts/core/computer_player.gd` `choose` `noise` `enemy_can_kill` `find_kill` `find_double_strike` `find_rescue` `score` `worth`
- **Tests:** `test_computer.gd`

## Playing a match on screen

### Running a match
- **What:** The link between the rules and the screen.
- **Does:** Starts a match, hands actions to the rules, plays back the events, lets the computer or the other player go on, and ends the match.
- **Where:** `scripts/match_monitor.gd` `load_state` `do` `end_turn` `is_computer` `is_away` `against_computer` `threats`
- **Tests:** `test_view.gd`, `test_unlocks.gd`

### Mouse and choices
- **What:** Turns clicks into actions.
- **Does:** Chooses pieces, cards, abilities and parts of the board, lets cards be dropped, says who can be hit and with what, and why something is not possible.
- **Where:** `scripts/match_monitor.gd` `may_act` `click_cell` `select` `cancel` `pick_skill` `pick_card` `plays_at_once` `pick_section` `drop_card` `card_problem` `pointer` `pointed_cell` `point_at_square` `show_area` `cell_under` `aims`
- **Tests:** `test_interface.gd`, `test_view.gd`, `test_hints.gd`

### Turn clock
- **What:** The time for a turn.
- **Does:** Counts down while nobody has a window open, and ends the turn at zero.
- **Where:** `scripts/match_monitor.gd` `time_left` `tick`
- **Tests:** `test_timeline.gd`

### Undo
- **What:** One step back against the computer.
- **Does:** Leads to the start of the closest turn, once, until the player has moved again.
- **Where:** `scripts/match_monitor.gd` `can_undo` `undo_text` `undo`; `scripts/view/rewind.gd` `turn_begins` `note` `is_open` `back` `text`
- **Tests:** `test_undo.gd`

### Match reports
- **What:** The log of every match, sent to the maker of the game.
- **Does:** Writes down who played what, every move with its result, how it ended and which pieces are left. A match on this PC is saved in a folder after every move and sent after every turn. Without internet, or if the match was cut off, it stays there and is sent at the next start that has internet. The settings can turn it off. A match online is written down by the server.
- **Where:** `scripts/core/match_log.gd` `square` `action` `before` `after` `back_to` `report` `pieces`; `scripts/net/reporter.gd` `address` `save` `hold` `finish` `step`; `scripts/net/archive.gd` `packed` `unpacked` `fit` `rest` `answer` `keep`; `scripts/match_monitor.gd` `_begin_log` `_tell_log`; `scripts/net/lobby.gd` `_write_down`; `scripts/menu.gd` `report_note`; `data/reports.json`
- **Tests:** `test_match_log.gd`, `test_reports.gd`, `test_lobby.gd` `test_the_server_writes_down_every_match`

### Reading the reports
- **What:** The page on which the maker looks at all matches.
- **Does:** Fetches new logs from the server, shows win rates, cards, lengths and every single match, and writes two tables for Excel.
- **Where:** `tools/matches.py` `fetch` `read` `summary` `write`; `tools/matches.html`
- **Tests:** none, looked at in the browser

## Online

### What goes over the line
- **What:** The language between game and server.
- **Does:** Packs and reads messages, compares the version of the rules, and hides what a player may not know.
- **Where:** `scripts/net/wire.gd` `version` `pack` `unpack` `read` `view` `open` `told` `told_action` `clean`; `scripts/net/socket_line.gd` `is_open` `is_dead` `poll` `send` `close`
- **Tests:** `test_wire.gd`

### The player's end
- **What:** The connection of the game to the server.
- **Does:** Looks for a match, sends actions, keeps the line, and picks up a lost match again.
- **Where:** `scripts/net/connection.gd` `address` `play` `change` `act` `give_up` `leave` `next` `step`; `scripts/match_monitor.gd` `listen` `trouble`; `data/online.json`
- **Tests:** `test_online.gd`

### The server
- **What:** The program at home that brings two players together.
- **Does:** Opens rooms, finds strangers, runs the matches and their clocks, waits for who has lost the connection, and takes in match reports. It believes nobody: who talks too much, guesses room codes, only sends forbidden moves or ignores a goodbye has to go, and reports get only a tenth of the time. A gate in front counts the lines of each address, and both run in containers that cannot reach anything else at home.
- **Where:** `scripts/net/lobby.gd` `matches` `is_busy` `hear` `leave` `tick`; `server/serve.gd`; `server/gate.conf`; `server/run.sh`
- **Tests:** `test_lobby.gd`, `test_server.gd`

## The board

### Squares and marks
- **What:** The board that is seen.
- **Does:** Builds the squares, colours the land, shows scrap, landmarks, names and the marks for what is possible.
- **Where:** `scripts/view/board.gd` `world` `cell_at` `clear` `sync` `set_tile` `add_landmarks` `landmarks` `mark` `clear_marks` `marked` `show_names` `names_shown` `name_at` `set_scrap` `scrap_shown` `bounds`; `scripts/board_square_main.gd` `set_board_position` `set_land` `make_glow`; `scripts/board_square_static_body_3D.gd`
- **Tests:** `test_view.gd`, `test_timeline.gd`

### Figures
- **What:** A piece on the board.
- **Does:** Shows model, ground and state of a piece, walks, strikes, falls, grows, and plays its idle, attack and ability moves.
- **Where:** `scripts/piece.gd` `show_unit` `place` `head` `chest` `foot` `middle` `pose` `stop_posing` `players` `act` `strike` `meshes` `touched_by` `cell_near` `set_ready` `walk_to` `warp_to` `lunge` `return_to` `recoil` `shake` `grow_in` `swell` `die` `fly_into`
- **Tests:** `test_view.gd`, `test_models.gd`

### Models
- **What:** The 3D models of all pieces.
- **Does:** Loads them with their pictures ahead of time, and knows their parts.
- **Where:** `scripts/view/models.gd` `make` `prepare` `is_loading` `has` `poll` `players` `breathe`; `scripts/view/model_parts.gd` `of`
- **Tests:** `test_models.gd`

### Transformation scenes
- **What:** The scene in which a piece becomes a hero.
- **Does:** Plays it once per match for each kind of hero, in the way of its faction, and can be skipped.
- **Where:** `scripts/view/entrance.gd` `setup` `key` `way` `old_piece` `forget` `is_playing` `skip` `play` `strokes`; `scripts/view/stage_props.gd` `dress` `clear` `set_up` `flight` `show_at`
- **Tests:** `test_entrance.gd`

### Effects
- **What:** Short lights and sparks.
- **Does:** Draws bursts, rings, domes, beams and shots.
- **Where:** `scripts/view/effects.gd` `burst` `ring` `dome` `beam` `shoot`
- **Tests:** none, looked at in pictures

### Camera
- **What:** The view on the board.
- **Does:** Turns, tilts, moves and zooms with mouse and keys, always around a point of the board that stays above the cards. Has three ready angles: the player's, from above, close to the pieces. Remembers the view of each player, goes home, frames a board that has grown, shakes.
- **Where:** `scripts/camera_pivot.gd` `view` `is_home` `turn` `move` `zoom` `next_angle` `grab` `begin` `to_player` `was_dragged` `is_dragging` `shake` `look_from` `go_home` `frame`; `scripts/ui.gd` `camera_button`
- **Tests:** `test_camera.gd`, `test_view.gd`, `test_table.gd`

## Words and pictures about the match

### The match in words
- **What:** Every move told in one sentence.
- **Does:** Reads the events, tells what happened for the timeline, and tells before a click what it would do. Keeps traps secret.
- **Where:** `scripts/view/chronicle.gd` `entry` `names` `results` `read` `foresee` `preview` `seen_by`
- **Tests:** `test_preview.gd`, `test_words.gd`

### Everything about a piece
- **What:** What the piece panel shows.
- **Does:** Collects numbers, abilities, items, state and hints of a piece, as far as the player may know them.
- **Where:** `scripts/view/dossier.gd` `of` `moves_text`; `scripts/ui/piece_panel.gd` `show_piece` `hidden_part` `numbers_text` `portrait` `key` `point_at` `row_spot` `press` `text`
- **Tests:** `test_interface.gd`, `test_words.gd`

### Class of a hero
- **What:** Supporter, Archer, Fighter, Tanker in signs.
- **Does:** Gives name, line and medal of the class.
- **Where:** `scripts/ui/hero_type.gd` `of` `art` `names` `texts`
- **Tests:** `test_interface.gd`

### What a faction is working towards
- **What:** The goal shown beside the player.
- **Does:** Shows research, infection, egg, evolution and MegaMech in pictures.
- **Where:** `scripts/view/standing.gd` `of`; `scripts/ui/standing_view.gd` `show_standing` `tip_at`
- **Tests:** `test_table.gd`

### Small maps
- **What:** A grid that shows how far something reaches.
- **Does:** Draws the squares that Reach has found, with a legend.
- **Where:** `scripts/ui/area_map.gd` `legend`
- **Tests:** `test_reach.gd`

### Glossary and tips
- **What:** Explanations of special words.
- **Does:** Finds the words in a text and explains them where the mouse is.
- **Where:** `scripts/ui/glossary.gd` `find` `words_of` `of_text` `tip`
- **Tests:** `test_words.gd`

### Keywords in colour
- **What:** Colour and sign for words such as attack, ability, spell, HP and shield.
- **Does:** Finds the keywords in every text of the game, colours them together with their number, and puts their sign after them. Tips at the mouse get them too.
- **Where:** `scripts/ui/keywords.gd` `find` `sign_of` `letter_of` `of` `dressed` `signs`; `scripts/ui/wording.gd` `line` `title` `tip` `all_in` `height_at`; `scripts/ui/rich_tip.gd` `give`
- **Tests:** `test_keywords.gd`

## The screen during a match

### The match interface
- **What:** Everything drawn over the board.
- **Does:** Puts panels, hand, plates, buttons and timeline together and brings them up to date after each step.
- **Where:** `scripts/ui.gd` `setup` `who` `refresh` `faction` `hover` `unit_title` `unit_text` `plate` `deck` `near_plate` `end_button` `pause_button` `undo_button`
- **Tests:** `test_interface.gd`

### Notices and warnings
- **What:** Short messages during a match.
- **Does:** Tells about danger of the King, land that wakes, pieces that change sides, and what to do next.
- **Where:** `scripts/ui.gd` `turn_is_done` `danger_text` `warning_text` `turned_text` `land_text` `tip_text` `toast` `toast_text` `announce` `hint_text` `section_text` `section_choices`; `scripts/ui/hint_bar.gd` `tell` `text`; `scripts/ui/coach.gd` `refresh` `dismiss` `text`
- **Tests:** `test_hints.gd`, `test_coach.gd`, `test_words.gd`

### Windows during a match
- **What:** Pause, questions, deck and result.
- **Does:** Opens them, stops the clock where it is fair, asks before a step that cannot be taken back, and shows who has won.
- **Where:** `scripts/ui.gd` `is_blocking` `stops_the_clock` `open_deck` `deck_is_open` `deck_shown` `deck_hint` `open_pause` `leave` `ask` `close_dialog` `dialog_choices` `dialog_height` `press_choice` `show_result` `result_text` `result_choices` `ending_text`
- **Tests:** `test_hints.gd`, `test_table.gd`, `test_undo.gd`

### Handing over the PC
- **What:** The curtain between two players on one PC.
- **Does:** Hides the hand until the other player is ready.
- **Where:** `scripts/ui.gd` `raise_curtain` `close_curtain` `curtain_is_up` `curtain_height`
- **Tests:** `test_interface.gd`, `test_view.gd`

### The title of a new hero
- **What:** Name and class during a transformation scene.
- **Does:** Slides in with the scene, and shows cards that are played.
- **Where:** `scripts/ui/title_card.gd` `set_unit` `title` `show_up`; `scripts/ui.gd` `show_title` `show_card` `entrance_is_on`
- **Tests:** `test_entrance.gd`

### Hand
- **What:** The cards of the player.
- **Does:** Lays them out as a fan, lifts the one under the mouse, explains its words, and dims what cannot be played.
- **Where:** `scripts/ui/hand_view.gd` `shown` `set_cards` `set_state` `arrange` `words_shown` `words_rect` `dim` `resting_top` `point_at` `top_of` `is_dim` `pointed_at` `spot_of`; `scripts/ui.gd` `hand_shown` `hand_light` `hand_top` `hand_height` `point_at_card` `card_words` `card_words_rect` `card_top` `card_is_dim` `card_pointed_at` `card_spot`
- **Tests:** `test_interface.gd`, `test_words.gd`

### Card
- **What:** One card.
- **Does:** Draws picture, price, name and text in the frame of its faction.
- **Where:** `scripts/ui/card_view.gd` `frame_picture` `prices` `turn_over` `is_dim`
- **Tests:** `test_interface.gd`

### Deck
- **What:** The pile beside the board and the list of what is in it.
- **Does:** Shows how many cards are left, and opens the list.
- **Where:** `scripts/ui/deck_pile.gd` `press` `dim` `show_deck` `layers` `top_card` `picture`; `scripts/ui/deck_view.gd`
- **Tests:** `test_table.gd`

### Player plates
- **What:** The corner of each player.
- **Does:** Shows faction, mana, actions and goal.
- **Where:** `scripts/ui/side_plate.gd` `refresh` `mana_tip` `emblem_tip` `mana_shown` `mana_picture` `rim_middle`; `scripts/ui/mana_rim.gd` `show_mana`
- **Tests:** `test_table.gd`

### Timeline
- **What:** The beam of light with the past moves.
- **Does:** Threads the moves on a beam that gets shorter with the time of the turn, and tells each move under the mouse.
- **Where:** `scripts/ui/timeline.gd` `radius_of` `place_of` `stage` `stage_now` `whole_length` `beam_length` `beam_width` `beads` `show_moves` `pass_time` `show_turn` `show_time` `number` `note` `point_at`
- **Tests:** `test_timeline.gd`

### Life bars and numbers
- **What:** What floats over the pieces.
- **Does:** Draws HP, shields, infection, items, runes and own traps in signs, the numbers of damage and healing, and a sign over every enemy that can be hit now: sword, ability or spell.
- **Where:** `scripts/ui/overlay.gd` `float_text` `shows` `notes_of`
- **Tests:** `test_view.gd`, `test_keywords.gd`, `test_hints.gd`

## Menus

### Title screen
- **What:** The first screen.
- **Does:** Shows one cover for each start, leads to match, compendium, help and settings, and tells new players about match reports.
- **Where:** `scripts/menu.gd` `cover` `open_title` `open_compendium`; `scripts/ui/cover.gd` `path` `choices` `change` `shown`
- **Tests:** `test_menu.gd`, `test_reports.gd` `test_a_new_player_is_told_before_the_first_match`

### Setting up a match
- **What:** The screen split in two before a match.
- **Does:** Chooses PVE, Local or Online, faction and deck of each side, level, side and length of a turn, and starts the match.
- **Where:** `scripts/menu.gd` `open_setup` `setup` `choose_mode` `modes` `mode` `set_human_side` `may_play` `lock_text` `choose` `choose_level` `choose_time` `against_computer` `human_side` `level` `turn_time` `time_in_words` `faction_of` `style_of` `store_choices` `start`; `scripts/ui/setup_view.gd` `refresh` `show_line` `start_button` `back_button` `take_key`; `scripts/ui/deck_half.gd` `side` `shown` `turning` `option` `picture` `pick` `turn_back` `step` `refresh`; `scripts/ui/flip_tray.gd` `lay` `turn` `moving`; `scripts/ui/match_config.gd` `refresh` `groove` `draw_button`
- **Tests:** `test_setup.gd`, `test_menu.gd`

### Rooms online
- **What:** Playing with a friend or a stranger.
- **Does:** Opens a room with a code, joins one, looks for a stranger, and asks if the lengths of a turn differ.
- **Where:** `scripts/ui/room_half.gd` `code_field` `open_room` `join` `stop` `agree` `decline` `refresh`; `scripts/menu.gd` `is_online` `play_online` `accept_clash` `tell_room`
- **Tests:** `test_online.gd`

### Controls
- **What:** Buttons that show what is chosen.
- **Does:** Choice bar, switch, line with stops, and the guide to the keys.
- **Where:** `scripts/ui/choice_bar.gd` `text` `pick` `set_on`; `scripts/ui/switch.gd` `text` `press` `set_on`; `scripts/ui/stop_line.gd` `text` `line_length` `set_at` `drag_to`; `scripts/ui/key_guide.gd` `tell` `keys` `use` `cap_box` `cap`
- **Tests:** `test_setup.gd`

### Compendium
- **What:** The book of all pieces, cards and words.
- **Does:** Shows every hero in 3D with its moves, and every card.
- **Where:** `scripts/ui/compendium.gd` `open` `models_shown` `piece_shown` `play` `cards_shown` `pick`; `scripts/ui/model_stage.gd` `show_unit` `play`
- **Tests:** `test_compendium.gd`

### How to play
- **What:** The help in the game.
- **Does:** Shows the rules page by page.
- **Where:** `scripts/ui/help_panel.gd` `show_page`
- **Tests:** `test_menu.gd`

### Settings
- **What:** Sound, music, full screen, hints, scenes and match reports.
- **Does:** Changes them at once and keeps them.
- **Where:** `scripts/ui/settings_panel.gd`; `scripts/session.gd` `save` `read` `write` `show_fullscreen`
- **Tests:** `test_hints.gd` `test_the_settings_have_a_switch_for_hints`, `test_reports.gd` `test_the_settings_say_what_is_sent_and_turn_it_off`, `test_unlocks.gd`

### Unlocking factions
- **What:** New factions as a reward for playing.
- **Does:** Counts a finished match once and opens the next faction.
- **Where:** `scripts/session.gd` `is_unlocked` `key_to` `finish_match`; `scripts/ui/unlock_view.gd`
- **Tests:** `test_unlocks.gd`

## Look and sound

### Look
- **What:** Colours, fonts and building blocks of all menus.
- **Does:** Makes labels, buttons and frames, in the style of each faction, and finds the pictures of cards and heroes.
- **Where:** `scripts/ui/look.gd` `font` `title_font` `theme` `box` `label` `paragraph` `way_of` `button` `touchable` `picture` `hero_art` `splash` `deck_art` `card_art` `unit_art` `land_name` `square_name`; `scripts/ui/dress.gd` `path` `picture` `keep` `fill` `accent` `glow` `frame` `button` `theme` `of` `halo`; `scripts/ui/skin_box.gd` `recolored`
- **Tests:** `test_interface.gd`, `test_menu.gd`

### Sound
- **What:** Everything that is heard except music.
- **Does:** Plays buttons, cards and pieces in the way of the faction, never the same recording twice in a row.
- **Where:** `scripts/sound.gd` `play` `versions` `another` `press` `enter` `touch` `act` `cast` `side`
- **Tests:** `test_sound.gd`

### Music
- **What:** The music of menu and match.
- **Does:** Mixes the layers of the faction by how hot the fight is.
- **Where:** `scripts/sound.gd` `music_file` `want` `set_music`; `scripts/mood.gd` `hear` `battle`
- **Tests:** `test_sound.gd`

## Tools

### Balance
- **What:** Win rates of all decks.
- **Does:** Plays thousands of matches with a copy of the rules in C++. `check` compares that copy with the game, `goal` plays all three levels and fails if a deck wins less than 45 or more than 55 %. Without `--threads` it uses half of the processor.
- **Where:** `tools/sim/balance.py`; `tools/sim/fast.cpp`; `tools/sim/check.gd`; `tools/sim/match.gd`
- **Tests:** `test_balance.py`; `balance.py check` compares the copy with the game

### Gate
- **What:** One command that says whether something may be uploaded.
- **Does:** Finds comments in code and settings, checks that the yellow and red cards can be read and are in the right list, runs the check of every red card, then the tests of the tools and all tests of the game. It stops at the first of these steps that fails. It runs by itself before every upload and on GitHub.
- **Where:** `tools/gate.py`; `tools/comments.py`; `tools/cards.py`; `tools/tests.py`; `.githooks/pre-push`; `.github/workflows/pr-gate.yml`
- **Tests:** `test_comments.py`, `test_cards.py`; `test_notes.gd` checks that the tests named on the cards exist

### Release
- **What:** What turns the code into a version.
- **Does:** Packs the zip with its version (not if the game has lost its icon) and moves an earlier zip of that version out of the way, lists the licences, and makes pictures and recordings for the dev log and all pictures of the page on itch.io (`page`).
- **Where:** `tools/release.py`; `tools/licenses.gd`; `tools/film.gd`; `tools/gif.py`; `server/pack.sh`; `server/run.sh`
- **Tests:** `test_build.gd` looks at the finished game; the tools say themselves what they found

### Installer
- **What:** One file that sets up the game with online play on a PC, or updates it there.
- **Does:** Looks first whether the game is on this PC. If not, it copies the game into the folder of the user, without the rights of an administrator, makes shortcuts on the desktop and in the start menu, and can be removed in the settings of Windows. If an older version is there, it says which one and replaces it in its own folder, without more questions. The same version is put there again, and a newer one is never replaced by an older one. With `--server` the shortcuts carry the address for online play. An earlier installer of the same version is moved out of the way. Saves are never touched.
- **Where:** `tools/installer.py` `pictures` `build` `check`; `tools/installer.iss`
- **Tests:** none, `installer.py --check --older <earlier installer>` tries a new PC, an update, the same version, a newer one and a game whose folder was deleted, compares the files and the shortcuts, and removes everything again

### Models, pictures and sounds
- **What:** The scripts that made what is in `scr/`.
- **Does:** Models in Blender, covers, card pictures, sounds and music.
- **Where:** `tools/blender/build.py`; `tools/blender/interface.py`; `tools/cover/render.py`; `tools/cover/into_game.py`; `tools/audio/match.py`; `tools/audio/music.py`; `tools/audio/actions.py`; `tools/audio/clicks.py`; `tools/portraits.gd`; `tools/import_settings.py`
- **Tests:** `test_models.gd`, `test_sound.gd`
