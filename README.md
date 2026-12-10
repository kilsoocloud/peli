# Knight Arena

A small action-combat game made with [pygame](https://www.pygame.org/). Pick a race
(Elf, Human or Orc), then fight waves of enemies as a knight with a sword and shield.

## Controls

| Key | Action |
| --- | --- |
| WASD / arrow keys | Move |
| Mouse | Aim |
| Left click / Space | Swing sword |
| Right click / Shift (hold) | Raise shield, blocks hits from the front |
| Q | Holy Smite: burst around you that hurts enemies and destroys arrows |
| E | Holy Mend: heal yourself |
| Esc | Back to race select |

## Levelling up

Kills give XP. Every level gives **2 attribute points** to spend on:

| Attribute | Effect per point |
| --- | --- |
| Strength | +10% melee damage |
| Dexterity | Faster sword swings |
| Toughness | +10% health, more stamina, cheaper blocking |
| Luck | Chance of 5x XP from a kill, and better odds of loot and better loot |
| Faith | Stronger Smite and Mend, more piety (mana) |

Monsters sometimes drop health or piety orbs; Luck makes drops more likely and more often the bigger kind.

## Run it on your computer

```
pip install pygame
python main.py
```

## Run it in the browser

The game is written so it also runs in the browser through [pygbag](https://github.com/pygame-web/pygbag).
The workflow in `.github/workflows/pages.yml` builds it and publishes it to GitHub Pages on every push to `main`.

To turn that on, open the repository's **Settings > Pages** and set **Source** to **GitHub Actions**.
(GitHub Pages for a private repository needs a paid GitHub plan; a public repository works on the free plan.)

To build it yourself instead: `pip install pygbag`, then `python -m pygbag main.py` and open http://localhost:8000.
