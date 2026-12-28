# Working on Chess War

Rules for every change. `README.md` says where things are and how to build, `docs/STRUCTURE.md` how the
code is put together, `docs/GAME_RULES.md` how the game is played.

## Code

- No comments in the code, in no language: no `#`, `//`, `/* */` and no Python docstrings. Only the
  first line of a shell script (`#!/bin/sh`) stays. Good names explain what the code does; what still has to be
  explained goes into `docs/STRUCTURE.md`.
- `python tools/comments.py` must find 0 comments before every commit; `--remove` takes them out.

## Proof

- Every change comes with proof that it works: a screenshot or a screen recording of the change itself in
  the running game, taken from the finished build. Show it to the user together with the report.
- For a change that cannot be seen, show the game still running and the output of the check that proves it.
- Tests are still needed. They do not replace the picture.

## Version

- Versions are `vX.Y.Z`. The current one is `config/version` in `project.godot`.
- Every update raises the last number by one: v0.0.2, v0.0.3 ... v0.0.10, v0.0.11.
- The first two numbers change, and the last one goes back to 0, **only when the user has allowed it**.
- The zip for itch.io is `build/itch/ChessWar-vX.Y.Z.zip`. The zip of an earlier version is never overwritten.

## Dev log

- Every update has a brief dev log, `docs/devlog/vX.Y.Z.md`, with screenshots of the things that were
  updated in `docs/devlog/vX.Y.Z/`. One picture for each item that can be seen.
- It is written for players and ready to paste into itch.io: New, Changed, Fixed, in plain words. Nothing
  about the server or online play, because the version on itch.io has none.
- The text of the dev log is also part of the report to the user.

## An update, step by step

1. Raise the version in `project.godot`.
2. `python tools/comments.py`, then all tests; after a change of the rules also `balance.py check`.
3. Build both versions and the zip (`README.md`, "Building the game").
4. Take the screenshots or recordings from the finished build (`tools/film.gd`, `tools/gif.py`; how: `docs/STRUCTURE.md`).
5. Write the dev log with these pictures.
6. Commit. Uploading to GitHub and updating the server need the user's yes every time.
