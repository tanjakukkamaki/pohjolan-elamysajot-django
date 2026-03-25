"""Terminal Worm game (a classic snake variant) using curses.

Run:
    python worm_game.py
"""

from __future__ import annotations

import curses
import random
import sys
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    y: int
    x: int


DIRECTIONS = {
    curses.KEY_UP: Point(-1, 0),
    curses.KEY_DOWN: Point(1, 0),
    curses.KEY_LEFT: Point(0, -1),
    curses.KEY_RIGHT: Point(0, 1),
}


def spawn_food(height: int, width: int, worm: list[Point]) -> Point:
    occupied = set(worm)
    while True:
        p = Point(random.randint(1, height - 2), random.randint(1, width - 2))
        if p not in occupied:
            return p


def draw_border(stdscr: curses.window, height: int, width: int) -> None:
    for x in range(width):
        stdscr.addch(0, x, "#")
        stdscr.addch(height - 1, x, "#")
    for y in range(height):
        stdscr.addch(y, 0, "#")
        stdscr.addch(y, width - 1, "#")


def run(stdscr: curses.window) -> None:
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(120)

    height, width = stdscr.getmaxyx()
    if height < 12 or width < 30:
        stdscr.addstr(0, 0, "Window too small. Need at least 30x12.")
        stdscr.getch()
        return

    worm = [
        Point(height // 2, width // 2 - 1),
        Point(height // 2, width // 2),
        Point(height // 2, width // 2 + 1),
    ]
    direction = Point(0, 1)
    food = spawn_food(height, width, worm)
    score = 0

    while True:
        stdscr.erase()
        draw_border(stdscr, height, width)

        stdscr.addstr(0, 2, f" Score: {score} ")
        stdscr.addstr(0, max(2, width - 18), " q to quit ")

        for i, segment in enumerate(worm):
            stdscr.addch(segment.y, segment.x, "@" if i == len(worm) - 1 else "o")

        stdscr.addch(food.y, food.x, "*")

        key = stdscr.getch()
        if key == ord("q"):
            break
        if key in DIRECTIONS:
            candidate = DIRECTIONS[key]
            if not (candidate.x == -direction.x and candidate.y == -direction.y):
                direction = candidate

        head = worm[-1]
        new_head = Point(head.y + direction.y, head.x + direction.x)

        # Border collision
        if new_head.x in (0, width - 1) or new_head.y in (0, height - 1):
            break

        # Self collision
        if new_head in worm:
            break

        worm.append(new_head)

        if new_head == food:
            score += 1
            food = spawn_food(height, width, worm)
            # Slightly increase speed as score rises.
            stdscr.timeout(max(50, 120 - score * 2))
        else:
            worm.pop(0)

        stdscr.refresh()
        time.sleep(0.01)

    stdscr.nodelay(False)
    stdscr.addstr(height // 2, max(2, width // 2 - 7), f"Game Over! Score: {score}")
    stdscr.addstr(height // 2 + 1, max(2, width // 2 - 10), "Press any key to exit")
    stdscr.getch()


def main() -> None:
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print("This game requires an interactive terminal (TTY).")
        return

    try:
        curses.wrapper(run)
    except curses.error as exc:
        print(f"Unable to start curses UI in this terminal: {exc}")


if __name__ == "__main__":
    main()
