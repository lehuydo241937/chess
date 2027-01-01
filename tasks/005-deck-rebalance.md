# 005: New card lists for three decks

## Goal

Since the computer knows how to use Stim Pack, Stim Mania and Technology Advancing win too often and Wings and Claws too
seldom (card B048). Claude has measured new card lists with about 425,000 matches. No rule, no cost and no card text changes.

## Files you may edit

- `data/cards.json`
- `scripts/core/computer_player.gd`

## Requirements

1. In `data/cards.json`, `decks`, the line `"cards"` of these three decks becomes exactly this, also in this order, because
   the order is part of how a deck is shuffled:

   Technology Advancing:

   ```
   {"rite_supporter": 2, "rite_archer": 5, "rite_fighter": 2, "rite_tanker": 2, "blueprints": 4, "dimension": 1, "insight": 1, "aegis": 1, "mend": 2, "longscope": 1, "minefield": 1, "royal_switch": 1, "plate_armor": 1, "spike_trap": 1}
   ```

   Stim Mania:

   ```
   {"rite_supporter": 1, "rite_archer": 3, "rite_fighter": 3, "rite_tanker": 2, "overdrive": 4, "iron_sword": 2, "jump_jets": 1, "rune_might": 1, "war_cry": 1, "mend": 2, "conscription": 1, "spike_trap": 2, "dimension": 1, "plate_armor": 1}
   ```

   Wings and Claws:

   ```
   {"rite_supporter": 3, "rite_archer": 2, "rite_fighter": 2, "rite_tanker": 3, "egg_wings": 2, "incubate": 2, "wyrmfire": 2, "aegis": 1, "backdraft": 1, "royal_switch": 1, "counter_sigil": 1, "dragonscale": 1, "dimension": 1, "insight": 2, "haste": 1}
   ```

2. In `scripts/core/computer_player.gd`, `EASY_NOISE`: Technology Advancing 4.5 (was 4.8), Stim Mania 2.8 (was 3.1), Wings and
   Claws 2.7 (was 2.3). The five other numbers stay.
3. Nothing else changes in these two files: not the other decks, no line ends, no indentation.

## Acceptance

Each of the three decks has 25 cards, and `git diff --stat` shows 3 changed lines in `data/cards.json` and 2 in
`scripts/core/computer_player.gd`.

```
python tools/tests.py test_computer --godot D:/Game/Godot/Godot_v4.6-stable_win64_console.exe
python tools/comments.py
```

Run only this one test file with Godot, not all tests, and play no matches with `balance.py`. Claude does that.
