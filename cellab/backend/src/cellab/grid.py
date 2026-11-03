"""Lumea: o matrice NumPy de numere întregi.

Fiecare celulă conține indicele stării ei în lista `states` a automatului
(pentru ["DEAD", "ALIVE"]: 0 = DEAD, 1 = ALIVE). Automatele `table` folosesc
o matrice cu o singură dimensiune (un rând).

În fișiere și în terminal, grila se scrie ca text, câte un caracter pe celulă:
'.' = starea 0, '#' = starea 1, '*' = starea 2 etc.
"""

from __future__ import annotations

import numpy as np

Grid = np.ndarray

SYMBOLS = ".#*+@%&o"


def from_rows(rows: list[str] | str) -> Grid:
    """Text -> grilă. Un singur șir = grilă 1D; o listă de șiruri = grilă 2D."""
    index = {ch: i for i, ch in enumerate(SYMBOLS)}
    lines = [rows] if isinstance(rows, str) else rows
    if len({len(r) for r in lines}) != 1:
        raise ValueError("toate rândurile trebuie să aibă aceeași lungime")
    unknown = {ch for r in lines for ch in r} - set(SYMBOLS)
    if unknown:
        raise ValueError(f"simboluri necunoscute în grilă: {sorted(unknown)}")
    grid = np.array([[index[ch] for ch in r] for r in lines], dtype=np.int32)
    return grid[0] if isinstance(rows, str) else grid


def to_rows(grid: Grid) -> list[str] | str:
    """Grilă -> text (inversul lui from_rows)."""
    if grid.ndim == 1:
        return "".join(SYMBOLS[v] for v in grid)
    return ["".join(SYMBOLS[v] for v in row) for row in grid]
