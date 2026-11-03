"""Salvarea și recuperarea unei simulări.

O simulare se salvează într-un singur fișier JSON, în results/<nume>.json:
{
  "automaton":  { ... },          copie a automatului
  "experiment": { ... },          parametrii (inclusiv seed-ul, dacă e cazul)
  "generation": 8,                generația curentă
  "generations": {"0": [".#...", ...], "8": [...]}   generațiile păstrate, ca text
}
"""

from __future__ import annotations

import json
from pathlib import Path

from cellab.experiment import Experiment, Run
from cellab.grid import from_rows, to_rows
from cellab.spec import dump_automaton, parse_automaton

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
        "generations": {str(g): to_rows(grid) for g, grid in sorted(run.stored.items())},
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
    stored = {int(g): from_rows(rows) for g, rows in data["generations"].items()}
    generation = data["generation"]
    if generation not in stored:
        raise ValueError("fișier inconsistent: generația curentă lipsește")
    return Run(automaton, experiment, generation, current=stored[generation], stored=stored)


def list_runs() -> list[str]:
    return sorted(p.stem for p in RESULTS_DIR.glob("*.json"))
