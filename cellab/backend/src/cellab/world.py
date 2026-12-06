"""Lumea, pentru oricare automat: citire din text, afișare, salvare.

    rule / table  -> o grilă de indici de stare (np.ndarray)
    field         -> o grilă de numere (np.ndarray)
    agents        -> un AgentWorld (celule + agenți)

Restul aplicației (experiment, storage, cli) lucrează doar prin funcțiile de aici
și nu trebuie să știe cum arată lumea fiecărui automat general.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from cellab.agents import Agent, AgentWorld
from cellab.engines import World
from cellab.grid import SYMBOLS, from_numbers, from_rows, to_numbers, to_rows
from cellab.spec import AgentAutomaton, Automaton, FieldAutomaton

# Câte dimensiuni poate avea lumea fiecărui automat general.
DIMENSIONS = {"rule": (2,), "table": (1,), "field": (2,), "agents": (1, 2)}


def states_of(automaton: Automaton) -> list[str]:
    """Stările care se scriu cu simboluri (goală pentru câmpurile numerice)."""
    return [] if isinstance(automaton, FieldAutomaton) else automaton.states


def symbols_of(automaton: Automaton) -> str:
    return automaton.symbols or SYMBOLS[: len(states_of(automaton))]


def legend(automaton: Automaton) -> str:
    if isinstance(automaton, FieldAutomaton):
        return "numere"
    return ", ".join(f"'{c}' = {s}" for c, s in zip(symbols_of(automaton), automaton.states))


def check_dimensions(world: World, automaton: Automaton) -> None:
    allowed = DIMENSIONS[automaton.kind]
    if world.ndim not in allowed:
        expected = " sau ".join(f"{d}D" for d in allowed)
        raise ValueError(f"automatele '{automaton.kind}' cer o grilă {expected}")


# --------------------------------------------------------------------------- #
# Din text (starea inițială scrisă de mână)
# --------------------------------------------------------------------------- #
def parse(rows: list[str] | str, automaton: Automaton) -> World:
    if isinstance(automaton, FieldAutomaton):
        world = from_numbers(rows, integer=automaton.values == "int")
    else:
        symbols = symbols_of(automaton)
        lines = [rows] if isinstance(rows, str) else rows
        unknown = sorted({ch for r in lines for ch in r} - set(symbols))
        if unknown:
            raise ValueError(
                f"grila folosește o stare inexistentă (simbolurile {unknown}); "
                f"stări: {legend(automaton)}"
            )
        world = from_index_grid(from_rows(rows, symbols), automaton)
    check_dimensions(world, automaton)
    return world


def from_index_grid(grid: np.ndarray, automaton: Automaton) -> World:
    """Grilă de indici în `states` -> lumea automatului."""
    if isinstance(automaton, AgentAutomaton):
        return AgentWorld.from_view(grid, automaton)
    return grid


# --------------------------------------------------------------------------- #
# Afișare
# --------------------------------------------------------------------------- #
def render(world: World, automaton: Automaton) -> list[str] | str:
    """Lumea ca text, pentru terminal."""
    if isinstance(automaton, FieldAutomaton):
        return to_numbers(world, align=True)
    return to_rows(index_grid(world, automaton), symbols_of(automaton))


def index_grid(world: World, automaton: Automaton) -> np.ndarray:
    """Grila de indici în `states` (la agenți: agentul ascunde celula de sub el)."""
    if isinstance(world, AgentWorld):
        return world.view(automaton)
    return world


def population(world: World, automaton: Automaton) -> dict[str, int | float]:
    """Câte celule sunt în fiecare stare (la agenți: câți agenți de fiecare tip).
    La câmpurile numerice: suma valorilor."""
    if isinstance(automaton, FieldAutomaton):
        total = world.sum().item()
        return {"total": total if automaton.values == "int" else round(total, 6)}
    grid = index_grid(world, automaton)
    return {s: int((grid == i).sum()) for i, s in enumerate(automaton.states)}


# --------------------------------------------------------------------------- #
# Salvare / încărcare
# --------------------------------------------------------------------------- #
def encode(world: World, automaton: Automaton) -> Any:
    """Lumea ca valoare JSON, ușor de citit."""
    if isinstance(automaton, FieldAutomaton):
        return to_numbers(world)
    if isinstance(automaton, AgentAutomaton):
        return {
            "cells": to_rows(world.cells, symbols_of(automaton)),
            "agents": [{"species": a.species, "pos": list(a.pos), **a.attrs} for a in world.agents],
        }
    return to_rows(world, symbols_of(automaton))


def decode(data: Any, automaton: Automaton) -> World:
    """Inversul lui `encode`."""
    if isinstance(automaton, FieldAutomaton):
        world = from_numbers(data, integer=automaton.values == "int")
    elif isinstance(automaton, AgentAutomaton):
        cells = from_rows(data["cells"], symbols_of(automaton))
        if cells.max() >= len(automaton.cells):
            raise ValueError("fișier inconsistent: celulă într-o stare de agent")
        agents = []
        for item in data["agents"]:
            item = dict(item)
            species, pos = item.pop("species"), tuple(item.pop("pos"))
            if species not in automaton.agents:
                raise ValueError(f"fișier inconsistent: agent de tip necunoscut '{species}'")
            agents.append(Agent(species, pos, item))
        world = AgentWorld(cells, agents)
    else:
        world = from_rows(data, symbols_of(automaton))
    check_dimensions(world, automaton)
    return world
