# 003: The test of the notes reads the new card lists

## Goal

The bug list `docs/BUGS.md` is gone. Its entries are now cards in `quality/yellow-card.md` and `quality/red-card.md`. `tests/test_notes.gd` has to check these.

## Files you may edit

- `tests/notes.gd`
- `tests/test_notes.gd`

## Format of a card

Read both lists. Code fences are templates and are left out. A card starts at `## BNNN: title` and ends at the next heading. Its fields are lines such as `- Status: fixed` and ``- Tests: `test_file.gd` `test_name`, `test_other_name` ``. The way tests are named is the same as before, so `Notes.tests_in` can read that line.

## Requirements

1. `tests/notes.gd`: instead of `BUGS` two constants for the two lists, and a function that gives all cards of a list with number, title and fields. A code fence that is never closed, or a line outside of fences that starts with `##` but is no right card heading, must make a test fail. It must never be left out silently.
2. `test_every_fixed_bug_has_a_card_and_a_test` becomes a test for both lists: every card has a number `B` and digits, no number is used twice in both lists together, every card is `open` or `fixed`, every fixed card names at least one test, and every test named on any card exists.
3. `test_every_red_card_is_a_mandatory_test` stays as strict as it is: every red card has its line in the table "Mandatory tests from red cards" of `docs/MANDATORY.md`, and all of its tests are mandatory.
4. A new test that both lists are really read: together they hold at least 48 cards, and their numbers run from B001 to the highest one without a gap. How many of them are yellow or red does not matter, because a yellow card moves to the red ones when its mistake comes back.
5. The other tests of the file stay as they are. No comments.

Prove that the tests can fail: change the two lists in your head only, do not edit them. Instead give the function that reads cards the text of a list, so that a test can hand it broken samples: a fence that is never closed, `##B001: x`, a fixed card without tests.

## Acceptance

```
python tools/tests.py test_notes --godot D:/Game/Godot/Godot_v4.6-stable_win64_console.exe
```

`docs/FUNCTIONS.md` already names files that two other tasks create right now (`tools/gate.py`, `tools/cards.py`, `.githooks/pre-push`, `.github/workflows/pr-gate.yml`). If `test_everything_named_is_where_the_note_says` fails only because of these files, say so in the report and leave it.
