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

from cellab.engines import World, step
from cellab.spec import Automaton, FieldAutomaton, Strict, load_automaton
from cellab.world import check_dimensions, from_index_grid, parse, states_of

EXPERIMENTS_DIR = Path(__file__).resolve().parents[2] / "experiments"


# --------------------------------------------------------------------------- #
# Parametri
# --------------------------------------------------------------------------- #
class ManualInit(Strict):
    """Starea inițială scrisă explicit: '.' = starea 0, '#' = 1, '*' = 2 ...
    (sau simbolurile automatului); la câmpuri numerice: "0 1 2"."""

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


class UniformInit(Strict):
    """Câmpuri numerice: fiecare celulă primește un număr aleator între `low` și `high`."""

    type: Literal["uniform"]
    low: float
    high: float

    @model_validator(mode="after")
    def _check(self) -> UniformInit:
        if self.low > self.high:
            raise ValueError("'low' trebuie să fie cel mult 'high'")
        return self


class Experiment(Strict):
    automaton: str = Field(description="numele fișierului din automata/, fără .json")
    generations: int = Field(ge=0)
    store_intermediate: bool = True
    initial: Annotated[ManualInit | RandomInit | UniformInit, Field(discriminator="type")]
    shape: list[int] | None = Field(
        default=None, description="[lungime] sau [rânduri, coloane]; pentru 'random' / 'uniform'"
    )
    seed: int | None = Field(
        default=None,
        description="starea inițială aleatoare și regulile cu probabilitate; "
        "dacă lipsește, se alege unul și se salvează",
    )

    @model_validator(mode="after")
    def _check(self) -> Experiment:
        if isinstance(self.initial, ManualInit):
            if self.shape is not None:
                raise ValueError("'shape' se folosește doar cu 'random' / 'uniform'")
        elif not self.shape or not 1 <= len(self.shape) <= 2 or min(self.shape) < 1:
            raise ValueError(
                f"'{self.initial.type}' cere 'shape': [lungime] sau [rânduri, coloane]"
            )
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
def initial_world(automaton: Automaton, experiment: Experiment, rng: np.random.Generator) -> World:
    init = experiment.initial
    is_field = isinstance(automaton, FieldAutomaton)
    if isinstance(init, ManualInit):
        return parse(init.rows, automaton)

    if isinstance(init, UniformInit):
        if not is_field:
            raise ValueError("'uniform' se folosește doar pentru câmpuri numerice ('field')")
        if automaton.values == "int":
            world = rng.integers(int(init.low), int(init.high) + 1, size=experiment.shape)
        else:
            world = rng.uniform(init.low, init.high, size=experiment.shape)
            if automaton.decimals is not None:
                world = np.round(world, automaton.decimals)
        check_dimensions(world, automaton)
        return world

    if is_field:
        raise ValueError("câmpurile numerice folosesc 'uniform' sau 'manual', nu 'random'")
    states = states_of(automaton)
    probs = np.zeros(len(states))
    for name, p in init.weights.items():
        if name not in states:
            raise ValueError(f"starea '{name}' nu există; stări: {states}")
        probs[states.index(name)] = p
    probs[0] += 1 - probs.sum()
    grid = rng.choice(len(states), size=experiment.shape, p=probs).astype(np.int32)
    world = from_index_grid(grid, automaton)
    check_dimensions(world, automaton)
    return world


# --------------------------------------------------------------------------- #
# Simularea
# --------------------------------------------------------------------------- #
@dataclass
class Run:
    """O simulare: tot ce trebuie pentru a o afișa, salva sau continua."""

    automaton: Automaton
    experiment: Experiment
    generation: int  # numărul generației curente (0 = starea inițială)
    current: World  # generația curentă
    stored: dict[int, World]  # generațiile păstrate: {număr: lume}
    rng: np.random.Generator  # numerele aleatoare: se salvează, ca reluarea să fie identică


def start(experiment: Experiment, automaton: Automaton | None = None) -> Run:
    """Creează generația 0."""
    automaton = automaton or load_automaton(experiment.automaton)
    if experiment.seed is None:
        # Alegem un seed și îl păstrăm, ca simularea să poată fi reprodusă.
        experiment = experiment.model_copy(update={"seed": secrets.randbelow(2**31)})
    rng = np.random.default_rng(experiment.seed)
    world = initial_world(automaton, experiment, rng)
    return Run(automaton, experiment, generation=0, current=world, stored={0: world}, rng=rng)


def advance(run: Run, steps: int) -> Run:
    """Avansează simularea cu `steps` generații."""
    if steps < 0:
        raise ValueError("numărul de pași nu poate fi negativ")
    for _ in range(steps):
        if not run.experiment.store_intermediate and run.generation > 0:
            del run.stored[run.generation]  # păstrăm doar prima și ultima generație
        run.current = step(run.current, run.automaton, run.rng)
        run.generation += 1
        run.stored[run.generation] = run.current
    return run


def simulate(experiment: Experiment) -> Run:
    """Generația 0 + `experiment.generations` pași."""
    return advance(start(experiment), experiment.generations)
