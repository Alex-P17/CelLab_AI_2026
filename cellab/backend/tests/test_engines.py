"""Citirea generației curente, aplicarea regulilor, generația nouă.

Fiecare test compară cu un rezultat cunoscut dinainte (din teorie sau din enunț).
"""

import numpy as np
import pytest

from cellab.engines import step
from cellab.grid import from_rows, to_rows
from cellab.neighbors import count_neighbors
from cellab.spec import Boundary, Neighborhood, load_automaton, parse_automaton

LIFE = load_automaton("game_of_life")
BRAIN = load_automaton("brians_brain")
FIRE = load_automaton("forest_fire")
RULE30 = load_automaton("rule_30")
TRAFFIC = load_automaton("traffic")


def run(automaton, rows, steps=1):
    grid = from_rows(rows)
    for _ in range(steps):
        grid = step(grid, automaton)
    return to_rows(grid)


# --------------------------------------------------------------------------- #
# Vecinătăți și margini
# --------------------------------------------------------------------------- #
FULL = from_rows(["###", "###", "###"])


def count(grid, neighborhood, boundary):
    return count_neighbors(grid, 1, Neighborhood(neighborhood), Boundary(boundary))


def test_moore_8_vecini_von_neumann_4():
    assert count(FULL, "moore", "fixed")[1, 1] == 8
    assert count(FULL, "von_neumann", "fixed")[1, 1] == 4


def test_coltul_fixed_vs_wrap():
    assert count(FULL, "moore", "fixed")[0, 0] == 3  # doar vecinii din interior
    assert count(FULL, "moore", "wrap")[0, 0] == 8  # pe tor, vede și partea opusă


def test_wrap_leaga_marginile_opuse():
    c = count(from_rows(["#....", ".....", ".....", ".....", "....."]), "moore", "wrap")
    assert c[4, 4] == 1 and c[2, 2] == 0


def test_step_nu_modifica_grila_primita():
    grid = from_rows([".....", "..#..", "..#..", "..#..", "....."])
    before = grid.copy()
    step(grid, LIFE)
    np.testing.assert_array_equal(grid, before)


# --------------------------------------------------------------------------- #
# Reguli locale: Game of Life
# --------------------------------------------------------------------------- #
BLINKER_V = [".....", "..#..", "..#..", "..#..", "....."]
BLINKER_H = [".....", ".....", ".###.", ".....", "....."]


def test_blinker_oscileaza_cu_perioada_2():
    assert run(LIFE, BLINKER_V, 1) == BLINKER_H
    assert run(LIFE, BLINKER_V, 2) == BLINKER_V


def test_block_e_stabil():
    block = ["....", ".##.", ".##.", "...."]
    assert run(LIFE, block, 5) == block


def test_glider_se_deplaseaza_diagonal_in_4_pasi():
    glider = [".#......", "..#.....", "###.....", "........", "........", "........"]
    moved = np.roll(from_rows(glider), shift=(1, 1), axis=(0, 1))  # 1 jos, 1 dreapta
    assert run(LIFE, glider, 4) == to_rows(moved)


def test_celula_singura_moare():
    assert run(LIFE, ["...", ".#.", "..."]) == ["...", "...", "..."]


# --------------------------------------------------------------------------- #
# Reguli locale: Brian's Brain (. OFF, # FIRING, * DYING)
# --------------------------------------------------------------------------- #
def test_brain_firing_dying_off():
    grid = [".....", ".....", "..#..", ".....", "....."]
    assert run(BRAIN, grid, 1)[2] == "..*.."
    assert run(BRAIN, grid, 2)[2] == "....."


def test_brain_se_aprinde_doar_cu_exact_2_vecini_firing():
    two = run(BRAIN, [".....", ".#.#.", ".....", ".....", "....."])
    assert two[0][2] == "#" and two[2][2] == "#"
    three = run(BRAIN, [".....", ".###.", ".....", ".....", "....."])
    assert three[2][2] == "."


# --------------------------------------------------------------------------- #
# Reguli locale: Forest Fire (. EMPTY, # TREE, * FIRE), exemplul din enunț
# --------------------------------------------------------------------------- #
FOREST = ["####.", "##.##", ".#*##", "#####"]


def test_focul_se_stinge_si_aprinde_vecinii():
    assert run(FIRE, FOREST) == ["####.", "##.##", ".*.*#", "##*##"]


def test_padurea_arde_complet():
    assert run(FIRE, FOREST, 6) == [".....", ".....", ".....", "....."]


def test_von_neumann_nu_aprinde_pe_diagonala():
    # copacul de pe diagonală nu ia foc într-un singur pas
    assert run(FIRE, ["#.", ".*"]) == ["#.", ".."]


# --------------------------------------------------------------------------- #
# Tabel 1D: Rule 30, exemplul din enunț
# --------------------------------------------------------------------------- #
def test_rule_30_primele_generatii():
    expected = [
        "......#......",
        ".....###.....",
        "....##..#....",
        "...##.####...",
        "..##..#...#..",
        ".##.####.###.",
    ]
    for gen, row in enumerate(expected):
        assert run(RULE30, expected[0], gen) == row


# --------------------------------------------------------------------------- #
# Tabel 1D: Traffic, exemplul din enunț
# --------------------------------------------------------------------------- #
def test_masina_avanseaza_daca_e_liber():
    assert run(TRAFFIC, "#.....") == ".#...."


def test_masina_blocata_sta_pe_loc():
    assert run(TRAFFIC, "###....") == "##.#..."


def test_drum_circular_numarul_de_masini_se_pastreaza():
    for steps in range(10):
        assert run(TRAFFIC, "..#.##..#.", steps).count("#") == 4


# --------------------------------------------------------------------------- #
# Fiecare automat general refuză grila de dimensiune greșită
# --------------------------------------------------------------------------- #
def test_dimensiune_gresita():
    with pytest.raises(ValueError, match="1D"):
        step(from_rows(["#.", ".#"]), RULE30)
    with pytest.raises(ValueError, match="2D"):
        step(from_rows("#.#"), LIFE)


def test_automat_nou_doar_din_json():
    # Crystal Growth din enunț, fără nicio linie de cod nouă
    crystal = parse_automaton({
        "kind": "rule", "name": "Crystal", "states": ["EMPTY", "CRYSTAL"],
        "neighborhood": "von_neumann", "boundary": "fixed",
        "rules": [{"from": "EMPTY", "to": "CRYSTAL",
                   "when": [{"count": "CRYSTAL", "op": "eq", "value": 1}]}],
    })  # fmt: skip
    assert run(crystal, ["...", ".#.", "..."]) == [".#.", "###", ".#."]
