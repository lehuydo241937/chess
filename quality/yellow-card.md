# Yellow cards

Mistakes that were seen exactly once. The second time a card moves to `red-card.md`.

A card looks like this:

```
## B001: Short name of the mistake

- Times seen: 1
- Dates: 2026-12-30
- Status: open
- Cause: ...
- Repair: ...
- Tests: `test_file.gd` `test_name`
```

`Status` is `open` or `fixed`. A fixed card needs `Tests`, with a test that failed before the repair. The numbers are
shared with `red-card.md` and never used twice. A fixed card stays, so that the mistake is recognised when it comes back.

B001 to B046 come from the earlier list `docs/BUGS.md`. For the fixed ones among them the date is the day of the repair, and
where `Cause` or `Repair` is missing, it had not been written down.

# List

## B001: On the level Easy the decks won between 39.5 and 58.8 %, the goal is about 50 %

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Cause: the computer made the same mistakes on purpose with every deck, so a strong deck won too often.
- Repair: how many mistakes it makes depends on its deck (`EASY_NOISE`). Now 48.0 to 52.8 %.
- Tests: `test_computer.gd` `test_on_easy_every_deck_makes_its_own_number_of_mistakes`

## B002: The pictures for the page on itch.io showed an older game

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Repair: `tools/film.gd` takes all of them again in one go.
- Tests: `test_notes.gd` `test_every_picture_of_the_page_can_be_taken_again`

## B003: Royal Switch could throw a Dragon of four squares halfway off the board

- Times seen: 1
- Dates: 2026-12-24
- Status: fixed
- Tests: `test_big_pieces.gd` `test_royal_switch_does_not_swap_a_dragon_of_four_squares`

## B004: A click on an ability went through the panel to the board and cancelled the choice

- Times seen: 1
- Dates: 2026-12-24
- Status: fixed
- Tests: `test_interface.gd` `test_an_ability_can_be_clicked_with_the_mouse`

## B005: A piece that hatched or returned at the start of a turn was drawn twice

- Times seen: 1
- Dates: 2026-12-24
- Status: fixed
- Tests: `test_view.gd` `test_a_piece_that_hatches_at_the_start_of_a_turn_is_drawn_once`

## B006: Railgun, Flame Arrow and Fire Breath hit a large piece once for each of its squares

- Times seen: 1
- Dates: 2026-12-24
- Status: fixed
- Tests: `test_factions.gd` `test_a_line_of_fire_hits_a_big_piece_once`

## B007: Some spells could kill anywhere on the board, without a range

- Times seen: 1
- Dates: 2026-12-25
- Status: fixed
- Tests: `test_hints.gd` `test_a_spell_with_a_range_shows_how_far_it_reaches`, `test_effects_a.gd` `test_a2_ranges_are_as_far_as_the_text_says`

## B008: A flock that lost a Helling while attacking landed on wrong squares, partly outside of the board

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c11_a_flock_at_the_edge_that_loses_a_member`

## B009: Pushed or pulled enemies gained from it: a new Queen, collected Scrap

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c3_pushed_pieces_get_nothing_from_it`

## B010: Roar of a large hero pushed sideways, at the edge not at all

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c11_large_heroes_push_like_small_ones`, `test_effects_b.gd` `test_b3_a_large_hero_pushes_straight_away_too`

## B011: Royal Switch did nothing while the King had scales or a shell

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c7_royal_switch`

## B012: Spore Burst could not aim at a King with scales, Blessing not at an egg with a broken shell

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c2_infection`, `test_c5_shields`

## B013: Haste woke pieces that had just arrived

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c6_haste_is_not_for_pieces_that_have_just_arrived`

## B014: Rebuild gave a MegaMech a fourth part it never had

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_b.gd` `test_b5_rebuild_needs_a_lost_part`

## B015: A large attacker could hit a hero with Royal Switch twice

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c7_a_large_attacker_hits_nobody_twice`

## B016: A Pawn hero that became a queen hero stayed on one square

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c12_a_promoted_hero_is_a_whole_queen_hero`

## B017: A stunned Helling woke up by joining a flock

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c12_a_stunned_helling_does_not_wake_by_joining`

## B018: Counter Sigil and EMP stopped a large attacker only for one of its targets

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c7_a_stopped_attack_of_a_large_piece_stops_completely`

## B019: A Knight that killed a Bodyguard got no action back

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_b.gd` `test_b9_charge_counts_a_killed_bodyguard`

## B020: A flock struck with its full damage although a trap had hurt it first

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c7_a_flock_strikes_with_what_a_trap_has_left_of_it`

## B021: Cards could be played where they did nothing

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_c.gd` `test_c8_no_card_is_wasted`, `test_c8_the_card_says_why_it_would_do_nothing`

## B022: The warning about the King was wrong with a Royal Switch near him

- Times seen: 1
- Dates: 2026-12-27
- Status: fixed
- Tests: `test_effects_d.gd` `test_d3_the_king_warning_is_right`

## B023: A step onto the square a Pawn had skipped was told as an attack

- Times seen: 1
- Dates: 2026-12-28
- Status: fixed
- Tests: `test_extra_moves.gd` `test_a_step_onto_the_square_a_pawn_has_skipped_is_no_attack`

## B024: A Pawn with Winged Boots could not take in passing

- Times seen: 1
- Dates: 2026-12-28
- Status: fixed
- Tests: `test_extra_moves.gd` `test_winged_boots_do_not_spoil_en_passant`

## B026: Only in the tests: the test of unlocking failed after the test of online play in the same run

- Times seen: 1
- Dates: 2026-12-28
- Status: fixed
- Cause: it took over the online mode.
- Tests: `test_unlocks.gd` `test_a_person_cannot_pick_a_locked_faction`

## B027: A match report could get lost for ever

- Times seen: 1
- Dates: 2026-12-28
- Status: fixed
- Cause: when the server had no room it was thrown away, when the game was closed while writing the file it was broken, and a match that broke off inside a turn was saved without that turn.
- Tests: `test_reports.gd` `test_a_match_without_internet_is_sent_at_a_later_start_with_internet`, `test_a_server_without_room_is_asked_again_later`, `test_closing_the_game_while_it_writes_does_not_break_the_saved_report`, `test_a_match_is_saved_after_every_move`

## B028: The finished game had no icon when both versions were built at the same time

- Times seen: 1
- Dates: 2026-12-28
- Status: fixed
- Cause: two exports at once get in each other's way. Noticed before it was given out.
- Repair: build one after the other.
- Tests: `test_build.gd` `test_a_finished_game_has_its_icon`

## B029: The page with the match logs stopped with an error when there was no match or a filter found none

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Cause: it measured an empty list. An empty box with a button was left.
- Tests: `test_reports.gd` `test_the_page_of_the_matches_never_measures_an_empty_list`

## B030: When the right mouse button was let go over a card or a button, the view kept turning with the mouse

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Tests: `test_camera.gd` `test_a_drag_that_ends_over_the_cards_ends`

## B031: Seen from high above, a new hero turned its back on the player in its scene

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Tests: `test_entrance.gd` `test_the_piece_faces_the_player_from_every_angle`

## B032: While the view was being turned, the panel explained every piece the mouse passed

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Tests: `test_camera.gd` `test_no_piece_is_explained_while_the_view_turns`

## B033: Royal Switch could be played while the own King was a Dragon of four squares

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Cause: he is never swapped, so the card was wasted. Seen in a match report: the computer did it one turn before it lost.
- Repair: the card cannot be played then.
- Tests: `test_big_pieces.gd` `test_royal_switch_cannot_be_played_for_a_dragon_of_four_squares`

## B034: A King without scales is no target for abilities, but the game did not say so

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Cause: he just did not glow, Railgun passed him, and a click on him cancelled the ability.
- Repair: a click on him says why.
- Tests: `test_hints.gd` `test_an_ability_says_why_it_cannot_hit`

## B035: When a piece of several squares could be attacked, only the square in line glowed

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Cause: a piece in front could hide it, so a winning shot was easy to miss.
- Repair: all squares of the target glow, and a sign floats over it.
- Tests: `test_hints.gd` `test_a_large_target_glows_on_all_its_squares`, `test_the_sign_over_a_target_tells_what_hits_it`

## B036: The cards that stop an attack did not say that abilities still hit

- Times seen: 1
- Dates: 2026-12-29
- Status: fixed
- Tests: `test_keywords.gd` `test_a_card_that_stops_an_attack_tells_what_still_hits`

## B037: Sometimes players cannot reach the server although it runs

- Times seen: 1
- Dates: 2026-12-29
- Status: open
- Cause: one of the four entries of Tailscale takes the connection, but the secure handshake never ends. The game waits 12 seconds, then says that the server cannot be reached, and does not try another entry (`scripts/net/connection.gd`). On 2026-12-29 all four failed because of an outage at Tailscale (their status page: 14:22 to 16:23 UTC); nothing was wrong at home, and since then all work. Short failures of a single entry are known there (issue 23464, open).
- Repair: open. The game should try the next entry by itself.

## B038: One stranger could stop the whole server with match reports of 2 KB that unpack to 2 MB

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Cause: nobody got an answer for more than 25 seconds.
- Repair: a report may only unpack to 512 KB, and all reports together get a tenth of the time.
- Tests: `test_server.gd` `test_reports_of_a_stranger_do_not_stop_the_others`, `test_reports.gd` `test_the_archive_does_not_unpack_everything`, `test_reports_take_only_a_little_of_the_time`

## B039: A line that was told to go but ignored it kept its place on the server for ever

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Tests: `test_server.gd` `test_whoever_ignores_the_goodbye_is_cut_off`

## B040: One address could take all 300 places of the server

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Repair: a gate stands before it: 16 lines for each address.
- Tests: `test_server.gd` `test_the_server_is_locked_in`

## B041: Room codes could be tried without end, and so could forbidden moves

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Cause: 30 codes per second on each line, and forbidden moves were answered with 30 times as many bytes.
- Tests: `test_lobby.gd` `test_nobody_can_try_out_room_codes`, `test_whoever_only_sends_forbidden_moves_has_to_go`

## B042: Online, a cheater could work out the cards of the other player

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Cause: the shuffle started from one of only a billion numbers, and the own hand was enough to find it in about 2 minutes.
- Tests: `test_lobby.gd` `test_the_shuffle_cannot_be_worked_out`

## B043: The container of the server could reach everything else at home

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Cause: it hung in the same network as other programs of the machine, the router and the internet. A break-in would not have stayed inside it.
- Tests: `test_server.gd` `test_the_server_is_locked_in`

## B044: Reports of strangers could use up all the space and the hourly number

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Cause: then online matches were not written down any more.
- Tests: `test_reports.gd` `test_strangers_leave_room_for_the_matches_of_the_server`

## B045: Whoever left an online match had given up, but the server never heard it

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Cause: the line was closed in the same moment, and the other player waited 2 minutes for somebody who would not come back.
- Tests: `test_server.gd` `test_whoever_leaves_has_given_up_and_whoever_is_cut_off_has_not`

## B046: The computer did not see that Stim Pack can take its King

- Times seen: 1
- Dates: 2027-01-01
- Status: fixed
- Cause: `find_kill` only knew strikes, not a hero that strikes or walks, uses Stim Pack and strikes again. Seen in 4 match reports, 3 of them on Hard, where the King fell on turn 4 or 5.
- Repair: Normal and Hard see it, look for an action or two that save him, and win that way themselves.
- Tests: `test_computer.gd` `test_sees_that_a_hero_can_strike_use_stim_pack_and_strike_the_king`, `test_sees_that_a_hero_can_walk_use_stim_pack_and_strike_the_king`, `test_protects_its_king_from_stim_pack`, `test_saves_its_king_with_two_actions_when_one_is_not_enough`, `test_wins_with_stim_pack_itself`

## B047: The computer does not see that its King can be taken after an ability has cleared the way, or after an enemy piece steps out of the line of another one

- Times seen: 1
- Dates: 2027-01-01
- Status: open
- Cause: `enemy_can_kill` and `find_kill` in `scripts/core/computer_player.gd` only try strikes and Stim Pack. Example: Railgun shoots the piece in front of him, then a Rook takes him. In matches between two computers this was possible after about 1.7 % of the turns.
- Repair: open. Trying all of it costs about a thousand times more tries, so it needs a clever choice.

## B048: On Normal the decks win between 43.2 and 57.6 %, on Hard between 39.2 and 60.9 %, the goal is about 50 %

- Times seen: 1
- Dates: 2027-01-01
- Status: fixed
- Cause: since B046 is repaired, the computer uses Stim Pack well, and it shows how strong the ability is: Stim Mania wins too often on both levels, Technology Advancing on Normal, Wings and Claws too seldom. Another cause than B001.
- Repair: new card lists for these three decks in `data/cards.json`, and new numbers for them in `EASY_NOISE`. Now every deck wins 46.5 to 53.6 % on all three levels (11200 matches each). `python tools/sim/balance.py goal` fails with the old lists and passes with the new ones. No rule, cost or card text has changed. Everybody with other deck lists is refused by the server.
- Tests: `test_balance.py`

## B049: Two tests fail as soon as the cards of a deck change, although the game is right

- Times seen: 1
- Dates: 2027-01-01
- Status: fixed
- Cause: `test_a_trap_is_not_told_to_the_enemy` looked for the name of the trap in everything the enemy is told, also in the enemy's own deck and hand. Since Technology Advancing has a Spike Trap itself, it failed whenever that deck was the enemy. In 60 matches the part about the other player never named the trap. `test_a_whole_match_can_be_played_again_from_its_log` wanted more than 60 moves from a match by chance, which now ends after 48.
- Repair: the first test takes the Spike Traps out of the enemy's own cards and checks both decks as the enemy; in the second the player by chance does not end the match in the first 80 moves. Both failed before with the new card lists.
- Tests: `test_lobby.gd` `test_a_trap_is_not_told_to_the_enemy`, `test_match_log.gd` `test_a_whole_match_can_be_played_again_from_its_log`
