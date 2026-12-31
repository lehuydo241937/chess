# 001: The comment checker also reads settings files

## Goal

`tools/comments.py` finds comments in every kind of code and settings file this project uses, and there are none left.

## Files you may create or edit

- `tools/comments.py`
- `tests/test_comments.py` (new)
- `project.godot`, `server/project.godot` and any other file in which the extended checker finds a comment: only take the comment out

## Requirements

1. Everything it finds today it still finds, and `--remove` still works.
2. New kinds of files:
   - `.yml .yaml .conf .toml .cfg .ini`, `.gitignore`, `.gitattributes`, `.editorconfig`: `#` at the start of a line or after a space, outside quotes. In `.gitignore` and `.gitattributes` only at the start of a line. `.cfg` and `.ini` also `;` at the start of a line.
   - `project.godot`, `.iss`: `;` at the start of a line, spaces before it allowed. Text values in `project.godot` can go over several lines, and a `;` inside them is no comment. In `.iss` also `//` at the start of a line.
   - `.css`: `/* */` outside strings.
   - `.js .mjs`: `//` and `/* */` outside strings, template literals and regular expressions.
   - `.html .svg`: `<!-- -->`, and what stands inside `<script>` as JavaScript and inside `<style>` as CSS, with the line number of the whole file. A `<script>` whose `type` is not JavaScript is skipped.
   - Files without an ending inside `.githooks/`: like `.sh`.
3. A shebang on line 1 stays allowed in shell files and Python.
4. `.tscn`, `.tres`, `.import` and `.uid` are written by Godot and are not looked at.
5. A file that cannot be read or parsed is printed and makes the checker end with 1. It never counts as clean.
6. The last line also says how many files were looked at, for example `0 comments found in 197 files`. The exit code stays as it is: 0 without comments, 1 with comments.
7. Standard library only. No comments and no docstrings in your files. Samples of comments in the tests stand in strings.

## Tests

`unittest`, in `tests/test_comments.py`. The test imports `tools/comments.py` by its path and works from any folder. For each group of kinds at least one comment that is found and one look-alike that is not: a URL in a JavaScript string, `//` inside a regular expression, `/*` in a CSS string, `"#fff"` in YAML, `#` in a quoted value, a `;` inside a text value of `project.godot`, a shebang. Also the right line number for a comment inside a script of an HTML file, `--remove` on one sample of each new kind, and an unreadable file.

Write the tests first and see them fail.

## Acceptance

```
python -m unittest discover -s tests -p "test_comments.py"
python tools/comments.py
D:/Game/Godot/Godot_v4.6-stable_win64_console.exe --headless --path . -s tests/run_tests.gd -- test_build
git diff --stat
```

The first three end with 0. The diff shows no file outside of the list above.
