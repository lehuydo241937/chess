# 002: Card checker and gate

## Goal

One command that says whether something may be uploaded, and that runs by itself before every upload.

## Files you may create

- `tools/cards.py`
- `tools/gate.py`
- `tests/test_cards.py`
- `.githooks/pre-push`
- `.github/workflows/pr-gate.yml`

## Format of a card

The lists are `quality/yellow-card.md` and `quality/red-card.md`. Read both for the format. Code fences in them are templates and are left out. A card starts at a heading `## BNNN: title` and ends at the next heading or at the end of the file. Fields are lines such as `- Times seen: 2`, `- Status: open` and ``- Check: `command` ``.

## Requirements for `tools/cards.py`

1. Functions that can be tested without files: one that turns the text of a list into cards, one that finds what is wrong with the two lists.
2. These are errors, each with the file and the number or line it is about:
   - a yellow card that was not seen exactly 1 time;
   - a red card that was seen fewer than 2 times, or without a number;
   - a red card without a check;
   - a card without `Dates`, or with a `Status` other than `open` or `fixed`;
   - a red card with another number of dates than times seen;
   - a fixed card without `Tests`;
   - a number used more than once in both lists together;
   - a list that is missing or empty of any `# List` heading;
   - a code fence that is never closed;
   - outside of code fences, every line whose first character that is no space is `#` and that is neither a right card heading at the start of the line nor a level 1 heading without a card number. So `##B001: x`, `### B001: x`, `# B001: x`, `## b001: x`, `  ## B001: x` and `## B001 x` are all errors.
   What cannot be read is always an error and never counts as empty.
3. Run directly, it first looks for errors and ends with 1 if there is one. Then it runs the check of every red card from the folder of the project through the shell, two at a time, prints `PASS` or `FAIL` with number and title, and for a failure what the command said. All checks run even if one fails. It ends with 1 if one failed. `--format` leaves the checks out.
4. Works with LF and CRLF.

## Requirements for `tools/gate.py`

1. Runs, one after the other: `tools/comments.py`, `tools/cards.py`, the Python tests (`python -m unittest discover -s tests -p "test_*.py"`), `tools/tests.py`. It uses the Python it was started with.
2. It stops at the first step that fails, names that step and ends with 1. If all pass, it says so and ends with 0. It shows the output of the steps while they run.
3. Godot comes from the variable `GODOT`, as in `tools/tests.py`. If the variable is missing and there is no `godot` in the path, it says so before the first step and ends with 1.

## Requirements for the other two

1. `.githooks/pre-push`: a POSIX `sh` script that runs `python tools/gate.py` and passes on its exit code. LF line endings.
2. `.github/workflows/pr-gate.yml`: on `pull_request` and on `push` to `main`, `permissions: contents: read`, `ubuntu-latest`, `timeout-minutes: 45`, one job named `gate`. It checks out the code, sets up Python 3.12, downloads Godot `4.6-stable` for Linux and checks its SHA512 the way `server/Dockerfile` does, keeps the imported `.godot` folder in a cache, runs `godot --headless --path . --import`, then `python tools/gate.py` with `GODOT` set.

Standard library only. No comments and no docstrings in any of these files.

## Tests

`unittest`, in `tests/test_cards.py`. The test imports `tools/cards.py` by its path and works from any folder. Cover: LF and CRLF, templates in code fences are left out, every error above one by one, a pair of right lists without errors, and that the real two lists have none. Also run `tools/cards.py` itself on a folder made for the test with a red card whose check fails, and one whose check passes, and look at the exit code. For this the folder of the project may be given with `--root`.

Write the tests first and see them fail.

## Acceptance

```
python -m unittest discover -s tests -p "test_cards.py"
python tools/cards.py --format
```

Both end with 0. Do not run the whole gate: the reviewer does that, because other tasks run at the same time.
