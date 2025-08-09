# Mage Hero 1v99 — Python Game with PgZero
## Description

Mage Hero 1v99 is a 2D game developed in Python using PgZero (pgzrun). The player controls a mage who can walk, jump, and cast magic balls to fight enemies that progressively level up.

The game features movement with physics (gravity, jumping), simple enemy AI, moving platforms, and an attack system with charge time and visual projectile trajectory. It also includes sounds and music which can be toggled on/off.

## Technologies and Libraries Used
- Python 3.x

- Pygame Zero (pgzrun) — for simplified game development

- Pygame (Rect) — for collision detection

- Built-in modules: random (randomization), math (geometric calculations)

## Controls
- A / D: move left/right

- Spacebar: jump

- Left mouse click + hold: aim and charge magic attack

- Release mouse click: launch magic ball with damage based on charge time

- On-screen buttons: start game, toggle music, quit

## How to run
- Install Python 3 (if not installed).

- Install Pygame Zero with:
`pip install pgzero`
- Save the code in a file, e.g., mage_hero.py.

- Run the game from the terminal with:
`pgzrun mage_hero.py`

## Main Code Structure
- Music and sound effects system with on/off toggle.

- Visual indicators for player health and mana.

- Visual and audio feedback for attacks, jumps, damage, and footsteps.

- Simple animations for idle, running, and attacking states.

- Projectile trajectory preview while charging attack.

## Possible Improvements
- More enemy types and variety.

- Enhanced animations and visual effects.

- More complex stages or maps.

- Adjusted difficulty progression and smarter enemy AI.