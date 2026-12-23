# Chess War

Chess with heroes, cards and four factions, for two players on one PC or against the
computer. Made with Godot 4.6.

- **Play:** open the project in Godot and press F5, or run `build/ChessWar.exe`.
- **Rules:** *How to play* in the main menu. Full notes, including which rules were
  invented to fill gaps in the design document: `docs/GAME_RULES.md`.

## Where things are

| What | Where |
|---|---|
| Hero stats, names, models, size (`occupy`) | `scripts/piece_config.json` |
| Abilities, cards, decks | `data/skills.json`, `data/cards.json` |
| Rules engine (no graphics) | `scripts/core/`, `scripts/movements.gd` |
| Match on screen | `scenes/world.tscn`, `scripts/match_monitor.gd`, `scripts/piece.gd`, `scripts/view/` |
| Transformation scenes | `scripts/view/entrance.gd`, `scripts/ui/title_card.gd`, `scr/shader/transform.gdshader` |
| Menus and HUD | `scripts/menu.gd`, `scripts/ui.gd`, `scripts/ui/` |
| Models (made by script) | `tools/blender/*.py`, output in `scr/model/` |
| Sounds and music (made by script) | `tools/audio/make_audio.py`, output in `scr/audio/` |

Changing a number in the JSON files is enough to rebalance the game. The texts on cards
are in the same files, so change both.

`occupy` lists the squares a hero covers as `[sideways, forward]`, starting with `[0,0]`.
The models are built for their sizes, so if you change one, change its model too: the
`plinth(k)` or `big_plinth(k, wide, long)` call in that faction's script, and the body on
top. `test_models` checks that every model fits its squares.

## Checks

```
godot --headless --path . -s tests/run_tests.gd
godot --headless --path . -s tests/run_tests.gd -- test_view
godot --headless --path . -s tools/sim/match.gd -- 0 1 60 1
```

The last one plays computer against computer for 60 seconds and prints one line per match.

## Rebuilding a model

```
blender --background --factory-startup --python tools/blender/build.py -- iron
blender --background --factory-startup --python tools/blender/portraits.py -- iron
```

Sets: `normal`, `iron`, `eldritch`, `dragon`, `aether`, `special`, `tiles`, `items`
(`items` are card pictures only, so use just the second command for them).

Fonts: Cinzel and Alegreya Sans, both under the SIL Open Font License (`scr/ui/fonts/`).
