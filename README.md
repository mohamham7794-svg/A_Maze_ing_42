*This project has been created as part of the 42 curriculum by mohhammo and krajbans.*

# A-Maze-ing

---

## Description

**A-Maze-ing** is a terminal-based maze generator and solver written in Python 3.10+.

- Generates perfect mazes (exactly one path between any two cells) using the **DFS recursive backtracker** algorithm.
- Solves mazes with **BFS** to guarantee the shortest path.
- Stamps a visible **"42" pattern** of fully-closed cells into the center of the maze.
- Validates that no 3×3 fully-open area exists in the generated maze.
- Saves the maze to a file in hexadecimal wall-encoding format.
- Provides an interactive terminal UI to regenerate, toggle the path, and change wall colours.

---

## Instructions

### Requirements

- Python **3.10** or later
- `flake8`, `mypy`, `build` (installed via `make install`)

### Quick start

```bash
git clone <repo-url>
cd a-maze-ing
make install
make run            # runs: python3 a_maze_ing.py config.txt
```

### Interactive controls

| Key | Action |
|-----|--------|
| `n` | Generate a new maze (new random seed) |
| `r` | Regenerate with the same seed |
| `p` | Toggle shortest-path display |
| `c` | Change wall colour (white / green / red / blue / yellow / magenta / purple / cyan) |
| `m` | Change "42" pattern colour (white / green / red / blue / yellow / magenta / purple / cyan) |
| `q` | Quit and save output file |

### Configuration file

The program reads a plain-text `config.txt` file.  One `KEY=VALUE` pair per line; lines starting with `#` are comments.

| Key | Required | Description | Example |
|-----|----------|-------------|---------|
| `WIDTH` | ✅ | Maze width in cells | `WIDTH=20` |
| `HEIGHT` | ✅ | Maze height in cells | `HEIGHT=15` |
| `ENTRY` | ✅ | Entry coordinates `x,y` | `ENTRY=0,0` |
| `EXIT` | ✅ | Exit coordinates `x,y` | `EXIT=19,14` |
| `OUTPUT_FILE` | ✅ | Output filename | `OUTPUT_FILE=output_maze.txt` |
| `PERFECT` | ✅ | Perfect maze? (`True`/`False`) | `PERFECT=True` |
| `SEED` | ❌ | Fixed seed (omit for random) | `SEED=42` |

### Output file format

```
<hex row 0>
<hex row 1>
...
<hex row H-1>

<entry_x>,<entry_y>
<exit_x>,<exit_y>
<path: NSEW characters>
```

Each character in the hex rows encodes one cell's walls as a 4-bit value:

| Bit | Wall |
|-----|------|
| 0 (LSB) | North |
| 1 | East |
| 2 | South |
| 3 | West |

`1` = wall closed, `0` = wall open.

---

## Algorithm

**DFS recursive backtracker** (iterative, stack-based).

Starting from cell (0,0), the algorithm shuffles available neighbours and carves passages until every reachable cell has been visited.  Because only unvisited cells are carved into, the result is always a spanning tree — a *perfect maze* with exactly one path between any two points.

### Why DFS?

- Produces **long, winding corridors** that look natural and feel challenging.
- Simple to implement iteratively, avoiding Python's recursion limit on large grids.
- Deterministic when seeded — same seed → same maze every time.
- Naturally compatible with the "42" pattern reservation: locked cells are simply excluded from the DFS frontier.

---

## Reusable module (`mazegen`)

The `mazegen` package lives in the `mazegen/` directory and can be installed independently via `pip`.

### Installation

```bash
make build 
pip install dist/mazegen-1.0.0-py3-none-any.whl
```

### Usage example

```python
from mazegen import MazeGenerator

# Instantiate maze
mg = MazeGenerator(width=20, height=15, seed=42)

# Build maze + solve
path = mg.build(entry=(0, 0), exit=(19, 14))

# ONLY HEX OUTPUT (what you want)
for row in mg.to_hex():
    print(row)
```

### Custom parameters

```python
# No seed → random maze
mg = MazeGenerator(30, 20)
mg.generate()
path = mg.solve((0, 0), (29, 19))

# Fixed seed → reproducible
mg2 = MazeGenerator(10, 10, seed=1337)
mg2.build((0, 0), (9, 9))
```

### Create a mini maze game

```
import os
from typing import List, Set, Tuple

from mazegen import MazeGenerator


class MazeCLI:
    """Interactive terminal CLI for the maze generator."""

    def __init__(self) -> None:
        """Initialize the CLI.

        - defines maze size
        - sets start/end positions
        - creates MazeGenerator instance
        - builds initial maze and solves it
        - enables path display toggle
        """
        self.width: int = 20
        self.height: int = 15
        self.start: Tuple[int, int] = (0, 0)
        self.end: Tuple[int, int] = (19, 14)

        self.mg = MazeGenerator(self.width, self.height, seed=42)
        self.path: List[str] = self.mg.build(self.start, self.end)
        self.show_path: bool = True

    # ---------------- PATH ----------------

    def path_to_set(self, path: List[str]) -> Set[Tuple[int, int]]:
        """Convert BFS path (N/E/S/W moves) into a set of (x, y) coordinates.

        This allows fast lookup when rendering the path inside the maze.

        Args:
            path: List of direction characters from BFS solver.

        Returns:
            Set of (x, y) coordinates that the path passes through.
        """
        x, y = self.start
        cells: Set[Tuple[int, int]] = {(x, y)}

        for move in path:
            if move == "N":
                y -= 1
            elif move == "S":
                y += 1
            elif move == "E":
                x += 1
            elif move == "W":
                x -= 1
            cells.add((x, y))

        return cells

    # ---------------- DISPLAY ----------------

    def draw(self) -> None:
        """Render the maze in terminal.

        Order of priority:
        1. Start (S)
        2. End (E)
        3. Path (*)
        4. 42 pattern marks (2 / 4)
        5. Empty space

        Also renders walls using grid structure.
        """
        os.system("cls" if os.name == "nt" else "clear")

        print("[n] new maze | [p] toggle path | [q] quit\n")

        path_cells = self.path_to_set(self.path) if self.path else set()
        grid = self.mg.grid

        print("+" + "---+" * self.width)

        for row_y in range(self.height):
            top = "|"
            bot = "+"

            for col_x in range(self.width):
                cell = grid[row_y][col_x]

                if (col_x, row_y) == self.start:
                    c = "S"
                elif (col_x, row_y) == self.end:
                    c = "E"
                elif self.show_path and (col_x, row_y) in path_cells:
                    c = "*"
                elif cell.get("mark") in ("2", "4"):
                    c = str(cell["mark"])
                else:
                    c = " "

                top += f" {c} "
                top += "|" if cell["E"] else " "
                bot += "---+" if cell["S"] else "   +"

            print(top)
            print(bot)

    # ---------------- ACTIONS ----------------

    def new_maze(self) -> None:
        """Generate a completely new maze.

        - resets generator
        - rebuilds maze
        - recalculates path
        """
        self.mg = MazeGenerator(self.width, self.height)
        self.path = self.mg.build(self.start, self.end)

    # ---------------- MAIN LOOP ----------------

    def run(self) -> None:
        """Run the main interactive loop.

        - redraw maze every iteration
        - listen for user input
        - execute commands:
            n → new maze
            p → toggle path
            q → quit
        """
        while True:
            self.draw()

            cmd = input("> ").strip().lower()

            if cmd == "q":
                break
            elif cmd == "n":
                self.new_maze()
            elif cmd == "p":
                self.show_path = not self.show_path


def run_cli() -> None:
    """Entry function for CLI execution.

    Creates MazeCLI and starts interactive loop.
    """
    MazeCLI().run()


if __name__ == "__main__":
    run_cli()
```
## The Output in Terminal ...

```
[n] new maze | [p] toggle path | [q] quit

+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+
| S   *   * |       |     *   *   *   * |         *   * | *   * | *   * |       |
+---+---+   +   +   +   +   +---+---+   +   +---+   +   +   +   +   +   +   +   +
| *   *   * |   |       | *   * |     * |   | *   * | * | * | *   * | * |   |   |
+   +---+---+---+---+---+   +   +---+   +---+   +---+   +   +---+---+   +   +   +
| * | *   *   *   *   * |   | *   * | *   *   * |     *   * | *   * | * |   |   |
+   +   +---+---+---+   +   +---+   +---+---+---+---+---+---+   +   +   +   +   +
| * | * |       | 4 | * |       | *   * | 2 | 2 | 2 | 2 | 2 | * | *   * |   |   |
+   +   +   +   +---+   +---+   +---+   +---+---+---+---+---+   +---+---+   +   +
| *   * |   |   | 4 | *   * |       | *   *   *         | 2 | * |       |   |   |
+---+---+   +---+---+---+   +---+---+---+   +   +---+---+---+   +   +   +   +   +
|       |       | 4 |   | *   *   *   * |   | *   *   * | 2 | * |   |       |   |
+   +   +---+   +---+   +---+---+---+   +---+---+---+   +---+   +   +---+---+   +
|   |           | 4 |                 *   *   *   *   * | 2 | * |       |   |   |
+   +---+---+---+---+---+---+---+---+---+---+---+---+---+---+   +---+   +   +   +
|   |           | 4 | 4 | 4 | 4 | 4 |   | 2 | 2 | 2 | 2 | 2 | * |   |       |   |
+   +   +---+   +---+---+---+---+---+   +---+---+---+---+---+   +   +   +---+   +
|   |   |   |                   | 4 |   | 2 |           | *   * |   |   |       |
+   +   +   +   +---+---+---+   +---+   +---+   +---+---+   +---+   +   +   +---+
|   |       |   |       |       | 4 |   | 2 |   | *   *   * |       |   |       |
+   +---+   +   +   +   +   +---+---+   +---+   +   +---+---+---+   +   +---+   +
|           |   |   |   |   |   | 4 |   | 2 |     *   *   *   * |       | *   * |
+   +---+---+   +   +   +   +   +---+   +---+---+---+---+---+   +---+---+   +   +
|           |   |   |   |   |   | 4 |   | 2 | 2 | 2 | 2 | 2 | * | *   *   * | * |
+---+---+---+   +   +---+   +   +---+   +---+---+---+---+---+   +   +---+---+   +
|               |                   |               | *   *   * | *   * | *   * |
+   +   +---+---+   +---+---+---+   +   +---+   +---+   +---+---+---+   +   +---+
|   |   |       |       |       |       |       | *   * |     *   *   * | *   * |
+   +---+   +   +---+---+   +   +---+---+---+---+   +---+---+   +---+---+---+   +
|           |               |                     *   *   *   * |             E |
+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+---+
> q
```

### What is reusable

| Component | Location | Description |
|-----------|----------|-------------|
| `MazeGenerator` | `mazegen/generator.py` | Full generation, solving, hex export, ASCII display |
| `draw_42` | `mazegen/pattern42.py` | Stamps the "42" pattern onto any grid |
| `MazeGenerator.grid` | attribute | Raw `List[List[Cell]]` structure |
| `MazeGenerator.to_hex()` | method | Hex-encoded rows for file output |
| `MazeGenerator.solve()` | method | BFS shortest-path solver |

---

## Team & Project Management

### Roles

| Member       | Role                                                    |
|--------------|---------------------------------------------------------|
| `<mohhammo>`    | Architecture design, maze generation engine, solver implementation (BFS), output format (hex export), core execution pipeline, UI rendering, testing & debugging   |
| `<krajbans>`    | Documentation, packaging system, configuration parser, validation tools, pattern system integration  |

**Planning (mohhammo):**

* Maze generation strategy (DFS backtracking)
* Data structure for grid and walls
* Output format specification (hex encoding + path export)
* Terminal-based visualization system
* Modular separation of concerns (generator / UI / parser)

**Executing (mohhammo):**

* Main maze generation engine (MazeGenerator)
* DFS-based maze carving algorithm
* BFS shortest-path solver
* ASCII terminal rendering system
* Interactive UI (controls, toggles, color system)
* Integration of full pipeline (build → generate → solve → display)
* Testing and debugging edge cases (size scaling, pattern conflicts)
* Configuration file parser (parser.py)

**Planning (krajbans):**
Focused on splitting the project into modular components:

* Separating generation, validation, and UI layers
* Designing reusable package structure (mazegen)
* Ensuring compliance with project subject requirements
* Planning configuration-driven execution via config.txt


**Executing (krajbans):**

* Python package setup (pip install mazegen)
* Maze validation tools (open_area.py)
* Integration of the “42 pattern” system
* Build configuration (pyproject.toml)
* Documentation (README + usage instructions) + Makefile
* Code quality enforcement (flake8 / mypy support)

### Timing

We planned one week of work, split into:
1. Core data structures and DFS generation
2. BFS solver and output format
3. Interactive terminal UI + colour support
4. Package restructure (`mazegen`) + README

The "42" pattern integration took longer than expected because locking cells *before* DFS (rather than stamping after) was needed to preserve maze validity.

### What worked well

- Iterative DFS cleanly avoids Python's recursion limit on large grids.
- The `MazeGenerator.build()` pipeline made the main script very concise.
- Type hints + mypy caught several bugs early (e.g., `cell.get()` vs `cell[]`).

### What could be improved

- Add a Prim's or Wilson's algorithm option for different maze textures.
- Animated generation step-by-step in the terminal.
- A proper graphical window (MLX / pygame) instead of ASCII art.


### Tools used

- **Python 3.12**, **flake8**, **mypy**, **build**

---

## Resources

- [Maze generation algorithms — Wikipedia](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Buckblog — Maze algorithms](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap)
- [Python `typing` module docs](https://docs.python.org/3/library/typing.html)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [mypy documentation](https://mypy.readthedocs.io/)
- **AI usage**: assisted with docstring templates, the locking strategy for the "42" pattern, and brainstorming the iterative DFS approach.  All generated suggestions were reviewed and tested by the team.