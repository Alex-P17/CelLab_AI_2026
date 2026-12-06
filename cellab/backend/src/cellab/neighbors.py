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

# Direcțiile ca (rând, coloană): N = un rând mai sus.
VECTORS_2D = {
    "N": (-1, 0), "NE": (-1, 1), "E": (0, 1), "SE": (1, 1),
    "S": (1, 0), "SW": (1, -1), "W": (0, -1), "NW": (-1, -1),
}  # fmt: skip
VECTORS_1D = {"E": (1,), "W": (-1,)}  # într-un rând: E = spre dreapta

DIRECTIONS = {
    Neighborhood.MOORE: ["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
    Neighborhood.VON_NEUMANN: ["N", "E", "S", "W"],
}
OFFSETS = {n: [VECTORS_2D[d] for d in dirs] for n, dirs in DIRECTIONS.items()}


def pad(grid: Grid, boundary: Boundary) -> Grid:
    """Adaugă un strat de celule în jurul grilei.

    wrap  -> în afara marginii e celula de pe marginea opusă
    fixed -> în afara grilei e starea 0 (la câmpuri: valoarea 0)
    """
    if boundary == Boundary.WRAP:
        return np.pad(grid, 1, mode="wrap")
    return np.pad(grid, 1, mode="constant", constant_values=0)


def shifted(grid: Grid, boundary: Boundary) -> dict[str, Grid]:
    """Pentru fiecare direcție (N, NE, ...): grila valorilor vecinului din acea direcție."""
    padded = pad(grid, boundary)
    rows, cols = grid.shape
    return {
        d: padded[1 + dr : 1 + dr + rows, 1 + dc : 1 + dc + cols]
        for d, (dr, dc) in VECTORS_2D.items()
    }


def count_neighbors(grid: Grid, state: int, neighborhood: Neighborhood, boundary: Boundary) -> Grid:
    """Pentru fiecare celulă: câți vecini are în starea `state`."""
    padded = pad(grid, boundary) == state
    rows, cols = grid.shape
    total = np.zeros(grid.shape, dtype=np.int32)
    for dr, dc in OFFSETS[neighborhood]:
        total += padded[1 + dr : 1 + dr + rows, 1 + dc : 1 + dc + cols]
    return total
