# Bugs, yellow cards, red cards

Every bug, error or issue that shows up in code that is already committed, or in a finished build, goes
through these three lists. It keeps its number for ever.

1. **Found:** it goes into the **bug list** at once, before anybody starts to repair it.
2. **Fixed:** a test is written that fails because of the bug and passes after the repair. The item moves
   from the bug list to the **yellow cards**, with that test.
3. **It happens again:** the item moves to the **red cards**, with every date. Its tests go into
   `MANDATORY.md` and stay there for ever.

Before a new bug is written down, look for it in the yellow and red cards: the same mistake in another
card or piece counts as "again". `tests/test_notes.gd` checks that every card has a test that exists, that
no number is used twice, and that the tests of all red cards are mandatory.

## Bug list

Open. Nobody has repaired these yet. An empty list means that nothing is known.

| No. | Found | What is wrong | Where |
|---|---|---|---|
| B037 | 2026-12-29 | Players outside of the private network often cannot reach the server: the public entry of Tailscale takes the connection, but the secure handshake never ends, so the game says that the server cannot be reached. The server itself answers. First all four addresses of the entry failed, about 20 minutes after a restart of Tailscale two of them worked again. Way around it: the tunnel in `server/README.md` | Tailscale on the home server, `server/README.md` |

## Yellow cards

Fixed once. The test keeps watch.

| No. | Fixed | What was wrong | Test |
|---|---|---|---|
| B003 | 2026-12-24 | Royal Switch could throw a Dragon of four squares halfway off the board | `test_big_pieces.gd` `test_royal_switch_does_not_swap_a_dragon_of_four_squares` |
| B004 | 2026-12-24 | A click on an ability went through the panel to the board and cancelled the choice | `test_interface.gd` `test_an_ability_can_be_clicked_with_the_mouse` |
| B005 | 2026-12-24 | A piece that hatched or returned at the start of a turn was drawn twice | `test_view.gd` `test_a_piece_that_hatches_at_the_start_of_a_turn_is_drawn_once` |
| B006 | 2026-12-24 | Railgun, Flame Arrow and Fire Breath hit a large piece once for each of its squares | `test_factions.gd` `test_a_line_of_fire_hits_a_big_piece_once` |
| B007 | 2026-12-25 | Some spells could kill anywhere on the board, without a range | `test_hints.gd` `test_a_spell_with_a_range_shows_how_far_it_reaches`, `test_effects_a.gd` `test_a2_ranges_are_as_far_as_the_text_says` |
| B008 | 2026-12-27 | A flock that lost a Helling while attacking landed on wrong squares, partly outside of the board | `test_effects_c.gd` `test_c11_a_flock_at_the_edge_that_loses_a_member` |
| B009 | 2026-12-27 | Pushed or pulled enemies gained from it: a new Queen, collected Scrap | `test_effects_c.gd` `test_c3_pushed_pieces_get_nothing_from_it` |
| B010 | 2026-12-27 | Roar of a large hero pushed sideways, at the edge not at all | `test_effects_c.gd` `test_c11_large_heroes_push_like_small_ones`, `test_effects_b.gd` `test_b3_a_large_hero_pushes_straight_away_too` |
| B011 | 2026-12-27 | Royal Switch did nothing while the King had scales or a shell | `test_effects_c.gd` `test_c7_royal_switch` |
| B012 | 2026-12-27 | Spore Burst could not aim at a King with scales, Blessing not at an egg with a broken shell | `test_effects_c.gd` `test_c2_infection`, `test_c5_shields` |
| B013 | 2026-12-27 | Haste woke pieces that had just arrived | `test_effects_c.gd` `test_c6_haste_is_not_for_pieces_that_have_just_arrived` |
| B014 | 2026-12-27 | Rebuild gave a MegaMech a fourth part it never had | `test_effects_b.gd` `test_b5_rebuild_needs_a_lost_part` |
| B015 | 2026-12-27 | A large attacker could hit a hero with Royal Switch twice | `test_effects_c.gd` `test_c7_a_large_attacker_hits_nobody_twice` |
| B016 | 2026-12-27 | A Pawn hero that became a queen hero stayed on one square | `test_effects_c.gd` `test_c12_a_promoted_hero_is_a_whole_queen_hero` |
| B017 | 2026-12-27 | A stunned Helling woke up by joining a flock | `test_effects_c.gd` `test_c12_a_stunned_helling_does_not_wake_by_joining` |
| B018 | 2026-12-27 | Counter Sigil and EMP stopped a large attacker only for one of its targets | `test_effects_c.gd` `test_c7_a_stopped_attack_of_a_large_piece_stops_completely` |
| B019 | 2026-12-27 | A Knight that killed a Bodyguard got no action back | `test_effects_b.gd` `test_b9_charge_counts_a_killed_bodyguard` |
| B020 | 2026-12-27 | A flock struck with its full damage although a trap had hurt it first | `test_effects_c.gd` `test_c7_a_flock_strikes_with_what_a_trap_has_left_of_it` |
| B021 | 2026-12-27 | Cards could be played where they did nothing | `test_effects_c.gd` `test_c8_no_card_is_wasted`, `test_c8_the_card_says_why_it_would_do_nothing` |
| B022 | 2026-12-27 | The warning about the King was wrong with a Royal Switch near him | `test_effects_d.gd` `test_d3_the_king_warning_is_right` |
| B023 | 2026-12-28 | A step onto the square a Pawn had skipped was told as an attack | `test_extra_moves.gd` `test_a_step_onto_the_square_a_pawn_has_skipped_is_no_attack` |
| B024 | 2026-12-28 | A Pawn with Winged Boots could not take in passing | `test_extra_moves.gd` `test_winged_boots_do_not_spoil_en_passant` |
| B026 | 2026-12-28 | Only in the tests: the test of unlocking failed after the test of online play in the same run, because it took over the online mode | `test_unlocks.gd` `test_a_person_cannot_pick_a_locked_faction` |
| B027 | 2026-12-28 | A match report could get lost for ever: when the server had no room it was thrown away, when the game was closed while writing the file it was broken, and a match that broke off inside a turn was saved without that turn | `test_reports.gd` `test_a_match_without_internet_is_sent_at_a_later_start_with_internet`, `test_a_server_without_room_is_asked_again_later`, `test_closing_the_game_while_it_writes_does_not_break_the_saved_report`, `test_a_match_is_saved_after_every_move` |
| B028 | 2026-12-28 | The finished game had no icon when both versions were built at the same time. Noticed before it was given out | `test_build.gd` `test_a_finished_game_has_its_icon` |
| B001 | 2026-12-29 | On the level Easy the decks won between 39.5 and 58.8 %, the goal is about 50 %. Now 48.0 to 52.8 % | `test_computer.gd` `test_on_easy_every_deck_makes_its_own_number_of_mistakes` |
| B002 | 2026-12-29 | The pictures for the page on itch.io showed an older game. Now `tools/film.gd` takes all of them again in one go | `test_notes.gd` `test_every_picture_of_the_page_can_be_taken_again` |
| B029 | 2026-12-29 | The page with the match logs stopped with an error when there was no match or a filter found none; an empty box with a button was left | `test_reports.gd` `test_the_page_of_the_matches_never_measures_an_empty_list` |
| B030 | 2026-12-29 | When the right mouse button was let go over a card or a button, the view kept turning with the mouse | `test_camera.gd` `test_a_drag_that_ends_over_the_cards_ends` |
| B031 | 2026-12-29 | Seen from high above, a new hero turned its back on the player in its scene | `test_entrance.gd` `test_the_piece_faces_the_player_from_every_angle` |
| B032 | 2026-12-29 | While the view was being turned, the panel explained every piece the mouse passed | `test_camera.gd` `test_no_piece_is_explained_while_the_view_turns` |
| B033 | 2026-12-29 | Royal Switch could be played while the own King was a Dragon of four squares. He is never swapped, so the card was wasted. Seen in a match report: the computer did it one turn before it lost | `test_big_pieces.gd` `test_royal_switch_cannot_be_played_for_a_dragon_of_four_squares` |
| B034 | 2026-12-29 | A King without scales is no target for abilities, but the game did not say so: he just did not glow, Railgun passed him, and a click on him cancelled the ability | `test_hints.gd` `test_an_ability_says_why_it_cannot_hit` |
| B035 | 2026-12-29 | When a piece of several squares could be attacked, only the square in line glowed. A piece in front could hide it, so a winning shot was easy to miss | `test_hints.gd` `test_a_large_target_glows_on_all_its_squares`, `test_the_sign_over_a_target_tells_what_hits_it` |
| B036 | 2026-12-29 | The cards that stop an attack did not say that abilities still hit | `test_keywords.gd` `test_a_card_that_stops_an_attack_tells_what_still_hits` |

## Red cards

Came back after it had been fixed. Mandatory test for ever.

| No. | Fixed | What was wrong | Test |
|---|---|---|---|
| B025 | 2026-12-25, again 2026-12-28, again 2026-12-29 | A card promised one more move, but the move could not be made. First Stim Pack and Overdrive Stim did nothing before the piece had moved. Then the move of Haste, Stim Pack and Overdrive cost an action that nobody had left. The move of Stim Pack still cost one a day later | `test_extra_moves.gd`, `test_effects_c.gd` `test_c6_one_more_move`, `test_c6_overdrive_and_stim` |
