"""Lumea: o matrice NumPy.

Pentru automatele cu stări (rule, table, agents), fiecare celulă conține indicele
stării ei în lista `states` a automatului (pentru ["DEAD", "ALIVE"]: 0 = DEAD,
1 = ALIVE). Automatele `table` folosesc o matrice cu o singură dimensiune (un rând).
Pentru câmpurile numerice (field), celula conține chiar numărul.

În fișiere și în terminal, grila se scrie ca text:
- stări: câte un caracter pe celulă, '.' = starea 0, '#' = starea 1, '*' = starea 2 etc.
  (sau simbolurile alese de automat, câmpul "symbols");
- numere: separate prin spații, ex. "0 1 2".
"""

from __future__ import annotations

import numpy as np

Grid = np.ndarray

SYMBOLS = ".#*+@%&o"


def from_rows(rows: list[str] | str, symbols: str = SYMBOLS) -> Grid:
    """Text -> grilă. Un singur șir = grilă 1D; o listă de șiruri = grilă 2D."""
    index = {ch: i for i, ch in enumerate(symbols)}
    lines = [rows] if isinstance(rows, str) else rows
    if not lines or len({len(r) for r in lines}) != 1 or not lines[0]:
        raise ValueError("grila trebuie să aibă rânduri nevide, toate de aceeași lungime")
    unknown = {ch for r in lines for ch in r} - set(symbols)
    if unknown:
        raise ValueError(f"simboluri necunoscute în grilă: {sorted(unknown)}")
    grid = np.array([[index[ch] for ch in r] for r in lines], dtype=np.int32)
    return grid[0] if isinstance(rows, str) else grid


def to_rows(grid: Grid, symbols: str = SYMBOLS) -> list[str] | str:
    """Grilă -> text (inversul lui from_rows)."""
    if grid.ndim == 1:
        return "".join(symbols[v] for v in grid)
    return ["".join(symbols[v] for v in row) for row in grid]


# --------------------------------------------------------------------------- #
# Grile de numere (câmpuri numerice)
# --------------------------------------------------------------------------- #
def from_numbers(rows: list[str] | str, integer: bool) -> Grid:
    """["0 1 2", "2 8 1"] -> matrice de numere (întregi sau reale)."""
    lines = [rows] if isinstance(rows, str) else rows
    try:
        values = [[float(v) for v in r.split()] for r in lines]
    except ValueError as e:
        raise ValueError(f"grila de numere conține ceva ce nu e număr: {e}") from None
    if not values or len({len(r) for r in values}) != 1 or not values[0]:
        raise ValueError("grila trebuie să aibă rânduri nevide, toate de aceeași lungime")
    grid = np.array(values, dtype=np.float64)
    if integer:
        if not np.all(grid == np.round(grid)):
            raise ValueError("automatul cere numere întregi")
        grid = grid.astype(np.int64)
    return grid[0] if isinstance(rows, str) else grid


def _number(v: float) -> str:
    """Cel mai scurt text din care numărul se poate reciti exact."""
    v = v.item() if hasattr(v, "item") else v
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return repr(v)


def to_numbers(grid: Grid, align: bool = False) -> list[str] | str:
    """Matrice de numere -> text. `align` aliniază coloanele (pentru afișare)."""
    cells = [[_number(v) for v in row] for row in np.atleast_2d(grid)]
    width = max(len(c) for row in cells for c in row) if align else 0
    lines = [" ".join(c.rjust(width) for c in row) for row in cells]
    return lines[0] if grid.ndim == 1 else lines
