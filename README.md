# Chinese Meal Snake (macOS-ready)

A lightweight Snake game themed around Chinese takeaway dishes (dumplings, fried rice, noodles, honey chicken), built with Python standard library only.

## Why this works out of the box on macOS

- Uses only built-in Python modules (`curses`, `time`, `random`)
- No external dependencies
- Runs directly in Terminal

## Run

```bash
python3 chinese_meal_snake.py
```

## Controls

- Arrow keys **or** WASD to move
- `q` to quit
- After game over: `r` to restart, `q` to quit

## Notes

- Recommended terminal size: at least `50x18`
- Score increases based on dish value:
  - Dumpling: +10
  - Fried Rice: +15
  - Honey Chicken: +20
  - Noodles: +25

## Quick sanity test

```bash
python3 chinese_meal_snake.py --self-test
```

This runs a tiny non-interactive check and exits with status 0 on success.
