# Working on Chess War

Rules for every change. The way of working is the one of the user's project 3DCity; what is special about this game comes
on top. `docs/DEVELOPING.md` says where things are and how to build, `docs/STRUCTURE.md` how the code is put together,
`docs/FUNCTIONS.md` what every function is, does and where it is, `docs/GAME_RULES.md` how the game is played.
`README.md` is the page for players: how to install and play, in plain words and without commands.

## Who does what

| Work | Who |
|---|---|
| Analyse, plan, write the tasks, check the results, look after the two card lists and the notes, build, film, commit | Claude |
| Write and repair code, create images | Antigravity (`agy`, rules in `AGENTS.md`) |

Claude writes and repairs no code itself, not even a small mistake. If a result is not good enough, Claude improves the
task and hands it to `agy` again.

Claude may edit directly: `.md` files, `.gitignore`, `.gitattributes`, `.claude/`. Everything else is code, also tests,
tools, shaders, scenes, settings of Godot and the numbers in `data/`.

## A task, step by step

1. Write the entry in `docs/FUNCTIONS.md` if something is new or changes.
2. Write the task into `tasks/NNN-name.md`: goal, files that may be edited, requirements, how it is accepted.
3. Hand it over:

   ```bash
   agy --mode auto --settings .claude/agy.json --output-format json --print-timeout 10m -p "Read AGENTS.md, then complete tasks/NNN-name.md" < /dev/null
   ```

   Always with `< /dev/null`, or `agy` waits for input for ever. Always with `.claude/agy.json`: it keeps `agy` away from
   the files that name the home server or belong to players. Never `--dangerously-skip-permissions`.
4. Tasks that share no file and do not need each other run at the same time, three at most. For long work (balance,
   rendering, building) `agy` only writes the code, and Claude runs it in the background.
5. Check it: read the diff, run the tests, try the function in the game. Do not believe a report that is not checked.
6. A mistake goes into the card lists first, then back to `agy`, in the same conversation: `--conversation <conversation_id>`.

## Code

- No comments in the code or in settings files, in no language: no `#`, `//`, `/* */`, `;`, `<!-- -->` and no Python
  docstrings. Only the first line of a shell script (`#!/bin/sh`) stays. Good names explain what the code does; what still
  has to be explained goes into `docs/STRUCTURE.md`.
- `python tools/comments.py` must find 0 comments before every commit; `--remove` takes them out.
- It knows the kinds of files listed in it. Before a new kind of code file is used, a task adds that kind to the checker,
  because unknown files are not looked at.

## The note of all functions

- `docs/FUNCTIONS.md` tells for each function of the game what it is, what it does, where it is in the code and
  which tests watch it. The code follows this note, not the other way round: for something new write the entry
  first, then the code.
- Every change of the code comes with the change of `docs/FUNCTIONS.md` in the same commit.

## Two card lists

- `quality/yellow-card.md`: mistakes that were seen exactly once.
- `quality/red-card.md`: mistakes that were seen twice or more.

Every bug, error or issue in code that is committed or in a finished build goes there as soon as it shows up, before
anybody repairs it. Look for it in both lists by its cause, not by its words:

1. Not there: a new yellow card, seen 1 time, status `open`.
2. A yellow card: it moves to the red cards, keeps its number, is counted up and gets a `Check`, one command that finds it.
   Its tests go into `docs/MANDATORY.md`.
3. A red card: count it up and make its check stricter, because the old one let the mistake through.

A repair needs a test that failed before. Then the status is `fixed`. No card is ever deleted.

`docs/MANDATORY.md` lists the functions that must always work and the tests that must always pass. If one of them fails:
no commit, no build, no upload. Only the user can take something off that list. `python tools/tests.py mandatory` runs them.

## The gate

`python tools/gate.py` must pass before every upload and every pull request. It checks that

- there are no comments;
- the cards can be read and are in the right list, and every red card has a check that passes;
- all tests pass.

`.githooks/pre-push` runs it by itself (once in a fresh copy: `git config core.hooksPath .githooks`). Never go around it
with `--no-verify`. It needs Godot 4.6 in the variable `GODOT`.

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
  `project.godot`, `docs/GAME_RULES.md` and `quality/`, and check at the end that each change is in the dev log.
- It is written for players and ready to paste into itch.io: New, Balance, Changed, Fixed, in plain words. Nothing
  about online play, because the version on itch.io has none. If the game sends something new to the maker, the
  dev log says so.
- What an update adds to the dev log is also part of the report to the user.

## An update, step by step

1. Leave the version in `project.godot` as it is, unless the user has named a new one.
2. The tasks are done and checked. `python tools/gate.py` passes; after a change of the rules also `balance.py check`, after a
   change of rules, cards, abilities, deck lists or the computer player `balance.py goal --games 200`.
   The notes are up to date: `FUNCTIONS.md`, the two card lists, `MANDATORY.md`. So is `README.md`, if the installer, the rules,
   the controls or the decks have changed.
3. Build both versions and the zip (`docs/DEVELOPING.md`, "Building the game").
4. Take the screenshots or recordings from the finished build (`tools/film.gd`, `tools/gif.py`; how: `docs/STRUCTURE.md`).
5. Add the update to the dev log of the current version, with these pictures.
6. Commit. Uploading to GitHub and updating the server need the user's yes every time.
