# Test plan: abilities, cards and effects

What is tested: all 23 abilities, all 44 cards, and everything that is always on (classes, piece
perks, hero Kings, shield, infection, stun, Scrap, research, land, eggs, MegaMech).

**Where the expected result comes from.** First the text the player reads (`data/skills.json`,
`data/cards.json`, the piece panel, the glossary, the help), then `docs/GAME_RULES.md`. Never the
code. If the game does something else than the text says, that is a finding, whichever of the two is wrong.

**How it is run.** Every row is an automatic test in `tests/test_effects_*.gd`; the name of a test begins
with its number here. Rows marked *read* are checked by reading.

```
godot --headless --path . -s tests/run_tests.gd -- test_effects
```

## A. Is the description correct?

| No. | Check | For |
|---|---|---|
| A1 | The number in the text is the number that happens: plain hero, Queen, research at 7, evolved, Dragon-Eyed | every ability with a number |
| A2 | "Within N squares" and "line of N squares": works at N, not at N+1 | every ability and card with a range |
| A3 | Actions, mana and "every N turns" are what is really paid and waited | every ability and card |
| A4 | A restriction the rules have is told in the text (*read*) | every ability, card and perk |
| A5 | Glossary, help and panel say the same as the card or ability (*read*) | every word |
| A6 | The number on a card is the number that happens | every card with a number |

## B. Does it work as described?

One test for each, on a simple board, with everything the sentence promises.

| No. | What |
|---|---|
| B1 | Iron abilities: Triage, Railgun, Stim Pack, Fortify, Research, Synthesize |
| B2 | Eldritch abilities: Spawn Helling, Spawn Husk, Spore Burst, Devour, Join Flock |
| B3 | Dragon abilities: Blessing, Flame Arrow, Claw Sweep, Roar, Fire Breath, Dragon Fist |
| B4 | Aether abilities: Salvage, Missile Pod, Rocket Dash, Magnet, Assemble, Reconnect |
| B5 | Spells: Mend, Haste, Aegis, Insight, War Cry, Recall, Blueprints, Overdrive, Conscription, Infest, Brood Surge, Dark Rebirth, both Eggs, Incubate, Wyrmfire, Scrap Drop, Rebuild, Overclock |
| B6 | Items and runes: Might, Warding, Great Sword, Plate, Boots, Longscope, Banner, Fang, Thorn Mail, Jump Jets, Parasite Crown, Dragonscale, Scrap Magnet |
| B7 | Traps: Spike, Counter Sigil, Royal Switch, Minefield, Spore Sac, Backdraft, EMP |
| B8 | Rites and Dimension Shift, for each faction |
| B9 | Always on: +1 mana, Bodyguard, Knight, Bishop, Queen, Rook, the four hero Kings, Virus host, evolving, research at 3, 7 and 12 |

## C. What does it do to pieces in different states?

**States of the piece it happens to:** plain, plain with an item, hero, hurt hero, with shield, infected,
stunned, large (4 squares), building, Helling, flock, Husk, Thrall, Virus host, King, hero King, egg with
shell, egg without shell, Elder Dragon, Dragon-Eyed, MegaMech.

| No. | Effect | Expected |
|---|---|---|
| C1 | Damage by an ability or spell | Shield first, then HP. Scales or one part instead of the King, and no more than these have. A King without them is untouched. A flock loses 1 member for each HP. No Bodyguard, no trap |
| C2 | Infection | +N, also through a shield. Changes sides at 3 (plain) or 5 (hero). Nothing for Hellings, Husks, Thralls, a King, the MegaMech. Eats scales and shell |
| C3 | Push and pull | 1 square straight away, or next to the puller. Not Kings, buildings and large pieces. Nothing else happens to the piece |
| C4 | Healing | Never above the full HP, not on a piece that is not hurt |
| C5 | Shield | Adds up to 4, gone at the owner's next turn. Not for a King without scales |
| C6 | One more move (Haste, Stim Pack, Overdrive) | Only for the piece and turn the text names |
| C7 | An attack on a piece in each state, with each trap, Thorn Mail and a Bodyguard | The trap first, then the Bodyguard, then the piece |
| C8 | A card that can be played on a piece does something for it | No card is wasted without a word |

**States of the piece that does it:**

| No. | State | Expected |
|---|---|---|
| C9 | Stunned, already moved, just arrived, not ready, no actions left, not its turn | Only "already moved" may still use abilities, except those that are used instead of moving |
| C10 | A King as the hero | Does everything the text says |
| C11 | A large hero; at the edge of the board; next to its target | The same as a small one in the middle |
| C12 | It dies or changes sides through its own attack | It does not move in, and gets nothing twice |

## D. Is it shown correctly?

| No. | Check |
|---|---|
| D1 | The words at the pointer say what then really happens, for every case of C1 and C2 |
| D2 | Every ability and card is played in the real scene with its animation: no script error, and afterwards the board shows what the rules say |
| D3 | The warning about the King is right: compared with trying out every order of up to 3 attacks |
| D4 | The panel of a piece tells what its state does to it |

# Result of 2026-12-27

**All findings below have been fixed the way the last column says, on the same day.** The first run had
95 tests: 62 passed, 33 failed, and a failed test is a finding below. Now all of them pass. "Seen" is how often it happened in 4480 matches of two computer players (Normal).

## What is right

- **Damage** (C1): 9 abilities and spells on 21 states, all as described.
- **Healing** (C4), **traps, Thorn Mail and Bodyguard against single attackers** (C7), costs, waiting times, ranges and
  numbers in the texts (A1-A3, A6): all as described, apart from the findings below.
- **Infection** (C2): right on every state except for Spore Burst (5).
- **Words at the pointer** (D1): right for 12 kinds of blow on 21 states.
- **Animations** (D2): every ability and card, and 9 answers to an attack with 8 attackers, play to the end without an
  error, and the board then shows what the rules say.
- **King warning** (D3): right in 696 of 700 positions. All 4 wrong ones have a Royal Switch; in 1 of them the warning is missing.

## R. The rules do something wrong

| No. | Finding | Test | Seen | Proposal |
|---|---|---|---|---|
| R1 | A flock that loses a Helling to a trap or Thorn Mail while it attacks lands on wrong squares, partly outside of the board. On Eldritch land of the enemy the land effect then stops with an error | C11 | 13 (1 outside) | Move what is left by the same step |
| R2 | Pushed or pulled enemies gain from it: a Pawn on its last row becomes a Queen, an Aether hero collects Scrap and evolves | C3 | 157 (Scrap) | Neither happens |
| R3 | Roar of a large hero pushes some pieces sideways, and at the edge not at all | B3, C11 | | Straight away from the nearest square |
| R4 | Royal Switch does nothing while the King has scales or a shell | C7 | | It works for every King on 1 square |
| R5 | Spore Burst cannot aim at a dragon King or egg with scales, but Infest can, and its own cloud eats scales too | C2 | | Allow it |
| R6 | Blessing cannot reach an egg whose shell is broken | C5 | | Allow it |
| R7 | Haste wakes pieces that have just arrived: new Hellings, Pawns, Thralls | C6 | 0 | Only pieces that have moved |
| R8 | Overdrive Stim on a stunned hero takes 1 HP for nothing | C6 | | Not possible |
| R9 | Rebuild gives a MegaMech a 4th part that it never had | B5 | | Only a lost part |
| R10 | A large attacker can hit a hero with Royal Switch twice | C7 | 1 | Once |
| R11 | A hero that changes sides in the middle of its own ability goes on hitting its new friends | C12 | | It stops |
| R12 | A Pawn hero that becomes a Queen of Maggots or Phoenix Empress stays on 1 square instead of 2 | C12 | 514 | It grows if there is room |
| R13 | A stunned Helling wakes up by joining a flock | C12 | | The flock is stunned |
| R14 | The King loses his items and runes when he becomes the MegaMech | C12 | | He has them again when he climbs out |

## U. The text can be read in two ways

| No. | Finding | Test | Seen | Proposal |
|---|---|---|---|---|
| U1 | Counter Sigil and EMP stop a large attacker only for the hero that has it. The others are still hit | C7 | 36 | The whole attack stops, as the text says |
| U2 | A Knight that kills a Bodyguard gets no action back | B9 | 439 | It does: "a kill with its attack" |
| U3 | Buildings "never move", but Recall and Royal Switch move them, and Winged Boots let them walk | C12 | 96 (Recall) | Not possible |
| U4 | Thorn Mail does nothing when a Bodyguard takes the hit | C7 | | Keep, and say so |
| U5 | A flock strikes with its full damage although a trap has hurt it first | C7 | | Count what is left |
| U6 | Scrap Magnet only collects when its hero moves | B6 | | Keep, and say so |
| U7 | A stunned Tanker does not guard | C7 | | Keep, and say so |

## T. The text is wrong or leaves something out

| No. | Where | What |
|---|---|---|
| T1 | Fortify, Roar, Magnet of a hero King | Promise "shield for itself". A King never gets one |
| T2 | Rites on a King | "5 HP, takes hits", "never moves again" and "Virus host" are not true for him |
| T3 | Panel of a hero King | A Supporter King also gives +1 mana, an Aether King collects Scrap and evolves. Neither is said |
| T4 | Glossary: Ability power, Research, Evolve | Research and Synthesize never get stronger from it |
| T5 | Roar, Dragon Fist | Do not push Kings, buildings and large pieces |
| T6 | Spore Burst, Infest, glossary | Hellings, Husks, Thralls and the MegaMech cannot be infected |
| T7 | Glossary: Scrap | Hellings, Husks and Thralls leave none |
| T8 | Fire Breath | Also passes own pieces |
| T9 | Panel: Plain piece | Says "1 HP" with Plate Armour, when it has 2. The line is gone: the panel shows the HP and the four heroes anyway |
| T10 | Panel: Tanker | Does not show that it has already taken its hit this turn |
| T11 | Panel: Scrap | Also heals a hero by 1 before it evolves, and repairs the MegaMech |
| T12 | Fortify, Overdrive Stim, Rebuild | Not for the King, or not for a hero King |
| T13 | War Banner, Conscription | Two banners do not add up. The new Pawn can act from the next turn on |

## W. Cards that can be played for nothing

| Card | On whom |
|---|---|
| Rune of Warding | a King without scales |
| Winged Boots | whoever can go and strike there already: Kings, Queens, most Pawn heroes, dragons. Not Pawn Archers: with the boots they also strike sideways and backwards, so the first list was wrong about them |
| Jump Jets | Knights |
| Vampire Fang | pieces with 1 HP |
| Great Sword, Rune of Might, Vampire Fang, Parasite Crown | Eldritch Supporters, who cannot attack |
| Aegis | a piece that has 4 shield already |
| Haste | Eldritch Supporters |

They cannot be played there any more, and the card says why.
