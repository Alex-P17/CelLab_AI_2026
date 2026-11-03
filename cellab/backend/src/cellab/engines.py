"""Aplicarea regulilor: generația curentă -> generația următoare.

Câte o funcție pentru fiecare automat general. Restul aplicației apelează doar
`step(grid, automaton)`, care alege funcția potrivită după `automaton.kind`.

Toate celulele se actualizează SIMULTAN: regulile se verifică pe generația
curentă, iar rezultatul se scrie într-o grilă nouă (grila primită nu se modifică).
"""

from __future__ import annotations

import numpy as np

from cellab.grid import Grid
from cellab.neighbors import count_neighbors, pad
from cellab.spec import Automaton, Condition, Operator, RuleAutomaton, TableAutomaton


# --------------------------------------------------------------------------- #
# Reguli locale
# --------------------------------------------------------------------------- #
def _holds(counts: Grid, cond: Condition) -> Grid:
    """Masca celulelor (True / False) pentru care condiția e adevărată."""
    v = cond.value
    match cond.op:
        case Operator.EQ:
            return counts == v
        case Operator.NE:
            return counts != v
        case Operator.GT:
            return counts > v
        case Operator.GTE:
            return counts >= v
        case Operator.LT:
            return counts < v
        case Operator.LTE:
            return counts <= v
        case Operator.IN:
            return np.isin(counts, v)
        case Operator.NOT_IN:
            return ~np.isin(counts, v)


def step_rule(grid: Grid, automaton: RuleAutomaton) -> Grid:
    """Regulile se verifică în ordine; prima care se potrivește decide starea nouă.
    O celulă la care nu se potrivește nicio regulă își păstrează starea."""
    if grid.ndim != 2:
        raise ValueError("automatele 'rule' cer o grilă 2D")
    index = {name: i for i, name in enumerate(automaton.states)}

    # Numărăm vecinii o singură dată pentru fiecare stare folosită în condiții.
    counted = {c.count for r in automaton.rules for c in r.when}
    counts = {
        s: count_neighbors(grid, index[s], automaton.neighborhood, automaton.boundary)
        for s in counted
    }

    new = grid.copy()
    decided = np.zeros(grid.shape, dtype=bool)
    for rule in automaton.rules:
        mask = (grid == index[rule.from_]) & ~decided
        for cond in rule.when:
            mask &= _holds(counts[cond.count], cond)
        new[mask] = index[rule.to]
        decided |= mask
    return new


# --------------------------------------------------------------------------- #
# Tabel 1D
# --------------------------------------------------------------------------- #
def step_table(grid: Grid, automaton: TableAutomaton) -> Grid:
    """Starea nouă = tabel[4 * stânga + 2 * centru + dreapta]."""
    if grid.ndim != 1:
        raise ValueError("automatele 'table' cer o grilă 1D")
    padded = pad(grid, automaton.boundary)
    left, center, right = padded[:-2], padded[1:-1], padded[2:]
    return np.array(automaton.lookup(), dtype=grid.dtype)[4 * left + 2 * center + right]


# --------------------------------------------------------------------------- #
# Alegerea funcției după "kind"
# --------------------------------------------------------------------------- #
ENGINES = {
    "rule": step_rule,
    "table": step_table,
}


def step(grid: Grid, automaton: Automaton) -> Grid:
    """Generația următoare, pentru orice automat."""
    return ENGINES[automaton.kind](grid, automaton)
