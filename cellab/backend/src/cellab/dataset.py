"""Setul de date pentru Livrabilul 3: perechi (generația t, generația t + 1).

Perechile sunt produse chiar de simulatorul nostru (`engines.step`), deci
„răspunsul corect” e cunoscut exact. Setul are mai multe părți:

    train          - pe acestea învață rețeaua
    val            - pentru alegerea celui mai bun model (nu pentru învățare)
    test_*         - nevăzute în timpul antrenării; fiecare verifică un alt fel
                     de generalizare (aceeași distribuție, alte densități, grile
                     mai mari, configurații „mature”, apărute după multe generații)

Funcționează pentru orice automat "rule" (2D, actualizare sincronă).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from cellab.engines import step
from cellab.spec import RuleAutomaton, load_automaton

DATASETS_DIR = Path(__file__).resolve().parents[2] / "datasets"


@dataclass(frozen=True)
class SplitSpec:
    """Cum se generează o parte a setului de date."""

    name: str
    description: str
    count: int  # câte grile
    size: int  # grile size × size
    density: tuple[float, float]  # proporția de celule nenule: aleasă uniform în interval
    warmup: tuple[int, int] = (0, 0)  # câte generații evoluează grila înainte de folosire


# Antrenarea folosește intenționat puține date: 200 de grile mici, densitate 10-60%.
SPLITS = [
    SplitSpec("train", "antrenare: 200 de grile 32×32, densitate 10-60%", 200, 32, (0.1, 0.6)),
    SplitSpec("val", "validare: alegerea modelului", 100, 32, (0.1, 0.6)),
    SplitSpec("test_same", "aceeași distribuție ca la antrenare", 500, 32, (0.1, 0.6)),
    SplitSpec("test_sparse", "densitate 3-8% (sub intervalul de antrenare)", 300, 32, (0.03, 0.08)),
    SplitSpec(
        "test_dense", "densitate 70-90% (peste intervalul de antrenare)", 300, 32, (0.7, 0.9)
    ),
    SplitSpec("test_large", "grile 128×128 (16 ori mai mari)", 30, 128, (0.1, 0.6)),
    SplitSpec(
        "test_evolved",
        "configurații mature: grile aleatoare evoluate 30-80 de generații",
        300,
        32,
        (0.2, 0.5),
        warmup=(30, 80),
    ),
]


@dataclass
class Split:
    spec: SplitSpec
    x: np.ndarray  # (count, size, size): generația t, indici de stare
    y: np.ndarray  # (count, size, size): generația t + 1


def rule_automaton(name: str) -> RuleAutomaton:
    automaton = load_automaton(name)
    if not isinstance(automaton, RuleAutomaton):
        msg = f"setul de date se construiește doar pentru automate 'rule', nu '{name}'"
        raise ValueError(msg)  # noqa: TRY004 - ValueError: CLI-ul o afișează ca eroare
    return automaton


def random_board(
    automaton: RuleAutomaton, size: int, density: float, rng: np.random.Generator
) -> np.ndarray:
    """Celulele sunt nenule cu probabilitatea `density`; starea nenulă e aleasă uniform."""
    k = len(automaton.states)
    alive = rng.random((size, size)) < density
    states = rng.integers(1, k, size=(size, size))
    return np.where(alive, states, 0).astype(np.int32)


def make_split(automaton: RuleAutomaton, spec: SplitSpec, rng: np.random.Generator) -> Split:
    xs, ys = [], []
    for _ in range(spec.count):
        board = random_board(automaton, spec.size, rng.uniform(*spec.density), rng)
        for _ in range(int(rng.integers(spec.warmup[0], spec.warmup[1] + 1))):
            board = step(board, automaton)
        xs.append(board)
        ys.append(step(board, automaton))
    return Split(spec, np.array(xs, dtype=np.uint8), np.array(ys, dtype=np.uint8))


def build_dataset(name: str, seed: int = 0, splits: list[SplitSpec] = SPLITS) -> dict[str, Split]:
    """Toate părțile; fiecare cu propriul generator, deci sunt independente între ele."""
    automaton = rule_automaton(name)
    rngs = np.random.default_rng(seed).spawn(len(splits))
    return {s.name: make_split(automaton, s, rng) for s, rng in zip(splits, rngs, strict=True)}


# --------------------------------------------------------------------------- #
# Salvare / încărcare (.npz comprimat + descrierea părților)
# --------------------------------------------------------------------------- #
def dataset_path(name: str) -> Path:
    return DATASETS_DIR / f"{name}.npz"


def save_dataset(splits: dict[str, Split], path: Path, automaton: str, seed: int) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    arrays = {}
    for name, split in splits.items():
        arrays[f"{name}_x"] = split.x
        arrays[f"{name}_y"] = split.y
    meta = {
        "automaton": automaton,
        "seed": seed,
        "splits": [vars(s.spec) for s in splits.values()],
    }
    np.savez_compressed(path, meta=np.array(json.dumps(meta, ensure_ascii=False)), **arrays)
    return path


def load_dataset(path: Path) -> tuple[dict[str, Split], dict]:
    if not path.is_file():
        raise ValueError(f"setul de date nu există: {path} (creați-l cu `cellab dataset`)")
    with np.load(path) as data:
        meta = json.loads(str(data["meta"]))
        splits = {}
        for s in meta["splits"]:
            spec = SplitSpec(**{**s, "density": tuple(s["density"]), "warmup": tuple(s["warmup"])})
            splits[spec.name] = Split(spec, data[f"{spec.name}_x"], data[f"{spec.name}_y"])
    return splits, meta
