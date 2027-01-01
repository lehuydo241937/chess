# 008: v0.0.4, and an installer that updates an older version

## Goal

The user has named the new version: **v0.0.4**. One installer has to do the right thing by itself: update the game if an older
version is on the PC, install it if not.

Read the entry "Installer" in `docs/FUNCTIONS.md` and the part "An installer" in `README.md` first.

## Files you may edit

- `project.godot`: only `config/version`, from `0.0.3` to `0.0.4`
- `tools/installer.iss`
- `tools/installer.py`

## Requirements for `tools/installer.iss`

The `AppId` stays as it is, because Windows and the published v0.0.3 know the game by it. "Installed" means: under
`HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\<AppId>_is1` there is an entry, and `ChessWar.exe` is in the folder
that `InstallLocation` names. The installed version is `DisplayVersion`. Versions are compared as numbers, so `0.0.10` is newer
than `0.0.4`. Use the functions of Inno Setup 6 for that.

1. **Not installed:** everything as today: choice of the folder, desktop shortcut, install. An entry whose folder or
   `ChessWar.exe` is gone counts as not installed, and then the page for the folder is shown too.
2. **Older version, or a version that cannot be read:** the first page says, with the real numbers, "Chess War 0.0.3 is on this
   PC. It will be updated to 0.0.4. Your settings and unlocked factions stay as they are." The button that starts it is
   called "Update". No page for folder or shortcuts. The game is replaced in its own folder. The shortcut in the start menu is
   written anew. The one on the desktop is written anew only if it is there, so that nobody gets back one they have deleted.
3. **Same version:** the same way, with the text "Chess War 0.0.4 is already on this PC. It will be installed again, in case a
   file is broken." and the button "Repair".
4. **Newer version:** a message "A newer Chess War (0.0.5) is on this PC. Nothing has been changed.", then the installer ends
   with an exit code that is not 0. With `/VERYSILENT /SUPPRESSMSGBOXES` no window appears, and the exit code is the same.
5. Silent runs decide in the same way. `/DIR=` has no effect when the game is installed: an update always goes into the
   folder where the game is.
6. If the game is running, the installer offers to close it, as Inno Setup does by itself. Do not switch that off.
7. One line in the log of Inno Setup (`/LOG=`) says what was decided: `Chess War: new`, `Chess War: update from 0.0.3`,
   `Chess War: repair` or `Chess War: newer 0.0.5 found`.
8. The installer never touches the saves and settings of the player.
9. No comments, in no form (`;`, `//`, `{ }`, `(* *)`).

## Requirements for `tools/installer.py`

1. `--older <path>` names an earlier installer, for `--check` only. `--check` without `--older` does the cases a and c to e below.
2. `--check` still refuses to run if Chess War is installed on this PC or has shortcuts, as today.
3. It tries these cases, each with the real installers, all with `/LOG=` into a temporary folder, and prints for each
   `ok` or `FAIL` with words:
   - a. **New PC:** what is checked today, and the line `Chess War: new` in the log.
   - b. **Update:** the older installer puts the game into a folder; then the new one runs with another `/DIR=`. The game is in
     the first folder with the new files, nothing is in the other one, there is one entry in Windows with the new version,
     both shortcuts are right, and the log tells the old version. Once more with the shortcut on the desktop deleted before the
     update: it does not come back, the one in the start menu is right.
   - c. **Same version:** one byte of the installed `LICENSES.txt` is changed, the installer runs again, and the file is right
     again.
   - d. **Newer version:** `DisplayVersion` in the registry is set to `99.0.0`. The installer ends with an exit code that is
     not 0, and the game file has the same time of change as before.
   - e. **Folder gone:** the game's folder is deleted but the entry is there. The installer puts the game into the folder
     given with `/DIR=`, and the log says `Chess War: new`.
   - f. In all cases together: the folder with the saves of the player (find out where the game keeps them: `project.godot` and
     Godot's rules for `user://`) has the same files with the same content before and after, or is still missing.
4. At the end, also after an error or Ctrl+C, the game is removed, and folders, entry and shortcuts are gone.
   Only what the check itself has put there may be removed.
5. Comparing the 1 GB game file takes time: work out the digest of each source file once.
6. `build` stays as it is.

## Acceptance

```
python tools/tests.py test_notes --godot D:/Game/Godot/Godot_v4.6-stable_win64_console.exe
python tools/comments.py
python tools/installer.py --help
```

Compile the script once to prove that it is right, with two small text files instead of the game and the licences, and with the
output in a temporary folder outside of the project. The compiler is
`C:/Users/ADMIN/AppData/Local/Programs/Inno Setup 6/ISCC.exe`; the names it needs are in `build` in `tools/installer.py`, and the
pictures are in `build/installer`.

**Do not run any installer**, neither the compiled one nor the ones in `build/`, and do not run `--check` or a build. They
change this PC. Claude does that.
