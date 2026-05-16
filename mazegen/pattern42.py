import sys
from typing import List, Dict, Union

Cell = Dict[str, Union[bool, str]]

PATTERN = [
    [1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1],
]

# Original pattern dimensions
_PAT_H = len(PATTERN)       # 9
_PAT_W = len(PATTERN[0])    # 11

# Need 2-cell padding around the pattern
MIN_WIDTH = _PAT_W + 4      # 15
MIN_HEIGHT = _PAT_H + 4     # 13


def get_scale(width: int, height: int) -> int:
    """
    Return:
        1 -> pattern should be displayed
        0 -> maze too small, skip pattern
    """
    if width < MIN_WIDTH or height < MIN_HEIGHT:
        return 0
    return 1


def scale_pattern(pattern: List[List[int]], scale: int) -> List[List[int]]:
    """Scale pattern by repeating rows and columns."""
    out: List[List[int]] = []

    for row in pattern:
        scaled_row: List[int] = []

        for value in row:
            scaled_row.extend([value] * scale)

        for _ in range(scale):
            out.append(scaled_row[:])

    return out


def close_cell(grid: List[List[Cell]], x: int, y: int) -> None:
    """Close all walls around a cell."""

    h = len(grid)
    w = len(grid[0])

    grid[y][x]["N"] = True
    grid[y][x]["E"] = True
    grid[y][x]["S"] = True
    grid[y][x]["W"] = True

    if y > 0:
        grid[y - 1][x]["S"] = True

    if y < h - 1:
        grid[y + 1][x]["N"] = True

    if x > 0:
        grid[y][x - 1]["E"] = True

    if x < w - 1:
        grid[y][x + 1]["W"] = True


def draw_42(grid: List[List[Cell]]) -> None:
    """
    Draw the '42' pattern in the center of the maze.

    If the maze is too small, print an error to stderr and skip the pattern.
    """

    h = len(grid)
    w = len(grid[0])

    scale = get_scale(w, h)

    if scale == 0:
        print(
            f"Error: maze size ({w}×{h}) is too small "
            f"to display the '42' pattern "
            f"(minimum: {MIN_WIDTH}×{MIN_HEIGHT}).",
            file=sys.stderr
        )
        return

    pattern = scale_pattern(PATTERN, scale)

    ph = len(pattern)
    pw = len(pattern[0])

    # Center pattern
    ox = (w - pw) // 2
    oy = (h - ph) // 2

    for dy, row in enumerate(pattern):
        for dx, value in enumerate(row):

            if value != 1:
                continue

            x = ox + dx
            y = oy + dy

            if not (0 <= x < w and 0 <= y < h):
                continue

            close_cell(grid, x, y)

            # Left half = 4
            # Right half = 2
            grid[y][x]["mark"] = "4" if dx < pw // 2 else "2"
