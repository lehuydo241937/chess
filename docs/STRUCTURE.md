# Structure of the project

How Chess War is put together: the folders, the layers of the code, and what happens during a
match. What every function is for is in `FUNCTIONS.md`. `DEVELOPING.md` answers "where do I change this?" and explains the
tools; the rules of the game are in `GAME_RULES.md`.

## Folders

```
chess-war/
├─ project.godot         settings of the Godot project, first scene, autoloads
├─ export_presets.cfg    how the Windows build is made
├─ data/                 cards, decks and abilities as JSON; addresses of the server
├─ scenes/               the few scenes: menu, match, one piece, sky, interface
├─ scripts/              all code of the game
│  ├─ core/              the rules, without any graphics
│  ├─ net/               playing online: messages, server logic, connection
│  ├─ view/              what stands on and around the board
│  └─ ui/                menus, cards, panels
├─ scr/                  what the game loads: pictures, models, sounds, shaders, fonts
│  ├─ model/character/   pieces, by faction; normal, shards, special, props
│  ├─ model/environment/ land tiles, the rock below them, landmarks
│  ├─ shader/
│  ├─ audio/
│  └─ ui/                cards, portraits, frames (skin), covers, decks, fonts
├─ art/                  large versions of the covers and deck pictures, not loaded by the game
├─ server/               the online server: start script, Docker files, how to install it
├─ tests/                automatic tests
├─ quality/              yellow cards (mistakes seen once) and red cards (seen twice or more)
├─ tasks/                orders for Antigravity, one file for each piece of work
├─ tools/                scripts that make the models, pictures and sounds, and measure balance
└─ docs/                rules of the game, functions, mandatory tests, dev log
```

Only on the PC, not in git (see `.gitignore`): `.godot/` (Godot's cache), `build/` (the finished
game and the packed server), `server/home.txt` (how `tools/matches.py` reaches the home server), notes about chats, old
notes and files the game no longer uses.

## Layers

```
 data/*.json, piece_config.json
            │
        GameData                     numbers and texts, loaded once
            │
        GameState ◄──────────────┬──────────────┬─────────────┐
   (rules: apply(action))        │              │             │
            │ events       ComputerPlayer     Lobby         tests
            ▼                               (online server)
      MatchMonitor                     the match on screen
       │         │
   scripts/view  GameUI + scripts/ui
```

- **The rules know nothing about the screen.** `GameState` is plain data. The only way to change
  a match is `apply(action)`; it refuses what is not allowed and writes every change to `events`.
- **The screen decides nothing.** `MatchMonitor` turns clicks into actions, hands them to the
  rules and plays back the events one after the other.
- Because of this the same rule files serve the game, the computer player, the tests and the
  online server.

## What happens during a match

1. `scenes/menu.tscn` (`menu.gd`) shows the title and the setup screen, and writes the choice
   into the autoload `Session`.
2. `scenes/world.tscn` (`match_monitor.gd`) reads `Session` and sets up the `GameState`.
3. A click, a key or the computer player leads to an action:
   `{"t": "move" | "skill" | "card" | "end", …}`.
4. `MatchMonitor.do()` applies it, then plays the events back: pieces move, numbers fall, a
   `Entrance` shows a transformation, `Chronicle` adds a point to the timeline.
5. When a King has fallen, `ui.gd` shows the result, and `Session` unlocks the next faction if
   the match earned it.

**Online** steps 3 and 4 take a detour. The action goes through `Online` (`connection.gd`) to the
server. There `Lobby` applies it to the only complete copy of the match, and `Wire` cuts out for
each player what that player may know. The answer holds the events and the new state, and
`MatchMonitor` plays them back like any others.

## Autoloads

| Name | File | For |
|---|---|---|
| `Session` | `scripts/session.gd` | choices for the next match, settings, unlocked factions; saved in `user://settings.cfg` |
| `Sound` | `scripts/sound.gd` | `Sound.press("tap", button)` for buttons, `Sound.act(unit, "step")` and `Sound.cast("roar")` for pieces, `Sound.side(faction, "turn")` for a whole side, `Sound.play("card")` for the rest, `Sound.want({...})` for the layers of the music |
| `Online` | `scripts/net/connection.gd` | the line to the server |

### Actions and messages

`GameState.apply(action)` takes one of these, and nothing else:

```
{"t": "move",  "id", "to"}
{"t": "skill", "id", "skill", "to"}
{"t": "card",  "card", "to", "section"}
{"t": "end"}
```

Between a player and `Lobby`, which knows players only as numbers and nothing about the network:

| From a player | To a player |
|---|---|
| `play {want: open, join or any; code, faction, style, time, strict, version}` | `wait {code}` |
| `change {faction, style, time}` | `start {side, token, factions, styles, time, left, state, again}` |
| `do {a: action}` | `did {action, events, state, left}`, `refused {state, left}` |
| `quit` | `over {winner, why}`, `away {left}`, `here` |
| `back {token}` | `no {why, time}` |
| `report {id, data}` | `got {id}`, `no {why: report or full, id}` |

`time` is the turn length a player wants, or `ANY`. In a room with a code its host decides. Somebody who
joins with another wish is told, if they are `strict`, and can ask again with that time.

### Easy to get wrong

- `GameState.copy()` shares its pieces with the original until an action changes them. It is only safe
  while the original stays as it is. Arrays and dictionaries in `UnitState` are replaced, never changed in place.
- A new field of `UnitState` has to be added to its `copy()`. The network sends every field by itself.
- `PROTOCOL` in `wire.gd` goes up when the messages or the rules in the scripts change. Changes in the
  data files are noticed without it.
- `Session.file` is `""` in tests, so that they never touch the save of the player.
- Masks in `_albedo` pictures are stored from 0.1 on, because WebP forgets colours where alpha is 0.
- `tools/sim/fast.cpp` sorts like Godot's `Array.sort_custom` and copies its `hash()`, because the order
  of equal moves decides what the computer plays.
- The computer looks for Stim Pack with a search of its own, `find_double_strike`, beside `find_kill`. Trying every walk and
  ability of all pieces takes thousands of tries; asking only the heroes that can use Stim Pack takes about 20 and sees 98 % of
  the same dangers. `find_rescue` tries as second actions only those that the first one made possible, which saves the
  King as often as trying all pairs. Both are in `fast.cpp` too.

## The camera

`CameraPivot` keeps one view for each player: `angle` (which of the three ready ones), `turn` and `tilt` in degrees,
`far` (1 is the distance at home) and `move` (from the middle of the board). Mouse and keys only change these numbers,
and `_ease` brings the picture there. Turning and zooming always go around the point the view looks at.
`_ahead_of_pivot` puts that point where the cards do not cover it, so the board stays free at every angle.
The match sets `asleep` while a question is open. The keys are in `project.godot`, `camera_...`.

## Data

| File | Holds |
|---|---|
| `scripts/piece_config.json` | heroes by faction: life, attack, movement, model, size |
| `data/skills.json` | abilities: cost, range, power, text |
| `data/cards.json` | cards and the two decks of each faction |
| `data/online.json` | address of the server for online play, not in the version for itch.io |
| `data/reports.json` | address the match reports are sent to |

The first three are part of the rules. The server only accepts games whose copies are the same as
its own, so a change to them also has to go to the server (`server/README.md`).

## Scripts

What every script does, function by function, is in `FUNCTIONS.md`. In short: `scripts/core/` are the rules,
`scripts/net/` everything that goes over the network, `scripts/view/` what stands on and around the board,
`scripts/ui/` menus, cards and panels. `tests/test_notes.gd` fails if a script or a public function is
missing there.

## Keywords in texts

Texts in `data/` and in the scripts are plain. Colour and signs come when a text is shown:

- `Keywords.WORDS` lists every keyword with its colour, its sign and the expression that finds it. A number in front
  belongs to its word ("3 HP"). A new keyword is one more line there and one more sign from
  `tools/blender/interface.py` (`WORDS`, to `scr/ui/skin/word/`).
- `Wording` is the text field for everything that explains the game. `said` is the plain text. `Look.label` and
  `Look.paragraph` stay for names, numbers and buttons.
- The signs are letters of a small font that `Keywords.signs()` draws when the game starts. Godot would break a line
  between a word and a picture, but never inside a word. `Look.font()` and `Look.title_font()` know these letters.
- Tips at the mouse: `RichTip.give(control, text)`; a control with a script of its own has `_make_custom_tooltip`.
- One sign means one thing: the sword is an attack and the attack damage of a piece, the burst is damage of any kind.

## Match reports

Every match in which at least one move was made is written down by a `MatchLog`, always at the one place that
applies the moves:

- **PVE and Local:** `MatchMonitor` gives the report to the autoload `Reports`, which saves it as a file in
  `user://reports` after every move and sends it after every turn, at the end, and when the match is left. The
  file is deleted only when the server has said that it has it (`got`) and the match is over.
- **Without internet**, or if the window was closed or the PC turned off, the file stays. `Reports` tries again
  after 1 minute, then less often, and 3 seconds after every start of the game. Up to 1000 matches can wait. The
  same happens when the server has no room (`no {why: full}`). Only what the server cannot read at all
  (`no {why: report}`) is thrown away. A file is first written as `.part` and then renamed, so a half written
  one never takes the place of a whole one.
- **Online:** `Lobby` on the server writes the report itself. The two games send nothing, so no match counts twice.

A report holds version, mode, level, decks, who was a person, the number the luck starts with (online a secret word, `luck`), every move as it
can be played again (`do`) and in words (`text`, `results`), how it ended, and the pieces that are left. Moves
taken back with Undo are not in it, only how many times. `result.finished` is false for a match that was left.
There is nothing in it about the person or the PC.

`Archive` on the server believes nothing: a report may unpack to 512 KB and 60,000 parts (the longest real ones have
205 KB and 19,400), only known fields of the right kind are kept, a player cannot send a report of an online match, and
there is a limit per hour and for the disk. All reports together get a tenth of the time (`SHARE`); whoever comes when it
is used up hears `full` and tries again later. The last 256 MB are kept for the matches of the server itself.
Anybody can still send an invented match, so look twice at strange numbers.

Tests and films never send anything, because `Session.file` is `""` there. `--reports=ws://127.0.0.1:8798`
behind `--` sends the reports to a server on this PC instead.

`python tools/matches.py` fetches the reports from the server into `build/matches`, opens a page with all of
them, and writes `matches.csv` and `moves.csv` for Excel. A click on a match shows its moves and last pieces.

![One match on that page](matches.png)

## Where pictures, models and sounds come from

Scripts make the pictures, models and sounds in `scr/`; only the fonts and the shaders are not made this way.
The sounds of a match are played on recordings of real instruments, `tools/audio/recordings/`.

| Made by | Result | Used by |
|---|---|---|
| `tools/blender/build.py` and the script of a faction | `scr/model/**/<name>.glb` with `_albedo`, `_normal`, `_orm` | `view/models.gd` |
| `tools/portraits.gd` | portraits of units and lands in `scr/ui/portraits/` | `ui/look.gd` |
| `tools/blender/portraits.py` | pictures of the other cards in `scr/ui/cards/` | `ui/card_view.gd` |
| `tools/blender/interface.py` | frames, card backs, mana in `scr/ui/skin/`, the four class medals in `scr/ui/skin/type/`, the signs of the keywords in `scr/ui/skin/word/` | `ui/dress.gd`, `ui/hero_type.gd`, `ui/keywords.gd` |
| `tools/cover/` | `art/`, and from there by `into_game.py` `scr/ui/cover/` and `scr/ui/decks/` | `ui/cover.gd`, `ui/look.gd` |
| `tools/audio/actions.py` | what pieces do, `scr/audio/action/<who>_<what><number>.wav`, and `skill_<ability>.wav` | `sound.gd` |
| `tools/audio/match.py` | everything else in a match (cards, shields, turns, transformations, the end), into `scr/audio/action/` too | `sound.gd`, `view/entrance.gd` |
| `tools/audio/clicks.py` | buttons, `scr/audio/ui/<material>_<way><number>.wav` | `sound.gd` |
| `tools/audio/music.py`, then `encode.py` | `build/music/*.wav`, then `scr/audio/music/*.ogg` | `sound.gd` |

The names are put together in the code (`"%s_%s_%s.png"`), so searching for a file name often
finds nothing although the file is used.

### Units in the scripts that make pictures and models

- **Models** (`kit.py`): z up, one board square is 2 x 2, a piece stands on z = 0 and faces -y. The
  materials `Team` and `Ring` are coloured by the game for White and Black. All bones rest without a
  rotation. `attack` strikes after `STRIKE` seconds, `skill` takes effect after `CAST` (`rig.py`).
- **Baked pictures** (`paint.py`): `_albedo` has the place for the colour of the side in its alpha,
  `_orm` holds shadow, roughness and metal, and in its alpha what glows.
- **Interface** (`interface.py`): seen from the front, x right, z up, -y towards the eye. 1 unit is 100
  pixels in the game and 200 in the picture; small things are built larger.
- **Covers** (`pictures.py`, `shots.py`): WIDE is 1920 x 1080, TALL 1080 x 1620. Most shots look along +y
  with a long lens, so x and z are places in the picture: 14.4 x 8.1 around (0, 0) in WIDE, 6 x 9 in TALL.
- **Pictures of the decks** (`decks.py`): 960 x 1080, one half of the screen. The settings cover the right
  edge from y = 300 to 750, name and logos everything below 730. The right half shows the picture mirrored.

### Buttons look and sound alike

`Dress.of(control)` tells what something is drawn as: the nearest theme or `faction` mark above it
decides. `Sound` asks it for every button, so steel sounds like steel wherever it is shown. A new
window only needs `Dress.theme(faction)`; buttons come from `Look.button`, and anything else that can
be clicked gets `Look.touchable`, so that the mouse is heard when it comes in.

### The sounds of a match

Each side is a small group of players. Plain chess pieces are woodblocks and a wooden box; Iron has
anvils, brake drums, a rope snare and a slapstick; the Pact scrapes and rattles; dragons bring the
gongs, cymbals and drums of an opera; Aether is wound up. `players.py` has the instruments and the few
things that may be done to them: cut, damp, play faster or slower. Nothing is computed, and no echo is
added. `actions.py` and `match.py` have the rhythms. To make them again (some seconds):

```
python tools/audio/actions.py              # or only some: dragon_hurt skill_roar
python tools/audio/match.py
```

`Sound` finds the files by itself. `card1.wav`, `card2.wav` and `card3.wav` are three versions of
`card`, so another version only needs the next number.

### Music

It is one song of 32 bars (96 seconds) in ten layers with the same speed and the same chords, so they
fit together at any moment: `menu`, for each faction `calm` and `battle`, and `danger`. In the game all
of them run at once and only their loudness changes. `instruments.py` has the instruments, `music.py`
the notes. To make it again (about three minutes; `encode.py` runs inside Blender because it can write OGG):

```
python tools/audio/music.py                 # or only some: iron_calm danger
blender --background --factory-startup --python tools/audio/encode.py
```

## Tests and measurements

- `tools/tests.py` runs all tests side by side, `tools/tests.py mandatory` only those in `MANDATORY.md`.
- `tests/run_tests.gd` runs every `test_*.gd` one after the other. `test_case.gd` and `view_case.gd` are the bases
  for tests of the rules and of the real match scene; `silent_line.gd` stands in for the network.
- `tools/sim/` lets the computer play against itself: `match.gd` in the real game, `balance.py`
  with the fast copy of the rules in `fast.cpp`, and `check.gd` compares the two.

```
godot --headless --path . -s tools/sim/match.gd -- <worker> <workers> <seconds> <seed> [last turn] [games] [deck]
godot --headless --path . -s tools/sim/check.gd -- <think 0 or 1> <trace file>...
fast <config> play  <games per pairing> <seed> <level> <threads> [deck]
fast <config> trace <pairing> <seed> <level>
fast <config> wild  <pairing> <seed> <steps>
```

`trace` writes out every step of one match, `wild` the same with random actions; `balance.py check` hands
both to `check.gd`. `balance.py goal` fails if a deck wins less than 45 or more than 55 % on one of the three levels. Matches of `match.gd` that are longer than `last turn` (40)
go to whoever is ahead on points, which favours decks that hold on to their pieces.

`tools/gate.py` is the one command before an upload: no comments, the card lists are in order and the check of every red
card passes, then all tests. `.githooks/pre-push` runs it on this PC, `.github/workflows/pr-gate.yml` on GitHub.

`tools/comments.py` finds comments in the code and in the settings files. There should be none: what has to be explained
stands here. Files that Godot writes itself (`.tscn`, `.tres`, `.import`, `.uid`) are not looked at, except `project.godot`:
when the editor saves it, it puts its own comment at the top again, and `tools/comments.py --remove` takes it out.

## Pictures for the dev log

`tools/film.gd` plays small scenes with a mouse of its own and takes pictures of them, best in the finished
build. It has one function for each scene; a new update gets new ones. The captured picture has no mouse
pointer, so the script draws one. `tools/gif.py` makes a GIF of the films. Run it from an empty folder:

```
godot --audio-driver Dummy --main-pack <project>/build/itch/ChessWar.exe -s <project>/tools/film.gd -- <folder> undo
godot --audio-driver Dummy --main-pack <project>/build/itch/ChessWar.exe -s <project>/tools/film.gd -- <project>/docs/screenshots page
python tools/gif.py <folder>/undo docs/devlog/vX.Y.Z/undo.gif --wide 760
```

## A fresh copy

After cloning, let Godot import everything once. This takes a few minutes:

```
godot --headless --path . --import
```

Then the game starts with F5 in the editor. How to build `ChessWar.exe` is in `DEVELOPING.md`.
