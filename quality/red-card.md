# Red cards

Mistakes that were seen twice or more. Nothing is uploaded unless all checks in here pass.

A card looks like this:

```
## B001: Short name of the mistake

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: fixed
- Cause: ...
- Repair: ...
- Tests: `test_file.gd` `test_name`
- Check: `python tools/tests.py test_file`
```

`Check` is a must: one command that ends with 0 when all is well, and with something else when the mistake is back. The
tests are mandatory as well, see `docs/MANDATORY.md`. A red card is never deleted.

# List

## B025: A card promised one more move, but the move could not be made

- Times seen: 3
- Dates: 2026-12-25, 2026-12-28, 2026-12-29
- Status: fixed
- Cause: first Stim Pack and Overdrive Stim did nothing before the piece had moved. Then the move of Haste, Stim Pack and Overdrive Stim cost an action that nobody had left. The move of Stim Pack still cost one a day later.
- Repair: the piece gets a free move that needs no action, in one place for all three (`grant_free_move`).
- Tests: `test_extra_moves.gd`, `test_effects_c.gd` `test_c6_one_more_move`, `test_c6_overdrive_and_stim`
- Check: `python tools/tests.py test_extra_moves && python tools/tests.py test_effects_c`
