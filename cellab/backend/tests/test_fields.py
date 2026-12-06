"""Câmpuri numerice: Sandpile și Diffusion (exemplele din enunț)."""

import numpy as np
import pytest
from pydantic import ValidationError

from cellab.engines import step
from cellab.grid import from_numbers, to_numbers
from cellab.spec import load_automaton, parse_automaton

SANDPILE = load_automaton("sandpile")
DIFFUSION = load_automaton("diffusion")


def run(automaton, rows, steps=1):
    grid = from_numbers(rows, integer=automaton.values == "int")
    for _ in range(steps):
        grid = step(grid, automaton)
    return grid


# --------------------------------------------------------------------------- #
# Sandpile
# --------------------------------------------------------------------------- #
def test_sandpile_exemplul_din_enunt():
    # 8 >= 4: pierde 4, fiecare vecin N, S, E, V primește 1
    assert to_numbers(run(SANDPILE, ["0 1 2", "2 8 1", "1 2 0"])) == ["0 2 2", "3 4 2", "1 3 0"]


def test_sandpile_celulele_stabile_nu_se_schimba():
    stable = ["0 1 2", "3 3 3", "1 2 0"]
    assert to_numbers(run(SANDPILE, stable, 5)) == stable


def test_sandpile_ajunge_stabil_si_pastreaza_granulele_din_interior():
    rows = [" ".join("16" if (i, j) == (4, 4) else "0" for j in range(9)) for i in range(9)]
    grid = run(SANDPILE, rows, 50)
    assert grid.max() < 4  # nicio celulă instabilă
    assert grid.sum() == 16  # n-au ajuns la margine, deci nu s-a pierdut nimic
    np.testing.assert_array_equal(grid, grid.T)  # simetric


def test_sandpile_pierde_granule_la_margine():
    assert run(SANDPILE, ["0 0 0", "0 4 0", "0 0 0"]).sum() == 4
    assert run(SANDPILE, ["4 0", "0 0"]).sum() == 2  # 2 grăunțe ies din grilă


# --------------------------------------------------------------------------- #
# Diffusion
# --------------------------------------------------------------------------- #
HOT = ["0 0 0", "0 100 0", "0 0 0"]


def test_difuzia_un_pas():
    grid = run(DIFFUSION, HOT)
    assert grid[1, 1] == 20 and grid[0, 1] == 20 and grid[0, 0] == 0


def test_difuzia_ajunge_la_media():
    # Pe o grilă închisă, căldura se păstrează: 100 / 9 = 11.11 peste tot.
    # (Enunțul spune „33” – nu se poate, ar însemna 300 de unități de căldură.)
    grid = run(DIFFUSION, HOT, 30)
    assert np.allclose(grid, 100 / 9, atol=0.02)


def test_difuzia_fara_rotunjire_pastreaza_exact_caldura():
    exact = DIFFUSION.model_copy(update={"decimals": None})
    assert run(exact, HOT, 25).sum() == pytest.approx(100)


# --------------------------------------------------------------------------- #
# Un câmp nou, doar din JSON
# --------------------------------------------------------------------------- #
def test_camp_nou_doar_din_json():
    # „fiecare celulă devine maximul dintre ea și vecinii ei” (propagarea unui semnal)
    spread = parse_automaton({"kind": "field", "name": "Max", "neighborhood": "moore",
                              "formula": "max(x, N, S, E, W, NE, NW, SE, SW)"})  # fmt: skip
    assert to_numbers(run(spread, ["0 0 0 0", "0 7 0 0", "0 0 0 0"])) == [
        "7 7 7 0",
        "7 7 7 0",
        "7 7 7 0",
    ]


def test_formula_gresita_e_respinsa():
    with pytest.raises(ValidationError, match="nume necunoscut 'y'"):
        parse_automaton({"kind": "field", "name": "Rău", "formula": "x + y"})


def test_decimals_doar_la_float():
    with pytest.raises(ValidationError, match="decimals"):
        parse_automaton({"kind": "field", "name": "Rău", "formula": "x", "decimals": 2})


def test_grila_cu_numere_reale_pentru_automat_intreg():
    with pytest.raises(ValueError, match="întregi"):
        from_numbers(["1.5 2"], integer=True)
