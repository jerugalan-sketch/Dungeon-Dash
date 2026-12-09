# Dungeon Dash

A small turn-based adventure game written in Python with tkinter. Explore a hand-made map, fight random monsters in Pokémon-style battles, collect gear and level up.

## Features

- **Map exploration:** move north, south, east and west across a 7x7 world made of plains, forests, caves, swamps and a safe town.
- **Mini map:** unexplored tiles stay dark and are revealed as you walk. Your position is the red dot.
- **Random encounters:** each terrain has its own encounter chance and its own monsters.
- **Turn-based battles:** choose Fight, Bag, Defend or Run.
  - The faster side attacks first.
  - Attacks can miss or land critical hits.
  - Fire and physical moves can be super effective or not very effective depending on the enemy.
- **Equipment:** swords and shields with their own ATK, DEF and SPD stats. Heavier gear hits harder but slows you down.
- **Consumables:** HP potions and MP potions, usable in and out of battle.
- **Progression:** earn XP and gold, level up, and find loot from defeated enemies.
- **Town:** rest at the inn and buy potions with your gold.

## Requirements

- Python 3.8 or newer
- tkinter (included with the standard Python installer on Windows and macOS)

On some Linux systems tkinter is a separate package:

```
sudo apt install python3-tk
```

There are no other dependencies.

## How to run

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:

```
python main.py
```

## Controls

| Action | Control |
|---|---|
| Move | North / South / East / West buttons, or `W` `A` `S` `D` |
| Equip or unequip gear | Select it in the Equipment list, then click **Equip / Unequip** |
| Use a potion | Select it in the Items list, then click **Use Item** |
| Battle | Click **Fight**, **Bag**, **Defend** or **Run** |
| Rest or shop | Available when standing in the town tile |

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Entry point that opens the game window |
| `game.py` | The `Game` class: tkinter layout, movement, inventory and battle flow |
| `player.py` | The `Player` class: stats, equipment bonuses and levelling |
| `enemies.py` | Enemy definitions and the `Enemy` class |
| `items.py` | Equipment, consumables, moves and loot chances |
| `world.py` | Map layout, tile colors and encounter rates |
| `combat.py` | Damage formula |

## Customizing

- **Add an enemy:** add a new entry to the `ENEMIES` list in `enemies.py`.
- **Add equipment or potions:** add entries to `EQUIPMENT` or `CONSUMABLES` in `items.py`.
- **Change the map:** edit the `MAP` grid in `world.py`. `T` is town, `P` plains, `F` forest, `C` cave, `S` swamp, `W` water and `M` mountains (the last two are impassable).

## Building an executable (Windows)

```
pip install pyinstaller
pyinstaller --onefile --windowed --name "Dungeon Dash" main.py
```

The game is created at `dist/Dungeon Dash.exe`.

## License

Add a license of your choice here, for example MIT.
