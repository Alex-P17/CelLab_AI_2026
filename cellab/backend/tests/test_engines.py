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


# --------------------------------------------------------------------------- #
# Reguli locale: celelalte exemple din enunț
# --------------------------------------------------------------------------- #
def run_with(automaton, rows, steps=1, rng=None):
    symbols = automaton.symbols or None
    grid = from_rows(rows, symbols) if symbols else from_rows(rows)
    for _ in range(steps):
        grid = step(grid, automaton, rng)
    return to_rows(grid, symbols) if symbols else to_rows(grid)


CYCLIC = load_automaton("cyclic")
VOTER = load_automaton("voter")
EPIDEMIC = load_automaton("epidemic")
CRYSTAL = load_automaton("crystal_growth")


def test_cyclic_trece_in_starea_urmatoare_cu_2_vecini():
    assert run_with(CYCLIC, ["000", "011", "000"])[1][1] == "1"  # 2 vecini în 1
    assert run_with(CYCLIC, ["000", "010", "000"])[0][0] == "0"  # doar 1 vecin în 1
    assert run_with(CYCLIC, ["300", "300", "000"])[1][1] == "0"  # 3 -> 0 nu e ciclul lui 0
    assert run_with(CYCLIC, ["000", "030", "000"])[1][1] == "0"  # (3 + 1) mod 4 = 0


def test_voter_exemplul_din_enunt_si_egalitatea():
    assert run_with(VOTER, ["AABA", "BBAA", "ABBB"]) == ["ABBA", "ABBA", "ABBA"]
    # pe tablă de șah fiecare are 4 A și 4 B: egalitate, nimeni nu se schimbă
    board = ["ABAB", "BABA", "ABAB", "BABA"]
    assert run_with(VOTER, board) == board


def test_epidemie_infectare_cu_2_vecini_vindecare_dupa_3_generatii():
    rows = ["SSSSS", "SSSSS", "S1S1S", "SSSSS", "SSSSS"]
    g1 = run_with(EPIDEMIC, rows)
    assert g1[2][2] == "1" and g1[1][1] == "S"  # (1,1) are un singur vecin infectat
    assert run_with(EPIDEMIC, ["S1S", "SSS", "SSS"], 3)[0][1] == "R"


def test_crystal_growth_din_enunt():
    assert run_with(CRYSTAL, ["...", ".#.", "..."]) == [".#.", "###", ".#."]


# --------------------------------------------------------------------------- #
# Reguli cu probabilitate
# --------------------------------------------------------------------------- #
def stochastic(probability, per_neighbor=None):
    rule = {"from": "S", "to": "I", "probability": probability}
    if per_neighbor:
        rule["per_neighbor"] = per_neighbor
    return parse_automaton({"kind": "rule", "name": "T", "states": ["S", "I"],
                            "neighborhood": "von_neumann", "rules": [rule]})  # fmt: skip


def test_probabilitatea_se_respecta_in_medie():
    grid = step(from_rows(["." * 100] * 100), stochastic(0.3), np.random.default_rng(1))
    assert 0.28 < grid.mean() < 0.32


def test_probabilitate_pe_fiecare_vecin():
    # un vecin infectat: 0.5; doi vecini: 1 - 0.5^2 = 0.75
    rows = ["." * 300, "#" * 300, "." * 300, "." * 300, "." * 300, "#" * 300]
    grid = step(from_rows(rows), stochastic(0.5, "I"), np.random.default_rng(2))
    # rândul 0 are 2 vecini I (rândurile 1 și 5, cu wrap), rândul 3 nu are niciunul
    assert 0.70 < grid[0].mean() < 0.80
    assert grid[3].mean() == 0


def test_acelasi_generator_acelasi_rezultat():
    fire = load_automaton("forest_fire_stochastic")
    rows = ["#." * 20] * 20
    a = step(from_rows(rows), fire, np.random.default_rng(7))
    b = step(from_rows(rows), fire, np.random.default_rng(7))
    np.testing.assert_array_equal(a, b)


def test_incendiu_stocastic_fulgerul_aprinde_copaci():
    always = parse_automaton({"kind": "rule", "name": "T", "states": ["EMPTY", "TREE", "FIRE"],
                              "rules": [{"from": "TREE", "to": "FIRE", "probability": 1.0}]})  # fmt: skip
    assert run(always, ["##", "##"]) == ["**", "**"]
