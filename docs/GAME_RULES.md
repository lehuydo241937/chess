# Chess War: rules as built

Source: "Chess Resurgence v2.0" (`chess_war.pdf`). Lines marked **[mine]** are
gaps the PDF left open that were filled in to make the game playable. All
numbers live in `data/*.json` and `scripts/piece_config.json`, so they can be
tuned without touching code.

## Turn
- 3 AP per turn. Move or attack 1, play a card 1, hero ability 1-2.
- **[mine]** A piece can move or attack once per turn, and use its ability once
  per turn. Without this, one knight could walk to the king in a single turn.
- **[mine]** White gets fewer AP on turn 1 to offset moving first.
- Mana: +1 max each turn and refilled. Capture +1 (now). Losing a piece +2
  (arrives at the start of your next turn). **[mine]** cap 12.
- **[mine]** Start with 4 cards (Black 5), draw 1 per turn, hand limit 8. An empty deck
  reshuffles the discard pile.

- **[mine]** A turn takes 2 minutes at most; 1, 3 or no limit can be chosen before the match.
  When the time is up the turn ends by itself. The clock stands still while something moves,
  while a menu is open and while the computer thinks.

## Pieces
- Normal: 1 HP, classic movement, castling, en passant, promotion to Queen.
- Upgraded: a normal piece holding 1 item or rune.
- Hero: 2 item slots, 2 trap/rune slots, 3-5 HP, one ability.
- An attack that does not kill leaves the attacker where it was.
- King: always 1 HP. Dragon scales and MegaMech parts are armour on top.
- **[mine]** Infection cannot turn a King, but each point of it eats one dragon scale or one
  point of the egg's shell.
- **[mine]** Only an attack can take a King. Abilities, spells and traps cannot,
  and cannot move or infect one either.
- **[mine]** An *attack* is a piece striking with its own move or shot. Bodyguard, traps, Charge and
  Thorn Mail only answer attacks. A trap works first; if the attacker dies or changes sides
  from it, the attack does not happen.
- **[mine]** Counter Sigil and EMP Charge stop an attack for everybody a big attacker would hit, and it
  hits nobody twice when a Royal Switch brings the same hero under it again.
- **[mine]** Royal Switch works for every King on one square, with or without scales. While the own King is a
  Dragon of four squares it cannot be played, because he is never swapped.
- **[mine]** Charge also counts a killed Bodyguard. Thorn Mail does nothing when a Bodyguard takes the
  hit. A stunned Tanker does not guard.
- **[mine]** A flock that a trap has hurt strikes with the damage of what is left of it.
- **[mine]** An enemy that is pushed or pulled gets nothing from its new square: no Scrap, no promotion.
  A push goes straight away from the nearest square of the hero.
- **[mine]** An ability with several targets stops when its user changes sides on the way.
- **[mine]** Shield soaks damage first, adds up to 4 and is gone at the start of its owner's next
  turn. Damage beyond the last scale, or beyond a MegaMech part, does not reach the King.
- **[mine]** Parasite Crown infects whoever takes the hit, also a Bodyguard.
- **[mine]** Stim Pack costs a hero 1 HP. A King hero has only one, so he pays none. It makes the next attack
  stronger only by ability power: +1 for a Queen, +1 with 7 research. Its own +2 went when its move became free.
- **[mine]** Stim Pack and Overdrive Stim give one more move or attack this turn, no matter whether the
  piece has already used its own. What is not used is lost at the end of the turn. Haste is only for a
  piece that has already moved.
- Every card costs exactly 1 action, whatever it is played on. A card that is worth more costs more
  mana, never a second action.
- A move that a card or an ability gives (Haste, Overdrive Stim, Stim Pack) is free: it needs no action, so it
  also works when none is left. **[mine]** The piece uses up its free move before it pays for one. Only moves and
  attacks are free, no abilities. A flock has the free move of a member, unless one of them has moved.
- **[mine]** A piece that has just arrived waits for the next turn, whatever it is given: neither Haste
  nor a stim wakes it. A flock with a new member waits as well.
- **[mine]** A card cannot be played on a piece it would do nothing for, and says why
  (`CardRules.useless`): Winged Boots on whoever reaches all 8 squares anyway, Jump Jets on Knights,
  Vampire Fang with 1 HP, damage items on whoever cannot attack, Aegis at 4 shield, Rune of Warding
  on a King without scales, anything that moves a building.
- **[mine]** No card harms an enemy from anywhere on the board. Wyrmfire needs one of the own heroes or
  the own King within 2 squares of the target, Infest one of the own heroes or Hellings. A big piece
  is in reach if one of its squares is. (`reach` and `from` in `data/cards.json`.)
- **[mine]** Abilities in a line go in all 8 directions and past own pieces. Railgun hits the first two
  enemies, Flame Arrow and Fire Breath every enemy in the line, a big piece only once. Rocket
  Dash and Magnet need a free line.

## Hero = base piece x faction role
Role | HP | Damage | Always on
---|---|---|---
Supporter | 3 | 1 | Inspire: +1 mana at the start of your turn (once per side)
Archer | 3 | 1 | Hits along its piece's lines without leaving its square
Fighter | 4 | 2 |
Tanker | 5 | 1 | Bodyguard: once per enemy turn, takes a hit for an adjacent ally

Base | Perk
---|---
Pawn | Steps one square in any direction
Knight | A capture refunds 1 AP (once per turn)
Bishop | Ability recharges 1 turn faster. Iron bishops are Scholars
Rook | +1 HP
Queen | Ability power +1
King | Stays at 1 HP, costs 9 mana, and gives an army-wide aura

## Size
The PDF only says that flocks take more space, that some heroes are buildings and that
bigger boards make room for high-level heroes. The sizes and all rules here are **[mine]**.

Piece | Squares
---|---
Buildings, tanks, giants: Breacher Tank, Bunker Crawler, Hive Tower, Siege Abomination, Chitin Den, Brood Mother, Womb of Stone, Temple Keeper, Mountain Guardian, Recycler Unit, Piston Golem | 2x2
Elder Dragon, MegaMech | 2x2
Wide bodies and wings: Bone Bastion, Drake Breaker, Phoenix Empress, Bulkhead Golem | 2x1, side by side
Mounts, beasts, vehicles: Scout Engineer, Outrider Gunner, Hussar Walker, Iron Cavalier, Supply Hauler, Siege Cannon, Brood Burrow, Spine Stalker, Rabid Hunter, Queen of Maggots, Wind Rider, Comet Lancer, Drake Rider, Jade Charger, Rail Strider, Rocket Strider, Magnet Strider | 1x2, one behind the other
Helling flock | 2 to 6, any shape
Everyone who stands on two feet, slim towers (Bile Obelisk, Flame Pagoda, Missile Tower), the Courier Strider and every King | 1x1

- Hero sizes come from `occupy` in `scripts/piece_config.json`: a list of
  `[sideways, forward]` squares starting with `[0,0]`. Black's are turned around.
- A piece grows around the square it stands on. Allied pieces of one square step aside, up
  to 2 squares (a Pawn never onto its last row). Enemies, Kings, structures and
  other big pieces do not. Without room the rite cannot be played on that piece.
- The Dragon hatches even without room: it stays on one square and spreads out at the start
  of a turn when there is space.
- Big heroes and the Dragon keep their chess moves; the whole body moves and
  every square it lands on must be free. It never turns.
- An attack hits every enemy under the landing place, and the attacker moves in only
  if all of them die. Archers and structures aim at one square, measured from any of
  their own.
- A big piece can be hit on any of its squares, but only once per attack.
- A Pawn hero that is promoted grows to the size of a Queen hero, if there is room.
- A big hero that becomes a Thrall shrinks to one square. A returning Virus host waits
  until its body fits at home. Royal Switch and castling need pieces of one square.

## Transformation scene
**[mine]** The first time in a match that a hero appears, on either side, it gets a scene
of about 3.5 seconds (4 for growing into a dragon) in which the chess piece itself is
transformed in the way of its faction, and its class shows itself:
- **Iron Sovereignty**: armour flies in and slams onto the piece from the feet up, then the
  helmet, and the weapon last. Vehicles are bolted together around it the same way.
- **Eldritch Pact**: pawns, knights and most others are infested; limbs break out of the
  piece until it bursts. Bishops, kings, the Rook Archer and Tanker and the Queen Tanker are
  called in a rite: tentacles drag the piece under, and something else climbs out.
- **Dragon Soul**: a dragon flies in, coils around the piece and leaves it in armour. Knights
  jump onto the back of their dragon. The Rook Tanker and Fighter and the Elder Dragon grow
  out of the piece themselves.
- **Aether-Mech**: the piece turns like a lock, opens in panels, and unfolds into a robot.

The Egg, the Dragon-Eyed and the MegaMech have a scene too. After that the same hero gets a short version (0.6 seconds).
A click or any key skips a scene, and *Settings > Transformation scenes* turns them off. It
changes nothing in the rules.

**[mine]** Every unit also moves of its own: it breathes and looks around while it stands,
strikes or shoots when it attacks, and has a gesture for its ability. Damage is shown at the
moment the weapon lands. This changes nothing in the rules either.

## The screen
**[mine]** Everything on the screen is made of what the faction of the player is made of. None
of this changes the rules.
- **Mana** sits on the rim of the plate of each player: bolts for Iron, slime eggs for
  Eldritch, scales for Dragon, bulbs for Aether. The cost of a card is written on the same thing.
- **Deck**: lies beside the hand with the back of its faction and gets thinner.
- **Timeline**: the last ten moves of both players, smaller the older they are, and the turn
  being played on the right. Pointing at a move tells what it was and marks its squares. Traps of
  the opponent stay secret there.
- **Time left**: a ray of light that leaves the sign of the current turn and thins outward. The
  moves sit on it like pieces on a skewer, and light up as far as it reaches. It gets shorter, and turns from yellow to orange at one half and to red below one tenth, which
  also ticks. It is the same for every faction; only the sign it comes from differs.
- **Hero types**: a medal tells the class of a hero at a glance (green cross: support, blue
  crosshair: range, red swords: melee, amber shield: tank), and its name what it does
  (`scripts/ui/hero_type.gd`). The rite cards and the compendium wear the same four medals. Under
  *Transformation* the panel of a plain piece shows the four heroes it can become, with their
  numbers as HP / damage and size: a green heart, a red sword, and the squares it stands on (1x1,
  1x2, 2x1 or 2x2). Pointing at a row says the same in words.

  | | Supporter | Archer | Fighter | Tanker |
  |---|---|---|---|---|
  | Iron | Healer | Rail-gunner | Melee striker | Shield guard |
  | Eldritch | Spawning tower (King: Helling spawner) | Spore shooter | Melee devourer | Living wall (King: Husk spawner) |
  | Dragon | Spell caster | Fire shooter | Melee sweeper | Pushing guard |
  | Aether | Scrap collector | Missile launcher | Melee charger | Pulling guard |

  Iron Bishops are Scholars as well.
- **Piece panel**: moves, ability, perks, gear and state of any piece. Whatever is about squares has
  a small map (`scripts/core/reach.gd` works out the squares from the same data as the rules),
  and pointing at it lights the squares up on the board.
- **An enemy that is clicked** shows the squares it can go to and the pieces it can attack, in red.
- **An ability without a target** is shown first (its square glows, the pointer tells the result) and
  used with a second click, like a card.
- **The line at the bottom** says how to go on with the ability or card that has just been chosen, for
  example "Stim Pack: click the glowing Breacher Tank to use it." (`scripts/ui/hint_bar.gd`). Nothing
  in the panels and on the buttons gives such instructions.
- **Undo** (the round arrow above *End turn*, or Ctrl+Z; only against the computer): leads back to the
  start of the closest turn. That is the turn being played, or, as long as nothing has been done in
  it, the one before, and the moves of the computer are taken back as well. After that it works
  again only when the player has made a move, attack, card or ability; to end the turn is none. So it
  never leads back more than one turn. Cards and chance come again as they were. A defeat can
  be taken back, a victory cannot, and a match counts only once for unlocking. (`scripts/view/rewind.gd`)
- **Questions**: before a match is given up (*Restart match*, *Main menu*) and before a turn is ended
  while the King is in danger, a window asks and offers two answers.
- **A spell with a range** lights up the squares it reaches while it is chosen.
- **King warning**: names the enemies whose attacks could kill the King in the next turn, and says
  "together" when one of them is not enough. It counts
  his shield, scales or parts, the Tankers that would take a hit and the own traps that stop an
  attack (`GameState.king_danger`). With a Royal Switch near him it tries out every order of attacks,
  because other enemies may reach him on his new square. Abilities cannot kill a King, so they are not in it.
- **At the pointer** stands what a click there would do: the damage and what becomes of the piece, who
  takes the hit instead, what an ability or a spell does to whom, and whether the own King is in
  danger or safe afterwards. The action is tried out on a copy that only holds what the player may
  know (`Chronicle.preview`), so it never gives a hidden trap away. A Hero rite over a piece shows the finished hero in the
  piece panel and names the friends that have to step aside. Resting on land explains the land.
- **Hints**: the first match explains itself in three turns, a new faction its plan once
  (`scripts/ui/coach.gd`). *Got it* closes them. *Settings > Hints* turns these and the line at the
  bottom off.
- **Words** with a fixed meaning (attack, shield, stunned, infection and so on) are explained in
  one place, `scripts/ui/glossary.gd`, and shown wherever a text uses them; for a card in the hand,
  beside it.
- **Compendium** in the main menu: plan, words, land, decks and story of each faction, every
  model to turn around and set in motion, and every card (the rites and Dimension Shift also with
  each faction, in the words they have there). *How to play* only has the rules that
  hold for everyone.

## Factions
- **Iron Sovereignty**: Scholars Research (tiers 1-3 at 3, 7 and 12 points: +1 HP,
  +1 ability power, +1 damage for every hero) or Synthesize cards.
- **Eldritch Pact**: Supporters and Tankers become structures that spawn
  Hellings; adjacent Hellings join into a flock that moves together, stunned if one of them was. Archers
  and Fighters are Virus hosts: weak, they respawn at base once and infect whoever
  killed them (2) and whoever helped (1), but not by attacking. A plain piece flips at 3, a hero at 5, and
  becomes a weakened Thrall. No cure. 3x the dimension cards, which can also upgrade land.
- **Dragon Soul**: the King becomes an egg. It hatches into a Dragon (Wings and
  Claws, 6 turns; 4 scales, damage 2) or a Dragon-Eyed human who turns every hero into a
  dragon (4 turns; 2 scales, damage 2). The numbers are **[mine]**.
- **Aether-Mech**: a fallen piece leaves 1 Scrap and a fallen hero 2 (Hellings, Husks and Thralls none); 3 Scrap evolves a hero. With 3
  different hero roles in play the King assembles the 2x2 MegaMech, if only he and those heroes
  stand in the way. Each part
  has its own HP, ability and trap slot; when all are gone the King pops out, with the items and runes
  he had before **[mine]**. Rebuild only brings back a part that was lost. Salvage only
  takes the Scrap it can pay for, up to the limit of 12 mana **[mine]**.

## Unlocking
A player starts with Iron Sovereignty. Playing Iron unlocks Eldritch Pact, playing Eldritch unlocks
Dragon Soul, and playing Dragon unlocks Aether-Mech, each with both decks and its cover.
- **[mine]** Playing means a match that reached its end: won, lost or drawn. Leaving early does
  not count, and neither does what the computer plays.
- **[mine]** The computer may play any faction. Two people at one screen both choose from what is
  unlocked.
- **[mine]** The cover with all four factions comes with the last one.
- One cover is shown each time the title opens, drawn by chance from the unlocked ones.

## Dimension cards
First one turns your half into your land. Later ones add an 8x8 board to the
left, right or behind. Eldritch may instead upgrade land it already owns.
Land effect **[mine]**: Iron +1 research a turn; Eldritch infects enemies on it
and spawns a Helling on every even turn (level 2 spawns one each turn); Dragon heals its pieces
on it; Aether drops Scrap.

## Winning
Capture the enemy King. **[mine]** Turn 150 is a draw.

## Online [mine]

- **Two ways to an opponent:** *Find match* brings two strangers together. *Open a room* gives a code
  of 4 letters for a friend.
- **Turn length:** strangers meet if they have chosen the same one, or if one of them has *Any*. In a
  room the host decides, and can change it until the friend comes. A friend who has chosen another
  one is told and asked before joining. If both have *Any*, a turn has 2 minutes.
- **Sides** are drawn by lot. Only unlocked factions can be played, as at one PC.
- **The server plays the match.** It has the only complete copy, checks every action by the real
  rules, and tells each player only what they may know: of the enemy's cards the number, of their
  hidden traps that they exist, of the own deck what is in it but not the order.
- **The clock** also runs behind the pause menu. If a player's own clock fails to end a turn, the
  server does it 60 seconds later (the time that animations take on their screen).
- **Lost connection:** the game tries to get back by itself. Whoever is gone for 2 minutes loses.
- **Giving up** loses. A match that was not played to its end unlocks no faction.

## Balance of the decks
**[mine]** The deck lists are tuned so that all eight decks win about equally often when two computer players of the same
level play them. The goal is 45 to 55 % on every level; `python tools/sim/balance.py goal --games 200` checks it. Measured on
2027-01-01 with 11200 matches on each level (a draw is half a win, chance moves a deck by up to 1.9 points). In brackets
the deck lists before, when the computer had just learned Stim Pack (chance: 2.6 points, on Hard 3.3):

| Deck | Easy | Normal | Hard |
|---|---|---|---|
| Technology Advancing | 49.7 % (50.2 %) | 52.7 % (57.5 %) | 47.2 % (50.3 %) |
| Stim Mania | 46.5 % (50.7 %) | 51.9 % (57.6 %) | 53.6 % (60.9 %) |
| Helling Spawner | 52.0 % (50.6 %) | 49.4 % (49.3 %) | 48.2 % (47.8 %) |
| The Virus | 51.4 % (49.6 %) | 50.2 % (48.5 %) | 47.6 % (45.5 %) |
| Wings and Claws | 51.6 % (52.0 %) | 51.4 % (43.2 %) | 48.0 % (39.2 %) |
| The Eye and the Dragon Fist | 51.2 % (50.0 %) | 48.2 % (49.3 %) | 52.5 % (51.1 %) |
| MegaMech Assembly | 49.8 % (48.7 %) | 46.7 % (46.7 %) | 50.1 % (52.8 %) |
| Scrap Evolution | 47.8 % (48.3 %) | 49.6 % (47.9 %) | 52.7 % (52.4 %) |

On Easy the computer makes mistakes on purpose, and how many depends on its deck (`EASY_NOISE` in
`scripts/core/computer_player.gd`): the cards are the same on all levels, but a strong deck is played worse. The computer on
Easy does not know Stim Pack.

What was learned while tuning: the cards in a deck matter most. Stim Mania got weaker through fewer Fighters and only one Jump
Jets, Wings and Claws stronger through one Haste. A longer wait for Stim Pack (3 turns), an egg that hatches after 5 turns or a
Dragon with 5 scales changed nothing that could be measured.

Single pairings still favor one side: on Normal The Virus wins 68 % against The Eye and 34 % against Scrap Evolution, on Hard
only 30 % against Scrap Evolution. Measure again after a change to cards, abilities, heroes or the computer player.
