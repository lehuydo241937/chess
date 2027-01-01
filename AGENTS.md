# Chess War: rules for Antigravity

You are the implementer. Claude plans the work and reviews your result. You write code and create images.

## How to work

1. Read the task file you were given in `tasks/`. Do exactly what it asks, nothing extra.
2. Read the entries of `docs/FUNCTIONS.md` that belong to the task, and `docs/STRUCTURE.md` for how the code is put
   together. The code follows these notes.
3. Only create or edit the files listed in the task.
4. For a repair or a new function write the test first, and see it fail for the right reason.
5. Run the acceptance commands in the task and fix failures before you finish.
6. Finish with a short report: files changed, commands run, real results. If something failed or was not run, say so.

Godot is 4.6: `D:/Game/Godot/Godot_v4.6-stable_win64_console.exe`. The one in the `PATH` is another version, do not use
it. `tools/tests.py` finds the right one with `--godot <path>` or in the variable `GODOT`.

## Hard rules

- No comments in code or settings, in any language, and no Python docstrings. A shebang line is allowed. Use clear names
  instead.
- No directives such as `@warning_ignore`, `# noqa` or `# type: ignore`. Fix the cause.
- Do not edit any `.md` file, `quality/`, `tasks/` or `.claude/`. Your own chat summaries in `chat hist/` are the exception.
- Do not change `config/version` in `project.godot` unless the task names the new version, which only the user decides, and
  no numbers in `data/` unless the task names them.
- Do not commit, push, or open pull requests.
- Do not add a dependency unless the task names it.
- Never weaken, skip or delete a test or a check to make it pass.
- Never open `chesswar.md`, `server/home.txt`, `build/matches/` or `chat hist/full history/`, in no way, also not with a
  shell command. They are private.
- Never connect to the home server.
- A change of the rules or of the computer player goes into `tools/sim/fast.cpp` too.

## Known repeated mistakes

Every item below has already happened at least twice. Your work must not repeat any of them.

@[Red card list](quality/red-card.md)

## Mistakes seen once

@[Yellow card list](quality/yellow-card.md)
