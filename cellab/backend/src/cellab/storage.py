"""Salvarea și recuperarea unei simulări.

O simulare se salvează într-un singur fișier JSON, în results/<nume>.json:
{
  "automaton":  { ... },          copie a automatului
  "experiment": { ... },          parametrii (inclusiv seed-ul, dacă e cazul)
  "generation": 8,                generația curentă
  "generations": {"0": [".#...", ...], "8": [...]}   generațiile păstrate, ca text
  "rng": { ... }                  starea generatorului de numere aleatoare, ca o
                                  simulare cu probabilități să continue identic
}
La câmpurile numerice, o generație e o listă de rânduri de numere ("0 1 2"); la
agenți, {"cells": [...], "agents": [{"species": "FOX", "pos": [2, 3], "energy": 4}, ...]}.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from cellab.experiment import Experiment, Run
from cellab.spec import dump_automaton, parse_automaton
from cellab.world import decode, encode

RESULTS_DIR = Path(__file__).resolve().parents[2] / "results"


def run_path(name_or_path: str | Path) -> Path:
    """Un nume simplu ('planor') -> results/planor.json; altfel calea dată."""
    path = Path(name_or_path)
    if path.suffix != ".json":
        path = RESULTS_DIR / f"{name_or_path}.json"
    return path


def save_run(run: Run, name_or_path: str | Path) -> Path:
    path = run_path(name_or_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "automaton": dump_automaton(run.automaton),
        "experiment": run.experiment.model_dump(mode="json"),
        "generation": run.generation,
        "generations": {
            str(g): encode(world, run.automaton) for g, world in sorted(run.stored.items())
        },
        "rng": run.rng.bit_generator.state,
    }
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def load_run(name_or_path: str | Path) -> Run:
    path = run_path(name_or_path)
    if not path.is_file():
        raise ValueError(f"nu există simularea salvată: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))

    automaton = parse_automaton(data["automaton"])  # validate din nou
    experiment = Experiment.model_validate(data["experiment"])
    stored = {int(g): decode(world, automaton) for g, world in data["generations"].items()}
    generation = data["generation"]
    if generation not in stored:
        raise ValueError("fișier inconsistent: generația curentă lipsește")
    rng = np.random.default_rng(experiment.seed)
    if "rng" in data:
        rng.bit_generator.state = data["rng"]
    return Run(automaton, experiment, generation, stored[generation], stored, rng)


def list_runs() -> list[str]:
    return sorted(p.stem for p in RESULTS_DIR.glob("*.json"))
