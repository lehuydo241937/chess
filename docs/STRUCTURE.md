# Structure of the project

How Chess War is put together: the folders, the layers of the code, what happens during a match,
and what every script is for. `README.md` answers "where do I change this?" and explains the
tools; the rules of the game are in `GAME_RULES.md`.

## Folders

```
chess-war/
├─ project.godot         settings of the Godot project, first scene, autoloads
├─ export_presets.cfg    how the Windows build is made
├─ data/                 cards, decks and abilities as JSON; address of the online server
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
├─ tools/                scripts that make the models, pictures and sounds, and measure balance
└─ docs/
```

Only on the PC, not in git (see `.gitignore`): `.godot/` (Godot's cache), `build/` (the finished
game and the packed server), old notes and files the game no longer uses.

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

## Data

| File | Holds |
|---|---|
| `scripts/piece_config.json` | heroes by faction: life, attack, movement, model, size |
| `data/skills.json` | abilities: cost, range, power, text |
| `data/cards.json` | cards and the two decks of each faction |
| `data/online.json` | address of the online server |

The first three are part of the rules. The server only accepts games whose copies are the same as
its own, so a change to them also has to go to the server (`server/README.md`).

## Scripts

### `scripts/`

| File | For |
|---|---|
| `menu.gd` | title screen, setup of a match |
| `match_monitor.gd` | runs a match on screen: input, playback, computer's turns, clock |
| `ui.gd` | everything drawn over the board during a match |
| `piece.gd` | one piece on the board, with its own copy of the numbers shown |
| `movements.gd` | patterns of movement and attack |
| `camera_pivot.gd` | the camera |
| `board_square_main.gd` | one square: land, light or dark top, glow |
| `board_square_static_body_3D.gd` | sparks around the square under the mouse |
| `session.gd`, `sound.gd` | autoloads, see above |
| `mood.gd` | how hot the fight is, for the music |

### `scripts/core/`: the rules

| File | For |
|---|---|
| `game_state.gd` | a match and `apply(action)`: turns, movement, fights, land, infection, dragon, MegaMech |
| `unit_state.gd`, `player_state.gd` | one piece; one player with mana, hand, deck and traps |
| `card_rules.gd` | cards: price, targets, effect |
| `skill_rules.gd` | abilities: who has them, targets, effect |
| `game_data.gd` | reads the JSON files |
| `reach.gd` | which squares something is about, for the small maps |
| `computer_player.gd` | the computer opponent |

### `scripts/net/`: online

| File | For |
|---|---|
| `wire.gd` | what goes over the network, and what a player may know of a match |
| `lobby.gd` | the server: rooms, matches, clock, coming back after a lost connection |
| `connection.gd` | the game's end of the line |
| `socket_line.gd` | the WebSocket itself |

### `scripts/view/`: on and around the board

| File | For |
|---|---|
| `board.gd` | squares, rocks, landmarks, scrap, marks |
| `models.gd`, `model_parts.gd` | loads models with their pictures; what the parts of a model are |
| `effects.gd` | short effects |
| `entrance.gd`, `stage_props.gd` | the transformation scenes, and the things that appear in them |
| `chronicle.gd` | a move in words and pictures, for the timeline; what a click will do |
| `rewind.gd` | where Undo leads against the computer |
| `dossier.gd` | everything a player may know about a piece |
| `standing.gd` | what a faction is working towards |

### `scripts/ui/`: menus, cards, panels

| Part | Files |
|---|---|
| Look | `look.gd` (colours, fonts, building blocks), `dress.gd` (frames of each faction), `skin_box.gd` (a frame made from a picture) |
| Before a match | `cover.gd`, `setup_view.gd`, `deck_half.gd`, `flip_tray.gd`, `match_config.gd`, `room_half.gd` (rooms for a friend online) |
| Controls | `choice_bar.gd`, `switch.gd`, `stop_line.gd`, `key_guide.gd` |
| Cards | `card_view.gd`, `hand_view.gd`, `deck_pile.gd`, `deck_view.gd` |
| Around the board | `side_plate.gd`, `mana_rim.gd`, `standing_view.gd`, `timeline.gd`, `overlay.gd` (life bars, numbers), `hint_bar.gd`, `coach.gd` (first hints), `title_card.gd` |
| Pieces | `piece_panel.gd`, `area_map.gd`, `hero_type.gd` (type of every hero: name, line, medal of its class) |
| Windows | `help_panel.gd`, `compendium.gd` with `model_stage.gd`, `glossary.gd`, `settings_panel.gd`, `unlock_view.gd` |

## Where pictures, models and sounds come from

Scripts make the pictures, models and sounds in `scr/`; only the fonts and the shaders are not made this way.
The sounds of a match are played on recordings of real instruments, `tools/audio/recordings/`.

| Made by | Result | Used by |
|---|---|---|
| `tools/blender/build.py` and the script of a faction | `scr/model/**/<name>.glb` with `_albedo`, `_normal`, `_orm` | `view/models.gd` |
| `tools/portraits.gd` | portraits of units and lands in `scr/ui/portraits/` | `ui/look.gd` |
| `tools/blender/portraits.py` | pictures of the other cards in `scr/ui/cards/` | `ui/card_view.gd` |
| `tools/blender/interface.py` | frames, card backs, mana in `scr/ui/skin/`, the four class medals in `scr/ui/skin/type/` | `ui/dress.gd`, `ui/hero_type.gd` |
| `tools/cover/` | `art/`, and from there by `into_game.py` `scr/ui/cover/` and `scr/ui/decks/` | `ui/cover.gd`, `ui/look.gd` |
| `tools/audio/actions.py` | what pieces do, `scr/audio/action/<who>_<what><number>.wav`, and `skill_<ability>.wav` | `sound.gd` |
| `tools/audio/match.py` | everything else in a match (cards, shields, turns, transformations, the end), into `scr/audio/action/` too | `sound.gd`, `view/entrance.gd` |
| `tools/audio/clicks.py` | buttons, `scr/audio/ui/<material>_<way><number>.wav` | `sound.gd` |
| `tools/audio/music.py`, then `encode.py` | `build/music/*.wav`, then `scr/audio/music/*.ogg` | `sound.gd` |

The names are put together in the code (`"%s_%s_%s.png"`), so searching for a file name often
finds nothing although the file is used.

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

- `tests/run_tests.gd` runs every `test_*.gd`. `test_case.gd` and `view_case.gd` are the bases
  for tests of the rules and of the real match scene; `silent_line.gd` stands in for the network.
- `tools/sim/` lets the computer play against itself: `match.gd` in the real game, `balance.py`
  with the fast copy of the rules in `fast.cpp`, and `check.gd` compares the two.

## A fresh copy

After cloning, let Godot import everything once. This takes a few minutes:

```
godot --headless --path . --import
```

Then the game starts with F5 in the editor. How to build `ChessWar.exe` is in `README.md`.
