# Mandatory functions and mandatory tests

What must work in every version, whatever else changes. If one of these fails, there is no commit, no
build and no upload.

```
python tools/tests.py mandatory
```

This runs exactly the tests named here and fails if one of them is missing. It takes less than a minute,
so run it after every step of the work. Before a commit all tests run anyway.

- A test may only leave this list if the user says so.
- A new function that a match cannot do without gets a line in the first table, together with its test.
- A mistake that gets a red card in `quality/red-card.md` gets a line in the second table.

## Mandatory functions

| No. | Function | What must always be true | Test |
|---|---|---|---|
| M01 | Chess moves | Every piece moves and takes as in chess, with castling, en passant and promotion | `test_chess.gd` |
| M02 | A match has an end | A match can be played to its end by anybody, and never stops with an error | `test_random_play.gd` |
| M03 | Actions and mana | Cards and abilities cost what they say | `test_effects_a.gd` `test_a3_price_and_waiting_time_are_real`, `test_a3_cards_cost_what_they_say` |
| M04 | Texts tell the truth | The number in the text is the number that happens | `test_effects_a.gd` `test_a1_the_number_in_the_text_is_the_number_that_happens`, `test_a2_ranges_are_as_far_as_the_text_says` |
| M05 | Danger of the King | The warning comes when he could die, and only then | `test_effects_d.gd` `test_d3_the_king_warning_is_right` |
| M06 | Mouse | Squares, large pieces, abilities and cards answer to the mouse | `test_interface.gd` `test_an_ability_can_be_clicked_with_the_mouse`, `test_view.gd` `test_cards_can_be_dropped_on_any_square_of_a_big_hero`, `test_pointing_at_the_board_with_the_mouse_tells_what_would_happen` |
| M07 | The board shows the match | What stands on the screen is what the rules say, nothing twice, nothing left behind | `test_view.gd` `test_a_piece_that_hatches_at_the_start_of_a_turn_is_drawn_once`, `test_undo.gd` `test_heroes_land_and_new_pieces_vanish_from_the_board` |
| M08 | The computer | It always finds something to do and protects its King | `test_computer.gd` |
| M09 | Undo | It leads back to the start of the closest turn, and the same cards and luck come again | `test_undo.gd` `test_undo_takes_back_everything_done_this_turn`, `test_the_same_cards_and_luck_come_again`, `test_it_never_leads_back_more_than_one_turn` |
| M10 | Turn clock | It runs out, ends the turn and waits while a window is open | `test_timeline.gd` `test_the_clock_runs_out_and_ends_the_turn`, `test_the_clock_waits_while_a_window_is_open` |
| M11 | Online match | Both players see the same match, and a lost connection can be picked up again | `test_online.gd`, `test_lobby.gd` `test_a_lost_connection_can_be_picked_up_again`, `test_whoever_stays_away_loses` |
| M12 | Secrets | Nobody learns the hand, the deck or the traps of the other player | `test_wire.gd`, `test_view.gd` `test_an_enemy_trap_stays_secret`, `test_timeline.gd` `test_an_enemy_trap_on_the_line_stays_secret` |
| M13 | Match reports | Every match that has begun is sent, finished or not, with result, moves and last pieces. Without internet it is kept and sent at a later start | `test_reports.gd` `test_a_match_without_internet_is_sent_at_a_later_start_with_internet`, `test_a_match_is_saved_after_every_move`, `test_a_match_against_the_computer_reports_every_turn_and_its_end`, `test_a_match_that_is_left_is_reported`, `test_a_report_is_kept_until_it_has_arrived`, `test_what_an_earlier_start_has_left_is_sent`, `test_lobby.gd` `test_the_server_writes_down_every_match`, `test_match_log.gd` `test_the_report_has_everything_about_a_match`, `test_a_whole_match_can_be_played_again_from_its_log` |
| M14 | Settings and unlocked factions | They are kept from one start to the next | `test_unlocks.gd` |
| M15 | The notes | `FUNCTIONS.md`, `MANDATORY.md` and the two card lists fit the code | `test_notes.gd` |
| M16 | The server holds out | One stranger cannot stop it, fill it or stay against its will, and its containers reach nothing else at home | `test_server.gd`, `test_reports.gd` `test_the_archive_does_not_unpack_everything`, `test_lobby.gd` `test_nobody_can_try_out_room_codes`, `test_the_shuffle_cannot_be_worked_out` |

## Mandatory tests from red cards

| No. | What must not come back | Test |
|---|---|---|
| B025 | A card promises one more move, but the move cannot be made | `test_extra_moves.gd`, `test_effects_c.gd` `test_c6_one_more_move`, `test_c6_overdrive_and_stim` |

## Mandatory checks beside the tests

| When | Check |
|---|---|
| Before every commit | `python tools/comments.py` finds 0 comments |
| Before every commit | all tests: `python tools/tests.py` |
| Before every upload and pull request | `python tools/gate.py` |
| After a change of rules, cards or abilities | `python tools/sim/balance.py check` |
| After a change of rules, cards, abilities, deck lists or the computer player | `python tools/sim/balance.py goal --games 200`: every deck wins 45 to 55 % on every level |
| After every build | one match in the finished `ChessWar.exe`, with pictures of what is new |
| After an update of the server | one online match, and `python tools/matches.py` shows it |
