"""Parametrii experimentului, starea inițială și rularea a N generații."""

import pytest
from pydantic import ValidationError

from cellab.experiment import EXPERIMENTS_DIR, Experiment, advance, load_experiment, simulate, start
from cellab.grid import to_rows

BLINKER = [".....", "..#..", "..#..", "..#..", "....."]


def experiment(**overrides) -> Experiment:
    data = {"automaton": "game_of_life", "generations": 2,
            "initial": {"type": "manual", "rows": BLINKER}}  # fmt: skip
    data.update(overrides)
    return Experiment.model_validate(data)


RANDOM = {"initial": {"type": "random", "weights": {"ALIVE": 0.3}}, "shape": [30, 30]}


@pytest.mark.parametrize("name", sorted(p.stem for p in EXPERIMENTS_DIR.glob("*.json")))
def test_fiecare_experiment_din_folder_ruleaza(name):
    exp = load_experiment(name)
    assert simulate(exp).generation == exp.generations


# --------------------------------------------------------------------------- #
# Numărul de generații și generațiile intermediare
# --------------------------------------------------------------------------- #
def test_ruleaza_numarul_cerut_de_generatii():
    run = simulate(experiment(generations=4))
    assert run.generation == 4
    assert to_rows(run.current) == BLINKER  # perioada 2


def test_pastreaza_toate_generatiile():
    assert sorted(simulate(experiment(generations=4)).stored) == [0, 1, 2, 3, 4]


def test_fara_intermediare_pastreaza_doar_prima_si_ultima():
    run = simulate(experiment(generations=4, store_intermediate=False))
    assert sorted(run.stored) == [0, 4]


def test_zero_generatii():
    run = simulate(experiment(generations=0))
    assert run.generation == 0 and sorted(run.stored) == [0]


def test_continuare_in_doua_etape_e_identica():
    whole = simulate(experiment(generations=10, **RANDOM, seed=3))
    split = advance(advance(start(experiment(generations=10, **RANDOM, seed=3)), 4), 6)
    assert to_rows(whole.current) == to_rows(split.current)


# --------------------------------------------------------------------------- #
# Starea inițială
# --------------------------------------------------------------------------- #
def test_random_respecta_probabilitatea():
    run = start(experiment(**{**RANDOM, "shape": [100, 100]}, seed=1))
    assert 0.27 < run.current.mean() < 0.33


def test_acelasi_seed_aceeasi_grila():
    a = start(experiment(**RANDOM, seed=5)).current
    b = start(experiment(**RANDOM, seed=5)).current
    assert (a == b).all()


def test_seed_lipsa_se_alege_si_se_pastreaza():
    run = start(experiment(**RANDOM))
    assert run.experiment.seed is not None
    again = start(experiment(**RANDOM, seed=run.experiment.seed))
    assert (again.current == run.current).all()


def test_random_1d_pentru_rule_30():
    run = start(experiment(automaton="rule_30", initial={"type": "random", "weights": {"1": 0.5}},
                           shape=[50], seed=2))  # fmt: skip
    assert run.current.shape == (50,)


# --------------------------------------------------------------------------- #
# Validare
# --------------------------------------------------------------------------- #
def test_random_fara_shape():
    with pytest.raises(ValidationError, match="shape"):
        experiment(initial=RANDOM["initial"])


def test_shape_la_manual_e_respins():
    with pytest.raises(ValidationError, match="doar cu 'random'"):
        experiment(shape=[5, 5])


def test_probabilitati_peste_1():
    with pytest.raises(ValidationError, match="depășește 1"):
        experiment(initial={"type": "random", "weights": {"ALIVE": 0.7, "DEAD": 0.5}},
                   shape=[5, 5])  # fmt: skip


def test_stare_inexistenta_in_weights():
    bad = experiment(initial={"type": "random", "weights": {"ZOMBIE": 0.3}}, shape=[5, 5])
    with pytest.raises(ValueError, match="ZOMBIE"):
        start(bad)


def test_simbol_pentru_stare_inexistenta():
    # Game of Life are 2 stări; '*' ar fi a treia
    with pytest.raises(ValueError, match="inexistentă"):
        start(experiment(initial={"type": "manual", "rows": ["#*", ".."]}))


def test_grila_2d_pentru_automat_1d():
    with pytest.raises(ValueError, match="1D"):
        start(experiment(automaton="rule_30"))


def test_automat_inexistent():
    with pytest.raises(ValueError, match="nu există"):
        start(experiment(automaton="nu_exista"))


def test_experiment_inexistent():
    with pytest.raises(ValueError, match="nu există"):
        load_experiment("nu_exista")


# --------------------------------------------------------------------------- #
# Câmpuri numerice și agenți
# --------------------------------------------------------------------------- #
def test_uniform_pentru_campuri():
    run = start(experiment(automaton="sandpile", initial={"type": "uniform", "low": 0, "high": 3},
                           shape=[20, 20], seed=1))  # fmt: skip
    assert run.current.min() >= 0 and run.current.max() <= 3
    assert run.current.dtype.kind == "i"


def test_random_pentru_camp_e_respins():
    with pytest.raises(ValueError, match="uniform"):
        start(experiment(automaton="sandpile", **RANDOM))


def test_uniform_pentru_automat_cu_stari_e_respins():
    with pytest.raises(ValueError, match="doar pentru câmpuri"):
        start(experiment(initial={"type": "uniform", "low": 0, "high": 1}, shape=[5, 5]))


def test_random_cu_agenti():
    run = start(experiment(automaton="predator_prey", shape=[30, 30], seed=1,
                           initial={"type": "random", "weights": {"RABBIT": 0.1, "FOX": 0.1}}))  # fmt: skip
    species = [a.species for a in run.current.agents]
    assert 60 < species.count("RABBIT") < 120 and 60 < species.count("FOX") < 120


def test_agentii_1d_si_2d():
    assert start(experiment(automaton="traffic_speed", initial={"type": "manual",
                                                                "rows": "C..C"})).current.ndim == 1  # fmt: skip
    assert start(experiment(automaton="langtons_ant", initial={"type": "manual",
                                                               "rows": [".A", ".."]})).current.ndim == 2  # fmt: skip


def test_simbolurile_automatului():
    run = start(experiment(automaton="voter", initial={"type": "manual", "rows": ["AB", "BA"]}))
    assert run.current.tolist() == [[0, 1], [1, 0]]
    with pytest.raises(ValueError, match="inexistentă"):
        start(experiment(automaton="voter", initial={"type": "manual", "rows": ["A.", "BA"]}))
