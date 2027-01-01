# 006: The notes may name Python tests

## Goal

Some tools are tested in Python (`tests/test_balance.py`, `tests/test_cards.py`, `tests/test_comments.py`). When a card or an
entry of `docs/FUNCTIONS.md` names such a test, `Notes.tests_in` leaves it out without a word, so nobody notices if it does
not exist. Card B048 will name `test_balance.py`.

## Files you may edit

- `tests/notes.gd`
- `tests/test_notes.gd`

## Requirements

1. `Notes.tests_in` also reads names of files that start with `test_` and end with `.py`, in the same way as `.gd`: the tests
   after the file belong to it, and a file without a test name stands for the whole file.
2. `Notes.has_test` looks in a `.py` file for `def <name>(`, in a `.gd` file for `func <name>(` as before.
3. The tests named in the table "Mandatory functions" and "Mandatory tests from red cards" of `docs/MANDATORY.md` have to stay
   Godot tests, because `tools/tests.py mandatory` only runs those. `test_every_mandatory_test_exists` fails if one of
   them ends with `.py`.
4. New tests in `tests/test_notes.gd`, written first and seen failing: a fixed card with an existing Python test is right;
   one whose Python file or whose Python test does not exist is rejected; a line that names a Python and a Godot test gives
   both with the right file.
5. Everything else stays as it is, no check becomes weaker.

## Acceptance

```
python tools/tests.py test_notes --godot D:/Game/Godot/Godot_v4.6-stable_win64_console.exe
python tools/comments.py
```

Run only this one test file with Godot, not all tests.
