# Chess War

Chess with heroes, cards and four factions, for two players on one PC or online, or against
the computer. Made with Godot 4.6.

- **Play:** open the project in Godot and press F5, or run `build/ChessWar.exe`.
- **Rules:** *How to play* in the main menu for what holds for everyone, *Compendium* for the
  factions with their models and cards. Full notes, including which rules were
  invented to fill gaps in the design document: `docs/GAME_RULES.md`.
- **Structure:** folders, layers and how they work together: `docs/STRUCTURE.md`. What every function is, does and where it is: `docs/FUNCTIONS.md`.
- **Mistakes and mandatory tests:** `quality/yellow-card.md`, `quality/red-card.md`, `docs/MANDATORY.md`.
- **Who does what:** `CLAUDE.md` plans and checks, `AGENTS.md` writes the code, `tasks/` has the orders.
- **Matches people played:** `python tools/matches.py` fetches the reports and opens a page with all of them.

## Where things are

| What | Where |
|---|---|
| Hero stats, names, models, size (`occupy`) | `scripts/piece_config.json` |
| Abilities, cards, decks | `data/skills.json`, `data/cards.json` |
| Rules engine (no graphics) | `scripts/core/`, `scripts/movements.gd` |
| Match on screen | `scenes/world.tscn`, `scripts/match_monitor.gd`, `scripts/piece.gd`, `scripts/view/` |
| Transformation scenes | `scripts/view/entrance.gd` (who does what when), `scripts/view/stage_props.gd` (dragon, tentacles), `scr/shader/transform.gdshader` (new model), `scr/shader/old_piece.gdshader` (old piece) |
| Playing online | `scripts/net/lobby.gd` (the server: rooms, matches, who is told what), `wire.gd` (a match as one player may know it), `connection.gd` (the game's end, autoload `Online`), `scripts/ui/room_half.gd`; address of the server: `data/online.json`; running it: `server/README.md` |
| Menus and HUD | `scripts/menu.gd`, `scripts/ui.gd`, `scripts/ui/` |
| Screen before a match | `scripts/ui/setup_view.gd` (the whole), `deck_half.gd` (one player), `flip_tray.gd` (logos that turn into decks), `match_config.gd` (settings), `choice_bar.gd` (PVE, Local PVP, Online PVP), `switch.gd`, `stop_line.gd`, `key_guide.gd`; what was chosen: `scripts/menu.gd` |
| Pictures of the decks | `scr/ui/decks/`, large versions in `art/decks/`, drawn by `tools/cover/decks.py`; which piece stands for a deck: `hero` in `data/cards.json` |
| Look of each faction on the screen | `scripts/ui/dress.gd` (colours, frames, buttons), pictures in `scr/ui/skin/` |
| Tag of a player and their deck | `scripts/view/standing.gd` (what the signs say), `scripts/ui/side_plate.gd`, `scripts/ui/deck_view.gd` |
| Which factions are unlocked | `scripts/session.gd` (rule and save), locks in `scripts/menu.gd`, `scripts/ui/unlock_view.gd` |
| Covers behind the menu | `scripts/ui/cover.gd`, pictures in `scr/ui/cover/`; large versions in `art/cover/` |
| Timeline and time left | `scripts/ui/timeline.gd`, `scr/shader/beam.gdshader`; what is in it: `scripts/view/chronicle.gd` |
| Piece panel and its maps | `scripts/view/dossier.gd` (the text), `scripts/core/reach.gd` (the squares), `scripts/ui/piece_panel.gd`, `scripts/ui/area_map.gd` |
| What the pointer says a click will do | `foresee` and `preview` in `scripts/view/chronicle.gd`: the action is tried out on a copy of the match |
| Texts of the help, the compendium and the first hints | `scripts/ui/help_panel.gd`, `scripts/ui/compendium.gd`, `scripts/ui/coach.gd` |
| The line at the bottom that says how to go on | `scripts/ui/hint_bar.gd` |
| Meaning of the fixed words (attack, shield, infection) | `scripts/ui/glossary.gd` |
| Models, their pictures and animations (made by script) | `tools/blender/*.py`, output in `scr/model/` |
| How they look and move in the game | `scripts/view/models.gd`, `scr/shader/piece.gdshader`, `scr/shader/surface.gdshaderinc` |
| Sounds (played on recordings of real instruments) and music | `tools/audio/`, output in `scr/audio/`; how to make them again: `docs/STRUCTURE.md` |
| What is heard when | `scripts/sound.gd` (buttons, pieces, layers of the music), `scripts/mood.gd` (how hot the fight is), `way_of` in `scripts/ui/look.gd` (which button sounds light, heavy or soft) |

Changing a number in the JSON files is enough to rebalance the game. The texts on cards
are in the same files, so change both.

`occupy` lists the squares a hero covers as `[sideways, forward]`, starting with `[0,0]`.
The models are built for their sizes, so if you change one, change its model too: the
`plinth(k)` or `big_plinth(k, wide, long)` call in that faction's script, and the body on
top. `test_models` checks that every model fits its squares.

## Building the game

Needs Godot 4.6 (the standard version, not .NET) and its export templates: in the editor
*Editor > Manage Export Templates > Download and Install*, once on every PC.

```
godot --headless --path . --import
mkdir build
godot --headless --path . --export-release Windows build/ChessWar.exe
```

In the editor: *Project > Export > Windows > Export Project*, without *Export With Debug*.
The result is one file of about 1 GB that needs nothing else to run.

**An installer** for friends, with online play, comes from the finished `build/ChessWar.exe` and needs Inno Setup 6
(`winget install JRSoftware.InnoSetup --scope user`) and `build/itch/LICENSES.txt`:

```
python tools/installer.py --server wss://<address>
python tools/installer.py --server wss://<address> --check --older build/ChessWar-Setup-v<earlier version>.exe
```

It makes `build/ChessWar-Setup-vX.Y.Z.exe`. The same file works for everybody: it updates an older version in its own folder,
and installs the game if it is not there. Settings and unlocked factions stay. It never puts an older version over a
newer one. The shortcuts it creates carry the address (which one: `server/README.md`), so a new address needs a new installer.
Without `--server` the game uses the address in `data/online.json`, and that is how the public installer is made.

`--check` tries the finished installer on this PC: a new install, an update from the earlier installer named with `--older`, a
repair, a newer version and a deleted folder. It compares everything and removes it, and it refuses to run if the game
is installed here. Do not start the game while it runs: its log files count as a change of the saves. Packing takes about three minutes. The light compression is on purpose: a stronger one saves 90 MB, but
then unpacking takes a minute longer.

**For strangers** there is a version without online play. It is built without `data/online.json`, so the
address of the server is not in it, and the menu only offers PVE and Local PVP. `LICENSES.txt` has to
go with it. The text of the page on itch.io is `docs/ITCH_PAGE.md`, its pictures are in `docs/screenshots`.

```
mkdir build/itch
godot --headless --path . --export-release "Windows offline" build/itch/ChessWar.exe
godot --headless --path . -s tools/licenses.gd -- build/itch/LICENSES.txt
python tools/release.py
```

Never build two versions at the same time: one of them loses its icon.

`release.py` packs `build/itch/ChessWar-vX.Y.Z.zip` and moves an earlier zip with the same version to
`build/itch/old/`. The number is `config/version` in `project.godot`, and only the user changes it; what
changed in each version is in `docs/devlog/`, and `CLAUDE.md` has the rules for making an update.

## Checks

```
git config core.hooksPath .githooks
python tools/gate.py
python tools/tests.py
python tools/tests.py mandatory
python tools/tests.py test_view
godot --headless --path . -s tools/sim/match.gd -- 0 1 60 1
```

The first line is needed once in every fresh copy: from then on `gate.py` runs before every upload and stops it if
something is wrong. The last one plays computer against computer for 60 seconds and prints one line per match.

### Win rates of the decks

```
python tools/sim/balance.py --games 100
python tools/sim/balance.py --games 100 --set skill.railgun.power=3 --set "deck.The Virus.infest=2"
python tools/sim/balance.py goal --games 200
python tools/sim/balance.py check
```

`fast.cpp` is a copy of the rules and of the computer player that plays about 100 matches a
second. It reads the numbers and the deck lists from the game, so you can try a change with
`--set` before you make it. A changed **rule** has to be changed in `fast.cpp` too: `check`
replays its matches in the real game and tells whether the two still agree. It needs a C++
compiler once, by default `zig c++`; name another one in the variable `CXX`, and Godot in `GODOT`.

Every deck plays every other one equally often from both sides, and a draw counts as half a
win. With `--games 100` a deck plays 1400 matches, and chance alone still moves it by up to
2.6 points, so do not tune by smaller differences.

`goal` plays all three levels and fails if a deck wins less than 45 or more than 55 %. Run it after every change of a
card, an ability, a hero or the computer player. With `--games 200` that takes about a quarter of an hour. Plug in the charger
of a laptop first. Without `--threads` the tool uses half of the processor.

After a change to `scripts/view/models.gd` run `test_models` without `--headless` as well:
the graphics card takes part in loading models, and only then would a freeze show.

## Rebuilding a model

```
blender --background --factory-startup --python tools/blender/build.py -- iron --only pawn_tanker
python tools/import_settings.py
godot --headless --path . --import
godot --path . -s tools/portraits.gd -- iron_pawn_tanker
```

Sets: `normal` (also writes its broken pieces for the transformation scenes), `iron`,
`eldritch`, `dragon`, `aether`, `special`, `props`, `tiles`. Without `--only` the whole set is
built. A model takes up to five minutes, so start several with `--part 0/4`, `--part
1/4` and so on.

What happens to a model on the way:

1. The set's script puts shapes together (`kit.py`).
2. Shapes of one part are melted into one skin with soft edges, seams, welds and rivets
   (`sculpt.py`): a sculpt much too fine for a game.
3. It is painted like a real thing: grain, scratches, worn edges, dust in the corners
   (`paint.py`), and all of that is baked into three pictures for a much lighter mesh: colour,
   normals, and shadow in the crevices with roughness and metal (`_albedo`, `_normal`, `_orm`).
4. It gets bones and three animations, `idle`, `attack` and `skill` (`rig.py`).

`--moves` only gives finished models new animations, two seconds each. `--quick` builds a
rough version to look at. The pictures of the units in the menus are taken by
`tools/portraits.gd` in the game itself; those of the other cards come from `items.py`:

```
blender --background --factory-startup --python tools/blender/portraits.py -- --only mend
```

The frames, card backs, mana and timeline pictures on the screen are sculpted the same way
(import them with mipmaps, or they flicker when small):

```
blender --background --factory-startup --python tools/blender/interface.py -- --only iron_mana,dragon_back
```

The scenes move a model part by part, so every part has to know what it is (`KINDS` in
`kit.py`): build armour inside `with k.kind("torso")`, a weapon inside `k.kind("weapon")` and
so on. `Entrance.TIMES` says when each kind arrives.

## Rebuilding a cover

The covers in `art/cover/` are drawn in two steps. Blender poses the models and writes down
where light and shadow fall; `ink.py` lays that in with a dry brush in a few flat colours on
paper. It never uses the look of the models in the game. The names are `war`, `iron`,
`eldritch`, `dragon`, `aether` and `pawn`, and the same with `_tall` for the upright ones that
carry the name of the game. Needs Python with torch, numpy and Pillow.

```
blender --background --factory-startup --python tools/cover/render.py -- build iron/king_fighter iron/pawn_fighter
blender --background --factory-startup --python tools/cover/render.py -- shot iron cast
python tools/cover/ink.py iron
python tools/cover/into_game.py
```

`build` sculpts the models once, which takes some minutes each, and keeps them in
`build/cover`; `shots.py` tells which ones a shot needs, next to poses and cameras. `cast`
are the figures for the lettering and for `pawn`. Colours and backgrounds are in
`pictures.py`. Try things out with `--draft`. `splash`, `logo` and `icon` are drawn by
`ink.py` as well.

Fonts: Cinzel and Alegreya Sans, both under the SIL Open Font License (`scr/ui/fonts/`).
