"""
a_maze_ing.py - Main entry point for the A-Maze-ing maze generator.

Usage::

    python a_maze_ing.py config.txt
"""

import os
import random
import sys
from typing import List, Optional, Tuple

from mazegen import MazeGenerator
from mazegen.pattern42 import draw_42
from open_area import check_open_areas, OpenAreaError
from maze_parser import parse_config

COLOURS = {
    "1": ("\033[37m", "white"),
    "2": ("\033[32m", "green"),
    "3": ("\033[31m", "red"),
    "4": ("\033[34m", "blue"),
    "5": ("\033[33m", "yellow"),
    "6": ("\033[35m", "magenta"),
    "7": ("\033[36m", "cyan"),
    "8": ("\033[38;5;93m", "purple"),
}

RESET = "\033[0m"
CYAN = "\033[36m"

MAX_RETRIES = 10


def clear() -> None:
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def build_maze(
    width: int,
    height: int,
    seed: int,
    perfect: bool,
) -> Tuple[MazeGenerator, bool]:
    """
    Create and fully generate a maze.

    Retries up to MAX_RETRIES times if a 3x3 open area is detected
    (can occur when perfect=False adds extra wall removals).

    Args:
        width:
            Maze width in cells.
        height:
            Maze height in cells.
        seed:
            Random seed for reproducibility.
        perfect:
            Whether the maze should be perfect.

    Returns:
        Tuple containing:
            - MazeGenerator instance
            - Boolean indicating whether the maze is too small
              for the 42 pattern
    """

    for attempt in range(MAX_RETRIES):

        random.seed(seed + attempt)

        mg = MazeGenerator(width, height, seed=seed + attempt)

        mg.reserve_42()
        mg.generate()

        if not perfect:
            extra_breaks = max(1, (width * height) // 20)
            mg.add_loops(extra_breaks)

        # Draw the pattern after all wall modifications (including loops)
        # so it is applied exactly once and cannot be corrupted by add_loops.
        if not mg.skip_42:
            draw_42(mg.grid)

        try:
            check_open_areas(mg.grid)
        except OpenAreaError:
            continue

        return mg, mg.skip_42

    sys.exit(
        f"Error: could not generate a valid maze without 3x3 open areas "
        f"after {MAX_RETRIES} attempts."
    )


def _display(
    mg: MazeGenerator,
    wall_color: str,
    mark_color: str,
) -> None:
    """
    Display the maze without the solution path.

    Args:
        mg:
            Maze generator instance.
        wall_color:
            ANSI wall colour code.
        mark_color:
            ANSI colour for the 42 pattern.
    """

    w, h = mg.width, mg.height

    print(wall_color + "+" + "---+" * w + RESET)

    for y in range(h):

        row_top = wall_color + "|" + RESET
        row_bot = wall_color + "+" + RESET

        for x in range(w):

            cell = mg.grid[y][x]

            mark = cell.get("mark", "")

            if mark in ("4", "2"):
                content = mark_color + f" {mark} " + RESET
            else:
                content = "   "

            row_top += content

            row_top += (
                wall_color + "|" + RESET
                if cell["E"]
                else " "
            )

            row_bot += (
                wall_color + "---+" + RESET
                if cell["S"]
                else wall_color + "   +" + RESET
            )

        print(row_top)
        print(row_bot)


def _display_with_path(
    mg: MazeGenerator,
    path: List[str],
    entry: Tuple[int, int],
    exit_: Tuple[int, int],
    wall_color: str,
    mark_color: str,
) -> None:
    """
    Display the maze with the BFS solution path.

    Args:
        mg:
            Maze generator instance.
        path:
            Solution path directions.
        entry:
            Entry coordinates.
        exit_:
            Exit coordinates.
        wall_color:
            ANSI wall colour code.
        mark_color:
            ANSI colour for the 42 pattern.
    """

    w, h = mg.width, mg.height

    px, py = entry

    path_cells = {(px, py)}

    for step in path:

        if step == "N":
            py -= 1

        elif step == "S":
            py += 1

        elif step == "E":
            px += 1

        elif step == "W":
            px -= 1

        path_cells.add((px, py))

    print(wall_color + "+" + "---+" * w + RESET)

    for y in range(h):

        row_top = wall_color + "|" + RESET
        row_bot = wall_color + "+" + RESET

        for x in range(w):

            cell = mg.grid[y][x]

            mark = cell.get("mark", "")

            if mark in ("4", "2"):
                content = mark_color + f" {mark} " + RESET

            elif (x, y) == entry:
                content = " S "

            elif (x, y) == exit_:
                content = " E "

            elif (x, y) in path_cells:
                content = CYAN + " . " + RESET

            else:
                content = "   "

            row_top += content

            row_top += (
                wall_color + "|" + RESET
                if cell["E"]
                else " "
            )

            row_bot += (
                wall_color + "---+" + RESET
                if cell["S"]
                else wall_color + "   +" + RESET
            )

        print(row_top)
        print(row_bot)


def _pick_colour(prompt: str) -> Optional[str]:
    """
    Display an interactive colour picker.

    Args:
        prompt:
            Prompt displayed to the user.

    Returns:
        ANSI colour code or None if invalid selection.
    """

    print(f"\n  {prompt}")

    for key, (ansi, name) in COLOURS.items():
        print(f"  [{key}] {ansi}{name}{RESET}")

    choice = input("  > ").strip()

    if choice in COLOURS:
        return COLOURS[choice][0]

    return None


def main() -> None:
    """Program entry point."""

    if len(sys.argv) != 2:
        sys.exit("Usage: python3 a_maze_ing.py config.txt")

    try:
        config = parse_config(sys.argv[1])

        width = config["width"]
        height = config["height"]

        entry = config["entry"]
        exit_ = config["exit"]

        seed = config["seed"]
        perfect = config["perfect"]

        wall_color = COLOURS["1"][0]
        mark_color = COLOURS["7"][0]

        show_path = True

        mg, too_small = build_maze(
            width,
            height,
            seed,
            perfect,
        )

        # Cache the solution; recompute only when the maze changes.
        path = mg.solve(entry, exit_)

        while True:

            clear()

            print(
                f"  Seed: {seed}"
                f"  |  Size: {width}x{height}"
                f"  |  Perfect: {perfect}"
                f"  |  Entry: {entry}"
                f"  ->  Exit: {exit_}"
            )

            if too_small:
                print(
                    f"  Error: maze size ({width}x{height}) "
                    f"is too small to display the '42' pattern "
                    f"(minimum: 15x13).",
                    file=sys.stderr,
                )

            if show_path:
                _display_with_path(
                    mg,
                    path,
                    entry,
                    exit_,
                    wall_color,
                    mark_color,
                )
            else:
                _display(
                    mg,
                    wall_color,
                    mark_color,
                )

            print("\n  === A-Maze-ing ===")
            print("  [n] new maze (new seed)")
            print("  [r] regenerate (same seed)")
            print("  [p] toggle path")
            print("  [c] change wall colour")
            print("  [m] change 42 pattern colour")
            print("  [q] quit & save")

            cmd = input("  > ").strip().lower()

            if cmd == "n":

                seed = random.randint(0, 999999)

                mg, too_small = build_maze(
                    width,
                    height,
                    seed,
                    perfect,
                )

                path = mg.solve(entry, exit_)

            elif cmd == "r":

                mg, too_small = build_maze(
                    width,
                    height,
                    seed,
                    perfect,
                )

                path = mg.solve(entry, exit_)

            elif cmd == "p":
                show_path = not show_path

            elif cmd == "c":

                picked = _pick_colour(
                    "Choose wall colour:",
                )

                if picked:
                    wall_color = picked

            elif cmd == "m":

                picked = _pick_colour(
                    "Choose 42 pattern colour:",
                )

                if picked:
                    mark_color = picked

            elif cmd == "q":
                break

        hex_rows = mg.to_hex()

        out_path = config["output_file"]

        with open(out_path, "w", encoding="utf-8") as fh:

            for row in hex_rows:
                fh.write(row + "\n")

            fh.write("\n")

            fh.write(f"{entry[0]},{entry[1]}\n")
            fh.write(f"{exit_[0]},{exit_[1]}\n")

            fh.write("".join(path) + "\n")

        print(f"\n  Maze saved to {out_path!r}.")

    except KeyboardInterrupt:
        print("\n  Interrupted.")

    except Exception as exc:
        sys.exit(f"Unexpected error: {exc}")


if __name__ == "__main__":
    main()
