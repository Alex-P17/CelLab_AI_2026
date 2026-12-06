"""Aplicarea regulilor: generația curentă -> generația următoare.

Câte o funcție pentru fiecare automat general. Restul aplicației apelează doar
`step(world, automaton, rng)`, care alege funcția potrivită după `automaton.kind`.

La "rule", "table" și "field" toate celulele se actualizează SIMULTAN: regulile
se verifică pe generația curentă, iar rezultatul se scrie într-o grilă nouă.
La "agents", agenții acționează pe rând (vezi agents.py). În toate cazurile,
lumea primită nu se modifică.

`rng` (generatorul de numere aleatoare) e folosit doar de regulile cu
probabilitate și de agenți; îl ține simularea, ca să poată fi salvat și reluat.
"""

from __future__ import annotations

import numpy as np

from cellab.agents import AgentWorld, act
from cellab.formula import as_number
from cellab.grid import Grid
from cellab.neighbors import DIRECTIONS, count_neighbors, pad, shifted
from cellab.spec import (
    AgentAutomaton,
    Automaton,
    Condition,
    FieldAutomaton,
    Operator,
    RuleAutomaton,
    TableAutomaton,
    field_formula,
)

World = Grid | AgentWorld


# --------------------------------------------------------------------------- #
# Reguli locale
# --------------------------------------------------------------------------- #
def _holds(counts: Grid, cond: Condition, count_of) -> Grid:
    """Masca celulelor (True / False) pentru care condiția e adevărată."""
    v = count_of([cond.value]) if isinstance(cond.value, str) else cond.value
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


def step_rule(grid: Grid, automaton: RuleAutomaton, rng: np.random.Generator | None = None) -> Grid:
    """Regulile se verifică în ordine; prima care se potrivește decide starea nouă.
    O celulă la care nu se potrivește nicio regulă își păstrează starea."""
    if grid.ndim != 2:
        raise ValueError("automatele 'rule' cer o grilă 2D")
    index = {name: i for i, name in enumerate(automaton.states)}

    # Numărăm vecinii o singură dată pentru fiecare stare de care e nevoie.
    cache: dict[str, Grid] = {}

    def count_of(states: list[str]) -> Grid:
        for s in states:
            if s not in cache:
                cache[s] = count_neighbors(
                    grid, index[s], automaton.neighborhood, automaton.boundary
                )
        return sum(cache[s] for s in states)

    new = grid.copy()
    decided = np.zeros(grid.shape, dtype=bool)
    for rule in automaton.rules:
        mask = (grid == index[rule.from_]) & ~decided
        for cond in rule.when:
            mask &= _holds(count_of(cond.states()), cond, count_of)
        if rule.probability is not None:
            rng = rng if rng is not None else np.random.default_rng()
            p = rule.probability
            if rule.per_neighbor is not None:  # p pentru fiecare vecin în aceste stări
                states = [rule.per_neighbor] if isinstance(rule.per_neighbor, str) else (
                    rule.per_neighbor)  # fmt: skip
                p = 1 - (1 - p) ** count_of(states)
            mask &= rng.random(grid.shape) < p
        new[mask] = index[rule.to]
        decided |= mask
    return new


# --------------------------------------------------------------------------- #
# Tabel 1D
# --------------------------------------------------------------------------- #
def step_table(
    grid: Grid, automaton: TableAutomaton, rng: np.random.Generator | None = None
) -> Grid:
    """Starea nouă = tabel[4 * stânga + 2 * centru + dreapta]."""
    if grid.ndim != 1:
        raise ValueError("automatele 'table' cer o grilă 1D")
    padded = pad(grid, automaton.boundary)
    left, center, right = padded[:-2], padded[1:-1], padded[2:]
    return np.array(automaton.lookup(), dtype=grid.dtype)[4 * left + 2 * center + right]


# --------------------------------------------------------------------------- #
# Câmpuri numerice
# --------------------------------------------------------------------------- #
def step_field(
    grid: Grid, automaton: FieldAutomaton, rng: np.random.Generator | None = None
) -> Grid:
    """Valoarea nouă = formula, calculată pentru toate celulele deodată."""
    if grid.ndim != 2:
        raise ValueError("automatele 'field' cer o grilă 2D")
    env = {"x": grid, **shifted(grid, automaton.boundary)}
    neighbors = [env[d] for d in DIRECTIONS[automaton.neighborhood]]
    env["sum"] = sum(neighbors)
    env["mean"] = env["sum"] / len(neighbors)

    value = np.broadcast_to(as_number(field_formula(automaton.formula).evaluate(env)), grid.shape)
    if automaton.values == "int":
        return np.rint(value).astype(np.int64)
    value = value.astype(np.float64)
    if automaton.decimals is not None:
        value = np.round(value, automaton.decimals)
    return value


# --------------------------------------------------------------------------- #
# Agenți
# --------------------------------------------------------------------------- #
def step_agents(
    world: AgentWorld, automaton: AgentAutomaton, rng: np.random.Generator | None = None
) -> AgentWorld:
    """Întâi celulele (cell_rules, ca la "rule"), apoi fiecare agent, pe rând."""
    if world.ndim not in (1, 2):
        raise ValueError("automatele 'agents' cer o grilă 1D sau 2D")
    rng = rng if rng is not None else np.random.default_rng()
    if automaton.cell_rules:
        world = AgentWorld(step_rule(world.cells, automaton.cell_automaton(), rng), world.agents)
    return act(world, automaton, rng)


# --------------------------------------------------------------------------- #
# Alegerea funcției după "kind"
# --------------------------------------------------------------------------- #
ENGINES = {
    "rule": step_rule,
    "table": step_table,
    "field": step_field,
    "agents": step_agents,
}


def step(world: World, automaton: Automaton, rng: np.random.Generator | None = None) -> World:
    """Generația următoare, pentru orice automat."""
    return ENGINES[automaton.kind](world, automaton, rng)
