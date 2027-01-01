# 007: Two tests must not depend on the cards of a deck

## Goal

Card B049. The card lists of three decks have changed (task 005), and now two tests fail although the game is right:

- `tests/test_lobby.gd` `test_a_trap_is_not_told_to_the_enemy` fails in about half of its runs. The enemy may be Technology
  Advancing, whose own deck now holds a Spike Trap, and players are told their own deck. So the name of the trap is found
  there. The secret itself is kept: the part about the other player never names it.
- `tests/test_match_log.gd` `test_a_whole_match_can_be_played_again_from_its_log` fails always. Its first match by chance takes
  the King after 48 moves, and the test wants more than 60.

## Files you may edit

- `tests/test_lobby.gd`
- `tests/test_match_log.gd`

Only these two tests. No code of the game, no data.

## Requirements

1. `test_a_trap_is_not_told_to_the_enemy`: before the trap is played, take every `spike_trap` out of the hand, the deck and
   the discard pile of the enemy (player 1). The strict check stays: the name must be nowhere in the whole message to the
   enemy. Besides, play the test for both cases, the enemy with Technology Advancing and the enemy with Wings and Claws, so
   that it no longer depends on who gets White by lot. The sides are drawn by lot in the lobby, so open matches until both
   cases have been seen, with an upper limit of tries after which the test fails.
2. `test_a_whole_match_can_be_played_again_from_its_log`: as long as fewer than 80 moves have been made, the player by chance
   leaves out the actions that would end the match (try the action on a copy of the match to find out). After that everything
   is allowed as before. The check for more than 60 moves and all other checks stay as they are. It must hold for
   every deck list, not only for the ones of today, so do not look for a lucky seed.
3. Neither test may become weaker, and no check may be taken out.

## Acceptance

Run the first command ten times, because the sides are drawn by lot. All ten have to pass.

```
python tools/tests.py test_lobby --godot D:/Game/Godot/Godot_v4.6-stable_win64_console.exe
python tools/tests.py test_match_log --godot D:/Game/Godot/Godot_v4.6-stable_win64_console.exe
python tools/comments.py
```

Run only these two test files, not all tests.
