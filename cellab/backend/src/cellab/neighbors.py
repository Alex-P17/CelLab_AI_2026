"""Vecinătăți și margini.

Ideea: „bordăm” grila cu un strat de celule pe fiecare parte (după regula de
margine), apoi, pentru fiecare direcție de vecin, luăm grila deplasată în acea
direcție. Pe poziția fiecărei celule ajunge vecinul ei. Totul se face pe
matrici întregi (NumPy), fără bucle pe celule.
"""

from __future__ import annotations

import numpy as np

from cellab.grid import Grid
from cellab.spec import Boundary, Neighborhood

OFFSETS = {
    Neighborhood.MOORE: [
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1),           (0, 1),
        (1, -1),  (1, 0),  (1, 1),
    ],
    Neighborhood.VON_NEUMANN: [
        (-1, 0),
        (0, -1), (0, 1),
        (1, 0),
    ],
}  # fmt: skip


def pad(grid: Grid, boundary: Boundary) -> Grid:
    """Adaugă un strat de celule în jurul grilei.

    wrap  -> în afara marginii e celula de pe marginea opusă
    fixed -> în afara grilei e starea 0
    """
    if boundary == Boundary.WRAP:
        return np.pad(grid, 1, mode="wrap")
    return np.pad(grid, 1, mode="constant", constant_values=0)


def count_neighbors(grid: Grid, state: int, neighborhood: Neighborhood, boundary: Boundary) -> Grid:
    """Pentru fiecare celulă: câți vecini are în starea `state`."""
    padded = pad(grid, boundary) == state
    rows, cols = grid.shape
    total = np.zeros(grid.shape, dtype=np.int32)
    for dr, dc in OFFSETS[neighborhood]:
        total += padded[1 + dr : 1 + dr + rows, 1 + dc : 1 + dc + cols]
    return total
