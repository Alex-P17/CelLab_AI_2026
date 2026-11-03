"""Parametrii unui experiment și rularea lui.

Automatul spune CUM evoluează lumea; experimentul spune DE UNDE pornește,
CÂTE generații se simulează și DACĂ se păstrează generațiile intermediare.

Exemplu (experiments/glider.json):
{
  "automaton": "game_of_life",
  "generations": 8,
  "store_intermediate": true,
  "initial": {"type": "manual", "rows": [".#...", "..#..", "###..", ".....", "....."]}
}
"""

from __future__ import annotations

import json
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

import numpy as np
from pydantic import Field, model_validator

from cellab.engines import step
from cellab.grid import Grid, from_rows
from cellab.spec import Automaton, Strict, load_automaton

EXPERIMENTS_DIR = Path(__file__).resolve().parents[2] / "experiments"


# --------------------------------------------------------------------------- #
# Parametri
# --------------------------------------------------------------------------- #
class ManualInit(Strict):
    """Starea inițială scrisă explicit: '.' = starea 0, '#' = 1, '*' = 2 ..."""

    type: Literal["manual"]
    rows: list[str] | str


class RandomInit(Strict):
    """Starea inițială generată aleator. `weights` = probabilitatea fiecărei stări;
    ce rămâne până la 1 revine primei stări (ex. DEAD)."""

    type: Literal["random"]
    weights: dict[str, float]

    @model_validator(mode="after")
    def _check(self) -> RandomInit:
        if any(not 0 <= p <= 1 for p in self.weights.values()):
            raise ValueError("probabilitățile trebuie să fie între 0 și 1")
        if sum(self.weights.values()) > 1 + 1e-9:
            raise ValueError("suma probabilităților depășește 1")
        return self


class Experiment(Strict):
    automaton: str = Field(description="numele fișierului din automata/, fără .json")
    generations: int = Field(ge=0)
    store_intermediate: bool = True
    initial: Annotated[ManualInit | RandomInit, Field(discriminator="type")]
    shape: list[int] | None = Field(
        default=None, description="[lungime] sau [rânduri, coloane]; doar pentru 'random'"
    )
    seed: int | None = Field(
        default=None, description="pentru 'random'; dacă lipsește, se alege unul și se salvează"
    )

    @model_validator(mode="after")
    def _check(self) -> Experiment:
        if isinstance(self.initial, RandomInit):
            if not self.shape or not 1 <= len(self.shape) <= 2 or min(self.shape) < 1:
                raise ValueError("'random' cere 'shape': [lungime] sau [rânduri, coloane]")
        elif self.shape is not None or self.seed is not None:
            raise ValueError("'shape' și 'seed' se folosesc doar cu 'random'")
        return self


def load_experiment(name_or_path: str | Path) -> Experiment:
    """Încarcă un experiment: o cale către JSON sau un nume din experiments/."""
    path = Path(name_or_path)
    if not path.is_file():
        path = EXPERIMENTS_DIR / Path(name_or_path).with_suffix(".json").name
    if not path.is_file():
        raise ValueError(f"experimentul '{name_or_path}' nu există")
    return Experiment.model_validate(json.loads(path.read_text(encoding="utf-8")))


# --------------------------------------------------------------------------- #
# Starea inițială
# --------------------------------------------------------------------------- #
def initial_grid(automaton: Automaton, experiment: Experiment) -> Grid:
    init = experiment.initial
    if isinstance(init, ManualInit):
        grid = from_rows(init.rows)
        if grid.max() >= len(automaton.states):
            raise ValueError(f"grila folosește o stare inexistentă; stări: {automaton.states}")
    else:
        probs = np.zeros(len(automaton.states))
        for name, p in init.weights.items():
            if name not in automaton.states:
                raise ValueError(f"starea '{name}' nu există; stări: {automaton.states}")
            probs[automaton.states.index(name)] = p
        probs[0] += 1 - probs.sum()
        rng = np.random.default_rng(experiment.seed)
        grid = rng.choice(len(automaton.states), size=experiment.shape, p=probs).astype(np.int32)

    expected = 1 if automaton.kind == "table" else 2
    if grid.ndim != expected:
        raise ValueError(f"automatele '{automaton.kind}' cer o grilă {expected}D")
    return grid


# --------------------------------------------------------------------------- #
# Simularea
# --------------------------------------------------------------------------- #
@dataclass
class Run:
    """O simulare: tot ce trebuie pentru a o afișa, salva sau continua."""

    automaton: Automaton
    experiment: Experiment
    generation: int  # numărul generației curente (0 = starea inițială)
    current: Grid  # generația curentă
    stored: dict[int, Grid]  # generațiile păstrate: {număr: grilă}


def start(experiment: Experiment, automaton: Automaton | None = None) -> Run:
    """Creează generația 0."""
    automaton = automaton or load_automaton(experiment.automaton)
    if isinstance(experiment.initial, RandomInit) and experiment.seed is None:
        # Alegem un seed și îl păstrăm, ca simularea să poată fi reprodusă.
        experiment = experiment.model_copy(update={"seed": secrets.randbelow(2**31)})
    grid = initial_grid(automaton, experiment)
    return Run(automaton, experiment, generation=0, current=grid, stored={0: grid})


def advance(run: Run, steps: int) -> Run:
    """Avansează simularea cu `steps` generații."""
    if steps < 0:
        raise ValueError("numărul de pași nu poate fi negativ")
    for _ in range(steps):
        if not run.experiment.store_intermediate and run.generation > 0:
            del run.stored[run.generation]  # păstrăm doar prima și ultima generație
        run.current = step(run.current, run.automaton)
        run.generation += 1
        run.stored[run.generation] = run.current
    return run


def simulate(experiment: Experiment) -> Run:
    """Generația 0 + `experiment.generations` pași."""
    return advance(start(experiment), experiment.generations)
