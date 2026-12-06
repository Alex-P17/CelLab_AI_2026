"""Salvarea și recuperarea simulărilor (storage.py)."""

import json

import pytest

from cellab.experiment import Experiment, advance, load_experiment, simulate, start
from cellab.grid import to_rows
from cellab.storage import load_run, save_run
from cellab.world import encode

RANDOM_LIFE = Experiment.model_validate({
    "automaton": "game_of_life", "generations": 6,
    "initial": {"type": "random", "weights": {"ALIVE": 0.35}}, "shape": [20, 20],
})  # fmt: skip


def test_salvare_si_incarcare_identice(tmp_path):
    run = simulate(RANDOM_LIFE)
    loaded = load_run(save_run(run, tmp_path / "r.json"))

    assert loaded.automaton == run.automaton
    assert loaded.experiment == run.experiment  # inclusiv seed-ul ales automat
    assert loaded.generation == run.generation
    assert sorted(loaded.stored) == sorted(run.stored)
    for g in run.stored:
        assert to_rows(loaded.stored[g]) == to_rows(run.stored[g])


def test_reluare_dupa_salvare_continua_identic(tmp_path):
    """Cerința L6: salvăm la jumătate, încărcăm (ca după repornirea aplicației)
    și continuăm. Rezultatul e identic cu o rulare fără întrerupere."""
    whole = simulate(RANDOM_LIFE.model_copy(update={"seed": 9, "generations": 12}))

    half = advance(start(RANDOM_LIFE.model_copy(update={"seed": 9})), 5)
    resumed = advance(load_run(save_run(half, tmp_path / "half.json")), 7)

    assert resumed.generation == 12
    assert to_rows(resumed.current) == to_rows(whole.current)


def test_fisierul_e_citibil(tmp_path):
    path = save_run(simulate(load_experiment("blinker")), tmp_path / "b.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert set(data) == {"automaton", "experiment", "generation", "generations", "rng"}
    assert data["generations"]["1"] == [".....", ".....", ".###.", ".....", "....."]
    assert "from" in data["automaton"]["rules"][0]  # nu "from_"


def test_salvare_1d(tmp_path):
    run = simulate(load_experiment("rule_30"))
    loaded = load_run(save_run(run, tmp_path / "r30.json"))
    assert to_rows(loaded.current) == to_rows(run.current)


def test_folderul_se_creeaza_automat(tmp_path):
    path = save_run(simulate(load_experiment("blinker")), tmp_path / "a" / "b" / "c.json")
    assert path.is_file()


def test_incarcare_inexistenta(tmp_path):
    with pytest.raises(ValueError, match="nu există"):
        load_run(tmp_path / "nimic.json")


def test_fisier_modificat_gresit_e_respins(tmp_path):
    path = save_run(simulate(load_experiment("blinker")), tmp_path / "b.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    data["automaton"]["rules"][0]["to"] = "ZOMBIE"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="ZOMBIE"):
        load_run(path)


# --------------------------------------------------------------------------- #
# Toate automatele generale: reluarea după salvare e identică
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "name",
    ["predator_prey", "ecosystem", "traffic_speed", "sandpile_tower", "diffusion",
     "forest_fire_stochastic", "epidemic_stochastic", "falling_sand", "langtons_ant"],
)  # fmt: skip
def test_reluare_identica_pentru_orice_automat(tmp_path, name):
    exp = load_experiment(name).model_copy(update={"generations": 12, "seed": 11})
    whole = simulate(exp)

    half = advance(start(exp), 5)
    resumed = advance(load_run(save_run(half, tmp_path / "half.json")), 7)

    assert resumed.generation == 12
    assert encode(resumed.current, resumed.automaton) == encode(whole.current, whole.automaton)


def test_agentii_se_salveaza_cu_atributele_lor(tmp_path):
    run = simulate(load_experiment("predator_prey"))
    data = json.loads(save_run(run, tmp_path / "p.json").read_text(encoding="utf-8"))
    last = data["generations"][str(run.generation)]
    assert set(last) == {"cells", "agents"}
    fox = next(a for a in last["agents"] if a["species"] == "FOX")
    assert set(fox) == {"species", "pos", "energy"}


def test_campul_se_salveaza_ca_numere(tmp_path):
    run = simulate(load_experiment("sandpile"))
    data = json.loads(save_run(run, tmp_path / "s.json").read_text(encoding="utf-8"))
    assert data["generations"]["0"] == ["0 1 2", "2 8 1", "1 2 0"]
