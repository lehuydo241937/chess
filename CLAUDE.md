# Working on Chess War

Rules for every change. `README.md` says where things are and how to build, `docs/STRUCTURE.md` how the
code is put together, `docs/FUNCTIONS.md` what every function is, does and where it is,
`docs/GAME_RULES.md` how the game is played.

## Code

- No comments in the code, in no language: no `#`, `//`, `/* */` and no Python docstrings. Only the
  first line of a shell script (`#!/bin/sh`) stays. Good names explain what the code does; what still has to be
  explained goes into `docs/STRUCTURE.md`.
- `python tools/comments.py` must find 0 comments before every commit; `--remove` takes them out.

## The note of all functions

- `docs/FUNCTIONS.md` tells for each function of the game what it is, what it does, where it is in the code and
  which tests watch it. The code follows this note, not the other way round: for something new write the entry
  first, then the code.
- Every change of the code comes with the change of `docs/FUNCTIONS.md` in the same commit.

## Bugs, yellow cards, red cards

- Every bug, error or issue goes into the bug list in `docs/BUGS.md` as soon as it shows up. Look for it in the
  yellow and red cards first.
- Fixed, with a test that failed before: it moves to the yellow cards.
- A yellow card that happens again moves to the red cards, and its tests go into `docs/MANDATORY.md`.
- `docs/MANDATORY.md` lists the functions that must always work and the tests that must always pass. If one of
  them fails: no commit, no build, no upload. Only the user can take something off that list.
- `python tools/tests.py mandatory` runs them. `tests/test_notes.gd` checks that all three notes fit the code.

## Proof

- Every change comes with proof that it works: a screenshot or a screen recording of the change itself in
  the running game, taken from the finished build. Show it to the user together with the report.
- For a change that cannot be seen, show the game still running and the output of the check that proves it.
- Tests are still needed. They do not replace the picture.

## Version

- Versions are `vX.Y.Z`. The current one is `config/version` in `project.godot`.
- **Only the user says what the version is.** An update changes none of its three numbers by itself; it stays
  the same until the user names a new one.
- The zip for itch.io is `build/itch/ChessWar-vX.Y.Z.zip`. An earlier zip is never overwritten: if there is
  already one with this version, `tools/release.py` moves it to `build/itch/old/<when it was made>/`.

## Dev log

- Every version has a dev log, `docs/devlog/vX.Y.Z.md`, with screenshots of the things that were
  updated in `docs/devlog/vX.Y.Z/`. One picture for each item that can be seen. Every update is added to the
  dev log of the current version.
- **It must include all changes of the game, also the small ones, and all of the balancing.** Every changed number
  stands there with its old value; so do changed rules, the mistakes of the computer, the win rates of all decks before
  and after, card texts, controls, colours and fixes. Short sentences, but nothing left out and no "several bugs".
- Do not write it from memory. Go through `git diff <last commit of the version before> HEAD` for `data`, `scripts`,
  `project.godot`, `docs/GAME_RULES.md` and `docs/BUGS.md`, and check at the end that each change is in the dev log.
- It is written for players and ready to paste into itch.io: New, Balance, Changed, Fixed, in plain words. Nothing
  about online play, because the version on itch.io has none. If the game sends something new to the maker, the
  dev log says so.
- What an update adds to the dev log is also part of the report to the user.

## An update, step by step

1. Leave the version in `project.godot` as it is, unless the user has named a new one.
2. `python tools/comments.py`, then all tests (`python tools/tests.py`); after a change of the rules also
   `balance.py check`. The notes are up to date: `FUNCTIONS.md`, `BUGS.md`, `MANDATORY.md`.
3. Build both versions and the zip (`README.md`, "Building the game").
4. Take the screenshots or recordings from the finished build (`tools/film.gd`, `tools/gif.py`; how: `docs/STRUCTURE.md`).
5. Add the update to the dev log of the current version, with these pictures.
6. Commit. Uploading to GitHub and updating the server need the user's yes every time.
