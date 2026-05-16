"""
open_area.py - Validate that the maze has no 3x3 fully-open areas.
"""

from typing import Dict, List, Union

Cell = Dict[str, Union[bool, str]]


class OpenAreaError(Exception):
    """Raised when a 3x3 fully-open area is detected in the maze."""

    pass


def check_open_areas(grid: List[List[Cell]]) -> None:
    """
    Scan the grid for any 3x3 block of completely open cells.

    A cell is considered *fully open* when all four of its boolean wall
    values are ``False``.  Nine such adjacent cells in a 3x3 arrangement
    violate the project rule that corridors may not be wider than two cells.

    Raises:
        OpenAreaError: If a 3x3 fully-open area is detected, so that
            the caller can regenerate the maze.

    Args:
        grid: 2-D list of Cell dicts as produced by :class:`MazeGenerator`.
    """
    height = len(grid)
    width = len(grid[0])

    for y in range(height - 2):
        for x in range(width - 2):
            open_count = 0
            for dy in range(3):
                for dx in range(3):
                    cell = grid[y + dy][x + dx]
                    if not any(cell[d] for d in ("N", "E", "S", "W")):
                        open_count += 1
            if open_count == 9:
                raise OpenAreaError(
                    f"3x3 fully-open area detected at "
                    f"({x},{y})-({x+2},{y+2})."
                )
