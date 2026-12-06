"""Setul de date pentru rețeaua neuronală (dataset.py)."""

import numpy as np
import pytest

from cellab.dataset import SplitSpec, build_dataset, load_dataset, save_dataset
from cellab.engines import step
from cellab.spec import load_automaton

SMALL = [
    SplitSpec("train", "antrenare", 6, 10, (0.2, 0.5)),
    SplitSpec("test_evolved", "evoluate", 3, 10, (0.2, 0.5), warmup=(2, 4)),
]


def test_perechile_sunt_generatia_urmatoare_din_simulator():
    life = load_automaton("game_of_life")
    split = build_dataset("game_of_life", seed=1, splits=SMALL)["train"]
    assert split.x.shape == (6, 10, 10)
    for x, y in zip(split.x, split.y, strict=True):
        np.testing.assert_array_equal(step(x.astype(np.int32), life), y)


def test_acelasi_seed_acelasi_set_alt_seed_alt_set():
    a = build_dataset("game_of_life", seed=1, splits=SMALL)["train"].x
    b = build_dataset("game_of_life", seed=1, splits=SMALL)["train"].x
    c = build_dataset("game_of_life", seed=2, splits=SMALL)["train"].x
    assert np.array_equal(a, b) and not np.array_equal(a, c)


def test_mai_multe_stari():
    split = build_dataset("brians_brain", seed=0, splits=SMALL)["train"]
    assert set(np.unique(split.x)) <= {0, 1, 2} and split.x.max() == 2


def test_salvare_si_incarcare(tmp_path):
    splits = build_dataset("game_of_life", seed=3, splits=SMALL)
    path = save_dataset(splits, tmp_path / "d.npz", "game_of_life", 3)
    loaded, meta = load_dataset(path)
    assert meta == {"automaton": "game_of_life", "seed": 3,
                    "splits": [vars(s) | {"density": list(s.density), "warmup": list(s.warmup)}
                               for s in SMALL]}  # fmt: skip
    for name in splits:
        np.testing.assert_array_equal(loaded[name].x, splits[name].x)
        assert loaded[name].spec == splits[name].spec


def test_doar_automate_rule():
    with pytest.raises(ValueError, match="doar pentru automate 'rule'"):
        build_dataset("rule_30", splits=SMALL)
