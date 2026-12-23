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

## Pieces
- Normal: 1 HP, classic movement, castling, en passant, promotion to Queen.
- Upgraded: a normal piece holding 1 item or rune.
- Hero: 2 item slots, 2 trap/rune slots, 3-5 HP, one ability.
- An attack that does not kill leaves the attacker where it was.
- King: always 1 HP. Dragon scales and MegaMech parts are armour on top.
- **[mine]** Only an attack can take a King. Abilities, spells and traps cannot,
  and cannot move or infect one either.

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
King | Stays at 1 HP, costs 8 mana and 2 AP, and gives an army-wide aura

## Factions
- **Iron Sovereignty**: Scholars Research (tiers 1-3 at 3, 7 and 12 points: +1 HP,
  +1 ability power, +1 damage for every hero) or Synthesize cards.
- **Eldritch Pact**: Supporters and Tankers become structures that spawn
  Hellings; adjacent Hellings join into a flock that moves together. Archers
  and Fighters are Virus hosts: weak, they respawn at base once and infect whoever
  killed them (2) and whoever helped (1). A plain piece flips at 3, a hero at 4, and
  becomes a weakened Thrall. No cure. 3x the dimension cards, which can also upgrade land.
- **Dragon Soul**: the King becomes an egg. It hatches into a Dragon (Wings and
  Claws, 4 turns) or a Dragon-Eyed human who turns every hero into a dragon (3 turns).
- **Aether-Mech**: a fallen piece leaves 1 Scrap and a fallen hero 2; 3 Scrap evolves a hero. With 3
  different hero roles in play the King assembles the 2x2 MegaMech. Each part
  has its own HP, ability and trap slot; when all are gone the King pops out.

## Dimension cards
First one turns your half into your land. Later ones add an 8x8 board to the
left, right or behind. Eldritch may instead upgrade land it already owns.
Land effect **[mine]**: Iron +1 research a turn; Eldritch infects enemies on it
(level 2 also grows a Helling each turn); Dragon heals its heroes; Aether drops
Scrap.

## Winning
Capture the enemy King. **[mine]** Turn 150 is a draw.
