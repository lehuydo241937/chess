# 004: The balance tool says whether the decks reach the goal

## Goal

`tools/sim/balance.py` prints the win rates of the eight decks, but nobody is told when a deck is too strong or too weak.
A new word `goal` measures all three levels and fails if a deck is outside the goal. Card B048 needs this as its check.

Besides, the tool must not use nearly the whole processor any more: with 26 of 32 threads the user's laptop switched off
twice.

## Files you may edit

- `tools/sim/balance.py`
- `tests/test_balance.py` (new)

## Requirements

1. A constant `GOAL = (45.0, 55.0)`: the lowest and the highest win rate in percent that is allowed on every level.
2. A function `outside(rates, names, goal=GOAL)` without side effects. `rates` are numbers between 0 and 1 as `rates()`
   returns them. It returns a list of `(name, percent)` for every deck below the lowest or above the highest value, in the
   order of the decks, with `percent` rounded to one place after the point. The rounded value is the one that is compared,
   so exactly 45.0 and exactly 55.0 are inside. A rate that is not a number (`nan`) counts as outside, because a deck
   without matches has not been checked.
3. `python tools/sim/balance.py goal` plays Easy, Normal and Hard one after the other with `--games`, `--seed`, `--threads`
   and `--set` as for `play`, prints for each level the same report as `play`, and after each report either
   `All decks are between 45.0 and 55.0 %.` or one line per deck outside, for example
   `OUTSIDE: Stim Mania 60.9 %`. It always plays all three levels. The exit code is 1 if any deck on any level was
   outside, otherwise 0. `--level` has no effect on `goal`.
4. When no number of threads is given, `play` and `goal` use half of the processor's threads, at least 1.
5. The text of the help (`ABOUT`) names `goal` with one line in the style of the others.
6. `play` and `check` keep their behaviour and their output, apart from requirement 4.

`tests/test_balance.py` uses `unittest` and loads the tool as `tests/test_cards.py` loads `tools/cards.py`. It needs no
compiler and plays no matches: the function that plays is replaced for the tests of `goal`. It tests at least: a deck above,
a deck below, both borders, `nan`, the order, exit code 0 and 1, a deck that is outside only on the first level, that all
three levels are played, and the number of threads without `--threads`.

Write the tests first and see them fail.

## Acceptance

```
python -m unittest discover -s tests -p "test_*.py"
python tools/comments.py
```

Do not start the matches yourself: no `balance.py play`, `goal` or `check`, and no other long work. Claude does that.
