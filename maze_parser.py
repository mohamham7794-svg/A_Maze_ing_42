"""
maze_parser.py - Configuration file parser for A-Maze-ing.
"""

import random
import sys
from typing import Dict, Tuple, TypedDict


class Config(TypedDict):
    """Typed structure for validated maze configuration."""

    width: int
    height: int
    entry: Tuple[int, int]
    exit: Tuple[int, int]
    output_file: str
    perfect: bool
    seed: int


def parse_config(file_path: str) -> Config:
    """
    Read and parse a KEY=VALUE configuration file.

    Lines starting with '#' are treated as comments and ignored.
    Empty lines are also skipped.

    Args:
        file_path: Path to the configuration file.

    Returns:
        A fully validated Config dictionary.

    Raises:
        SystemExit:
            If the file cannot be read or contains invalid data.
    """
    raw: Dict[str, str] = {}

    try:
        with open(file_path, "r", encoding="utf-8") as fh:

            for line_no, line in enumerate(fh, start=1):

                line = line.strip()

                # Ignore empty lines and comments
                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    sys.exit(
                        f"Error: invalid config line "
                        f"{line_no}: {line!r}"
                    )

                key, value = line.split("=", 1)

                key = key.strip().upper()
                value = value.strip()

                if not key:
                    sys.exit(
                        f"Error: empty key on line {line_no}."
                    )

                raw[key] = value

    except FileNotFoundError:
        sys.exit(
            f"Error: config file not found: {file_path!r}"
        )

    except OSError as exc:
        sys.exit(
            f"Error reading config file: {exc}"
        )

    return _validate(raw)


def _validate(raw: Dict[str, str]) -> Config:
    """
    Validate raw config data and convert it to typed values.

    Args:
        raw: Raw string key/value dictionary.

    Returns:
        Validated Config dictionary.

    Raises:
        SystemExit:
            If values are missing or invalid.
    """

    required_keys = {
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT",
    }

    missing = required_keys - set(raw)

    if missing:
        sys.exit(
            "Missing required config key(s): "
            + ", ".join(sorted(missing))
        )

    # ---------- WIDTH / HEIGHT ----------

    try:
        width = int(raw["WIDTH"])
        height = int(raw["HEIGHT"])

    except ValueError:
        sys.exit(
            "Error: WIDTH and HEIGHT must be integers."
        )

    if width <= 0 or height <= 0:
        sys.exit(
            "Error: WIDTH and HEIGHT must be positive."
        )

    # ---------- ENTRY / EXIT ----------

    entry = _parse_coords(raw["ENTRY"])
    exit_ = _parse_coords(raw["EXIT"])

    if not _in_bounds(entry, width, height):
        sys.exit(
            "Error: ENTRY coordinates are outside maze bounds."
        )

    if not _in_bounds(exit_, width, height):
        sys.exit(
            "Error: EXIT coordinates are outside maze bounds."
        )

    if entry == exit_:
        sys.exit(
            "Error: ENTRY and EXIT must be different."
        )

    # ---------- OUTPUT FILE ----------

    output_file = raw["OUTPUT_FILE"].strip()

    if not output_file:
        sys.exit(
            "Error: OUTPUT_FILE cannot be empty."
        )

    # ---------- PERFECT ----------

    perfect_raw = raw["PERFECT"].strip()

    if perfect_raw not in ("True", "False"):
        sys.exit(
            "Error: PERFECT must be exactly "
            "'True' or 'False'."
        )

    perfect = perfect_raw == "True"

    # ---------- SEED ----------

    seed_raw = raw.get("SEED", "").strip()

    if seed_raw:

        try:
            seed = int(seed_raw)

        except ValueError:
            sys.exit(
                "Error: SEED must be an integer."
            )

    else:
        seed = random.randint(0, 999_999)

    return {
        "width": width,
        "height": height,
        "entry": entry,
        "exit": exit_,
        "output_file": output_file,
        "perfect": perfect,
        "seed": seed,
    }


def _parse_coords(value: str) -> Tuple[int, int]:
    """
    Convert 'x,y' string into coordinate tuple.

    Args:
        value: Coordinate string.

    Returns:
        Tuple of integers (x, y).

    Raises:
        SystemExit:
            If format is invalid.
    """

    try:
        x_s, y_s = value.split(",")

        x = int(x_s.strip())
        y = int(y_s.strip())

        return (x, y)

    except ValueError:
        sys.exit(
            f"Error: invalid coordinate format {value!r}. "
            "Expected 'x,y'."
        )


def _in_bounds(
    coord: Tuple[int, int],
    width: int,
    height: int,
) -> bool:
    """
    Return True if coordinate is inside maze bounds.

    Args:
        coord: (x, y) tuple.
        width: Maze width.
        height: Maze height.

    Returns:
        True if inside bounds, else False.
    """

    x, y = coord

    return (
        0 <= x < width
        and 0 <= y < height
    )
