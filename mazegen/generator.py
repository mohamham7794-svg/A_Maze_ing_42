import random
from collections import deque
from typing import Dict, List, Optional, Set, Tuple, Union

from .pattern42 import draw_42, scale_pattern, PATTERN, get_scale

Cell = Dict[str, Union[bool, str]]


class MazeGenerator:
    """
    DFS-based maze generator with BFS solver and hexadecimal export support.

    Features:
        - Iterative DFS maze generation
        - BFS shortest-path solving
        - Optional imperfect maze generation with loops
        - Embedded "42" pattern reservation
        - Hexadecimal maze export
    """

    def __init__(
        self,
        width: int,
        height: int,
        seed: Optional[int] = None,
    ) -> None:
        """
        Initialize the maze generator.

        Args:
            width:
                Maze width in cells.
            height:
                Maze height in cells.
            seed:
                Optional random seed for reproducible mazes.
        """

        self.width = width
        self.height = height

        self._locked: Set[Tuple[int, int]] = set()
        self._skip_42: bool = False

        if seed is not None:
            random.seed(seed)

        self.grid: List[List[Cell]] = self._create_grid()

    @property
    def skip_42(self) -> bool:
        """True if the maze is too small to display the '42' pattern."""
        return self._skip_42

    def _create_grid(self) -> List[List[Cell]]:
        """
        Create a fully walled maze grid.

        Each cell starts with all four walls enabled:
            - North
            - East
            - South
            - West

        Returns:
            A 2D grid of maze cells.
        """

        return [
            [
                {
                    "N": True,
                    "E": True,
                    "S": True,
                    "W": True,
                    "mark": "",
                }
                for _ in range(self.width)
            ]
            for _ in range(self.height)
        ]

    def remove_wall(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
    ) -> None:
        """
        Remove the wall between two adjacent cells.

        Args:
            x1: X-coordinate of the first cell.
            y1: Y-coordinate of the first cell.
            x2: X-coordinate of the second cell.
            y2: Y-coordinate of the second cell.
        """

        dx = x2 - x1
        dy = y2 - y1

        if dx == 1:
            self.grid[y1][x1]["E"] = False
            self.grid[y2][x2]["W"] = False

        elif dx == -1:
            self.grid[y1][x1]["W"] = False
            self.grid[y2][x2]["E"] = False

        elif dy == 1:
            self.grid[y1][x1]["S"] = False
            self.grid[y2][x2]["N"] = False

        elif dy == -1:
            self.grid[y1][x1]["N"] = False
            self.grid[y2][x2]["S"] = False

    def get_neighbors(
        self,
        x: int,
        y: int,
    ) -> List[Tuple[int, int]]:
        """
        Return all valid neighboring cells.

        Args:
            x: Current cell X-coordinate.
            y: Current cell Y-coordinate.

        Returns:
            List of valid neighboring coordinates.
        """

        neighbors: List[Tuple[int, int]] = []

        if x > 0:
            neighbors.append((x - 1, y))

        if x < self.width - 1:
            neighbors.append((x + 1, y))

        if y > 0:
            neighbors.append((x, y - 1))

        if y < self.height - 1:
            neighbors.append((x, y + 1))

        return neighbors

    def reserve_42(self) -> None:
        """
        Reserve cells required for the "42" pattern.

        The reserved cells are protected during maze generation
        so the pattern can later be stamped into the maze.
        """

        scale = get_scale(self.width, self.height)

        if scale == 0:
            self._locked = set()
            self._skip_42 = True
            return

        self._skip_42 = False

        pattern = scale_pattern(PATTERN, scale)

        ph = len(pattern)
        pw = len(pattern[0])

        ox = (self.width - pw) // 2
        oy = (self.height - ph) // 2

        locked: Set[Tuple[int, int]] = set()

        for dy, row in enumerate(pattern):
            for dx, val in enumerate(row):

                if val != 1:
                    continue

                cx = ox + dx
                cy = oy + dy

                if 0 <= cx < self.width and 0 <= cy < self.height:
                    locked.add((cx, cy))

        self._locked = locked

    def generate(
        self,
        sx: int = 0,
        sy: int = 0,
    ) -> None:
        """
        Generate a perfect maze using iterative DFS.

        Args:
            sx: Starting X-coordinate.
            sy: Starting Y-coordinate.
        """

        locked = self._locked

        visited: Set[Tuple[int, int]] = {(sx, sy)}
        stack: List[Tuple[int, int]] = [(sx, sy)]

        while stack:

            x, y = stack[-1]

            neighbors = self.get_neighbors(x, y)
            random.shuffle(neighbors)

            moved = False

            for nx, ny in neighbors:

                if (nx, ny) in visited:
                    continue

                if (nx, ny) in locked:
                    continue

                self.remove_wall(x, y, nx, ny)

                visited.add((nx, ny))
                stack.append((nx, ny))

                moved = True
                break

            if not moved:
                stack.pop()

    def add_loops(self, extra_breaks: int) -> None:
        """
        Add a fixed number of random extra wall removals to create
        an imperfect maze with loops.

        Args:
            extra_breaks:
                Number of additional walls to remove.
        """

        attempts = 0
        removed = 0
        max_attempts = extra_breaks * 10

        while removed < extra_breaks and attempts < max_attempts:
            attempts += 1

            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)

            neighbors = self.get_neighbors(x, y)

            if not neighbors:
                continue

            nx, ny = random.choice(neighbors)

            if (nx, ny) in self._locked or (x, y) in self._locked:
                continue

            self.remove_wall(x, y, nx, ny)
            removed += 1

    def solve(
        self,
        start: Tuple[int, int],
        end: Tuple[int, int],
    ) -> List[str]:
        """
        Solve the maze using BFS shortest-path search.

        Args:
            start: Starting cell coordinates.
            end: Destination cell coordinates.

        Returns:
            A list of movement directions (N, E, S, W).
            Returns an empty list if no path exists.
        """

        q: deque[Tuple[int, int]] = deque([start])

        visited: Set[Tuple[int, int]] = {start}

        parent: Dict[
            Tuple[int, int],
            Tuple[int, int],
        ] = {}

        while q:

            x, y = q.popleft()

            if (x, y) == end:
                break

            cell = self.grid[y][x]

            for d, (nx, ny) in [
                ("N", (x, y - 1)),
                ("E", (x + 1, y)),
                ("S", (x, y + 1)),
                ("W", (x - 1, y)),
            ]:

                if not (
                    0 <= nx < self.width
                    and 0 <= ny < self.height
                ):
                    continue

                if (nx, ny) in visited:
                    continue

                if cell[d]:
                    continue

                visited.add((nx, ny))

                parent[(nx, ny)] = (x, y)

                q.append((nx, ny))

        if start == end:
            return []

        if end not in parent:
            return []

        path: List[str] = []

        cur = end

        while cur != start:

            prev = parent[cur]

            dx = cur[0] - prev[0]
            dy = cur[1] - prev[1]

            if dx == 1:
                path.append("E")

            elif dx == -1:
                path.append("W")

            elif dy == 1:
                path.append("S")

            elif dy == -1:
                path.append("N")

            cur = prev

        return path[::-1]

    def build(
        self,
        entry: Tuple[int, int],
        exit: Tuple[int, int],
        perfect: bool = True,
    ) -> List[str]:
        """
        Execute the full maze pipeline.

        Pipeline steps:
            1. Reserve "42" cells
            2. Generate the maze
            3. Optionally add loops (if not perfect)
            4. Draw the "42" pattern
            5. Solve the maze

        Args:
            entry: Maze entry coordinates.
            exit: Maze exit coordinates.
            perfect:
                If True, generate a perfect maze.
                If False, add loops for multiple paths.

        Returns:
            Shortest path directions from entry to exit.
        """

        self.reserve_42()
        self.generate()

        if not perfect:
            extra_breaks = max(1, (self.width * self.height) // 20)
            self.add_loops(extra_breaks)

        draw_42(self.grid)

        return self.solve(entry, exit)

    def to_hex(self) -> List[str]:
        """
        Convert the maze into hexadecimal wall encoding.

        Wall bit representation:
            N = 1
            E = 2
            S = 4
            W = 8

        Returns:
            List of hexadecimal strings representing maze rows.
        """

        rows: List[str] = []

        for row in self.grid:

            encoded = ""

            for cell in row:

                nibble = (
                    (1 if cell["N"] else 0)
                    | (1 if cell["E"] else 0) << 1
                    | (1 if cell["S"] else 0) << 2
                    | (1 if cell["W"] else 0) << 3
                )

                encoded += format(nibble, "x")

            rows.append(encoded)

        return rows
