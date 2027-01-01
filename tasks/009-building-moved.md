# 009 One message names the new place of the building guide

## Goal

`README.md` is now the page for players. Everything for developers, with the part "Building the game", is in `docs/DEVELOPING.md`.
`tools/installer.py` still sends people to `README.md`.

## Files that may be edited

- `tools/installer.py`

## Requirements

- In `build()`, the message for a missing file says: `<file> is missing. docs/DEVELOPING.md, "Building the game", tells how to make it.`
- Nothing else changes.

## How it is accepted

- `git diff tools/installer.py` shows one changed line.
- `python tools/comments.py` finds 0 comments.
- `python tools/installer.py --help` ends with exit code 0.
- Do not run the installer, `--check` or a build. Do not commit.
