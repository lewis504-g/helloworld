#!/usr/bin/env python3
"""
Chinese Meal Snake - a terminal snake game that works out of the box on macOS
using only Python's standard library.

Run:
    python3 chinese_meal_snake.py
"""

from __future__ import annotations

import curses
import random
import sys
import time
from dataclasses import dataclass
from typing import Dict, List, Tuple

Position = Tuple[int, int]

FOOD_TYPES: List[Tuple[str, int, str]] = [
    ("🥟 Dumpling", 10, "d"),
    ("🍚 Fried Rice", 15, "r"),
    ("🍯 Honey Chicken", 20, "h"),
    ("🍜 Noodles", 25, "n"),
]

DIRECTIONS: Dict[str, Position] = {
    "UP": (-1, 0),
    "DOWN": (1, 0),
    "LEFT": (0, -1),
    "RIGHT": (0, 1),
}

OPPOSITE = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT",
}


@dataclass
class GameState:
    snake: List[Position]
    direction: str
    next_direction: str
    food: Position
    food_name: str
    food_points: int
    food_char: str
    score: int
    speed: float
    running: bool = True


def make_food(height: int, width: int, occupied: set[Position]) -> Tuple[Position, str, int, str]:
    while True:
        pos = (random.randint(1, height - 2), random.randint(1, width - 2))
        if pos not in occupied:
            food_name, food_points, food_char = random.choice(FOOD_TYPES)
            return pos, food_name, food_points, food_char


def init_game(height: int, width: int) -> GameState:
    center = (height // 2, width // 2)
    snake = [
        center,
        (center[0], center[1] - 1),
        (center[0], center[1] - 2),
    ]
    food, food_name, food_points, food_char = make_food(height, width, set(snake))
    return GameState(
        snake=snake,
        direction="RIGHT",
        next_direction="RIGHT",
        food=food,
        food_name=food_name,
        food_points=food_points,
        food_char=food_char,
        score=0,
        speed=0.12,
    )


def handle_key(key: int, state: GameState) -> None:
    mapping = {
        curses.KEY_UP: "UP",
        curses.KEY_DOWN: "DOWN",
        curses.KEY_LEFT: "LEFT",
        curses.KEY_RIGHT: "RIGHT",
        ord("w"): "UP",
        ord("s"): "DOWN",
        ord("a"): "LEFT",
        ord("d"): "RIGHT",
    }
    if key in mapping:
        requested = mapping[key]
        if requested != OPPOSITE[state.direction]:
            state.next_direction = requested


def step(state: GameState, height: int, width: int) -> None:
    state.direction = state.next_direction
    dr, dc = DIRECTIONS[state.direction]
    head = state.snake[0]
    new_head = (head[0] + dr, head[1] + dc)

    # Wall collision
    if new_head[0] <= 0 or new_head[0] >= height - 1 or new_head[1] <= 0 or new_head[1] >= width - 1:
        state.running = False
        return

    # Self collision
    if new_head in state.snake:
        state.running = False
        return

    state.snake.insert(0, new_head)

    # Food eaten
    if new_head == state.food:
        state.score += state.food_points
        state.speed = max(0.05, state.speed * 0.97)
        state.food, state.food_name, state.food_points, state.food_char = make_food(height, width, set(state.snake))
    else:
        state.snake.pop()


def draw(stdscr: curses.window, state: GameState, height: int, width: int) -> None:
    stdscr.erase()
    stdscr.border()

    title = " Chinese Meal Snake "
    stdscr.addstr(0, max(2, width // 2 - len(title) // 2), title)

    hud = f" Score: {state.score} | Next Dish: {state.food_name} (+{state.food_points}) | q: quit "
    stdscr.addstr(height - 1, 2, hud[: width - 4])

    # Food
    fr, fc = state.food
    stdscr.addstr(fr, fc, state.food_char)

    # Snake
    hr, hc = state.snake[0]
    stdscr.addstr(hr, hc, "@")
    for r, c in state.snake[1:]:
        stdscr.addstr(r, c, "o")

    stdscr.refresh()


def game_over(stdscr: curses.window, state: GameState, height: int, width: int) -> None:
    msg1 = "GAME OVER"
    msg2 = f"Final score: {state.score}"
    msg3 = "Press r to play again, or q to quit"

    stdscr.addstr(height // 2 - 1, max(2, width // 2 - len(msg1) // 2), msg1)
    stdscr.addstr(height // 2, max(2, width // 2 - len(msg2) // 2), msg2)
    stdscr.addstr(height // 2 + 1, max(2, width // 2 - len(msg3) // 2), msg3)
    stdscr.refresh()


def run(stdscr: curses.window) -> None:
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(0)

    min_height, min_width = 18, 50

    while True:
        height, width = stdscr.getmaxyx()
        if height < min_height or width < min_width:
            stdscr.erase()
            stdscr.addstr(0, 0, f"Please resize terminal to at least {min_width}x{min_height}.")
            stdscr.addstr(1, 0, f"Current size: {width}x{height}")
            stdscr.addstr(3, 0, "Press q to quit.")
            stdscr.refresh()
            key = stdscr.getch()
            if key in (ord("q"), ord("Q")):
                return
            time.sleep(0.05)
            continue

        state = init_game(height, width)

        while state.running:
            key = stdscr.getch()
            if key in (ord("q"), ord("Q")):
                return
            handle_key(key, state)
            step(state, height, width)
            draw(stdscr, state, height, width)
            time.sleep(state.speed)

        game_over(stdscr, state, height, width)
        while True:
            key = stdscr.getch()
            if key in (ord("q"), ord("Q")):
                return
            if key in (ord("r"), ord("R")):
                break
            time.sleep(0.05)


def self_test() -> int:
    random.seed(1)
    state = init_game(20, 60)
    assert len(state.snake) == 3
    for _ in range(5):
        step(state, 20, 60)
        if not state.running:
            return 1
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(self_test())
    try:
        curses.wrapper(run)
    except KeyboardInterrupt:
        pass
