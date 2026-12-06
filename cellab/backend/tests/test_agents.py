"""Agenți: Langton's Ant, trafic cu viteze, Predator-Prey, Schelling, Falling Sand, Ecosystem."""

import numpy as np
import pytest
from pydantic import ValidationError

from cellab.agents import AgentWorld
from cellab.engines import step
from cellab.spec import load_automaton, parse_automaton
from cellab.world import parse, population, render

ANT = load_automaton("langtons_ant")
CARS = load_automaton("traffic_speed")
PREDATOR = load_automaton("predator_prey")
SCHELLING = load_automaton("schelling")
SAND = load_automaton("falling_sand")
ECO = load_automaton("ecosystem")
RULE184 = load_automaton("traffic")


def run(automaton, rows, steps=1, seed=0):
    rng = np.random.default_rng(seed)
    world = parse(rows, automaton)
    for _ in range(steps):
        world = step(world, automaton, rng)
    return world


def show(automaton, rows, steps=1, seed=0):
    return render(run(automaton, rows, steps, seed), automaton)


def with_changes(automaton, **changes):
    """O copie a automatului cu alte valori, validată din nou."""
    from cellab.spec import dump_automaton

    return parse_automaton({**dump_automaton(automaton), **changes})


# --------------------------------------------------------------------------- #
# Lumea
# --------------------------------------------------------------------------- #
def test_agentul_ascunde_celula_si_primeste_atributele_initiale():
    world = parse([".A.", "..."], ANT)
    assert len(world.agents) == 1
    ant = world.agents[0]
    assert ant.pos == (0, 1) and ant.attrs == {"dir": "N"}
    assert world.cells.sum() == 0  # sub furnică e WHITE


def test_step_nu_modifica_lumea_primita():
    world = parse(["...", ".A.", "..."], ANT)
    before = world.copy()
    step(world, ANT)
    assert world == before


# --------------------------------------------------------------------------- #
# Langton's Ant
# --------------------------------------------------------------------------- #
def test_furnica_primii_4_pasi_fac_un_patrat():
    # pe alb: dreapta, vopsește negru, înainte -> după 4 pași revine în punctul de start
    start = [".....", ".....", "..A..", ".....", "....."]
    world = run(ANT, start, 4)
    assert render(world, ANT) == [".....", ".....", "..A#.", "..##.", "....."]
    assert world.agents[0].attrs["dir"] == "N"


def test_furnica_pe_negru_se_intoarce_la_stanga_si_albeste():
    world = run(ANT, ["...", "...", "..."], 0)
    world.cells[1, 1] = 1  # BLACK
    world.agents.append(parse(["...", ".A.", "..."], ANT).agents[0])
    world = step(world, ANT)
    assert world.cells[1, 1] == 0 and world.agents[0].pos == (1, 0)
    assert world.agents[0].attrs["dir"] == "W"


def test_furnica_dupa_500_de_pasi():
    world = run(ANT, ["." * 31] * 15 + ["." * 15 + "A" + "." * 15] + ["." * 31] * 15, 500)
    assert world.cells.sum() > 50 and len(world.agents) == 1


# --------------------------------------------------------------------------- #
# Trafic cu viteze (Nagel-Schreckenberg)
# --------------------------------------------------------------------------- #
def test_fara_frane_si_viteza_maxima_1_e_rule_184():
    actions = [
        {"do": "set", "attr": "speed", "value": "min(speed + 1, 1)"},
        {"do": "set", "attr": "speed", "value": "min(speed, gap())"},
        {"do": "move", "to": "forward", "steps": "speed"},
    ]
    simple = with_changes(CARS, agents={"CAR": {"attributes": {"dir": "E", "speed": 0},
                                                "actions": actions}})  # fmt: skip
    road = "..C.CC..C.CCC...C."
    for steps in range(8):
        cars = show(simple, road, steps)
        table = render(run(RULE184, road.replace("C", "#"), steps), RULE184)
        assert cars == table.replace("#", "C")


def test_masinile_nu_se_ciocnesc_si_nu_depasesc_viteza():
    world = run(CARS, "C.CC....C..CCC.C......C.C...", 0)
    rng = np.random.default_rng(1)
    for _ in range(30):
        world = step(world, CARS, rng)
        assert len(world.agents) == 10  # în 1D, două mașini într-o celulă ar însemna mai puține
        assert all(0 <= a.attrs["speed"] <= 5 for a in world.agents)


def test_masina_singura_accelereaza():
    no_brakes = with_changes(CARS)
    no_brakes.agents["CAR"].actions[2].if_ = "0"  # fără frânare aleatoare
    world = run(no_brakes, "C" + "." * 29, 3)
    assert world.agents[0].attrs["speed"] == 3 and world.agents[0].pos == (1 + 2 + 3,)


# --------------------------------------------------------------------------- #
# Predator-Prey
# --------------------------------------------------------------------------- #
def test_vulpea_mananca_iepurele_vecin():
    world = run(PREDATOR, ["FR"])  # iepurele n-are unde fugi
    assert population(world, PREDATOR)["RABBIT"] == 0
    fox = world.agents[0]
    assert fox.pos == (0, 1) and fox.attrs["energy"] == 6 + 2 - 1


def test_vulpea_fara_hrana_moare_cand_ramane_fara_energie():
    world = run(PREDATOR, ["......", "..F...", "......"], 5)
    assert population(world, PREDATOR)["FOX"] == 1
    world = run(PREDATOR, ["......", "..F...", "......"], 6)
    assert population(world, PREDATOR)["FOX"] == 0


def test_iepurele_se_inmulteste_o_data_la_3_generatii():
    counts = [population(run(PREDATOR, ["." * 9] * 4 + ["....R...."] + ["." * 9] * 4, n),
                         PREDATOR)["RABBIT"] for n in range(4)]  # fmt: skip
    assert counts == [1, 1, 1, 2]


# --------------------------------------------------------------------------- #
# Schelling
# --------------------------------------------------------------------------- #
def test_agent_multumit_nu_se_muta():
    rows = ["AA.", "AA.", "..."]
    assert show(SCHELLING, rows) == rows


def test_agent_nemultumit_se_muta():
    rows = ["BBB..", "BAB..", "BBB..", ".....", "....."]
    world = run(SCHELLING, rows)
    assert render(world, SCHELLING)[1][1] != "A"  # A era singur între B
    assert population(world, SCHELLING) == population(parse(rows, SCHELLING), SCHELLING)


def test_schelling_ajunge_la_o_stare_stabila():
    rng = np.random.default_rng(3)
    world = parse(["AB" * 5, "." * 10, "BA" * 5, "." * 10, "AB" * 5, "." * 10], SCHELLING)
    for _ in range(200):
        new = step(world, SCHELLING, rng)
        if new == world:  # toți mulțumiți: nimeni nu se mai mută
            break
        world = new
    assert step(world, SCHELLING, rng) == world


# --------------------------------------------------------------------------- #
# Falling Sand (. EMPTY, s SAND, ~ WATER, # ROCK)
# --------------------------------------------------------------------------- #
def test_nisipul_cade_iar_piatra_sta():
    assert show(SAND, [".s.", "...", "#.."]) == ["...", ".s.", "#.."]


def test_nisipul_blocat_cade_in_jos_stanga_apoi_dreapta():
    assert show(SAND, ["..s..", "..#.."]) == [".....", ".s#.."]
    assert show(SAND, ["..s..", ".##.."]) == [".....", ".##s."]
    assert show(SAND, ["..s..", ".###."]) == ["..s..", ".###."]


def test_o_coloana_de_nisip_cade_toata_odata():
    assert show(SAND, [".s.", ".s.", "...", "..."]) == ["...", ".s.", ".s.", "..."]


def test_apa_curge_lateral_cand_nu_poate_cadea():
    assert show(SAND, ["..~..", "#####"])[0] in (".~...", "...~.")


def test_nisipul_se_aseaza_si_nu_se_mai_schimba():
    rows = ["..sss..", "..sss..", ".......", ".......", "#######"]
    settled = show(SAND, rows, 10)
    assert show(SAND, settled, 5) == settled
    assert "".join(settled).count("s") == 6


# --------------------------------------------------------------------------- #
# Ecosystem (. EMPTY, g GRASS, R RABBIT, F FOX)
# --------------------------------------------------------------------------- #
def test_iepurele_mananca_iarba():
    no_growth = with_changes(ECO, cell_rules=[])
    world = run(no_growth, ["...", ".Rg", "..."])
    rabbit = world.agents[0]
    assert rabbit.pos == (1, 2) and rabbit.attrs["energy"] == 4 + 3 - 1
    assert world.cells.sum() == 0  # iarba a fost mâncată


def test_puiul_apare_pe_o_celula_cu_iarba():
    no_growth = with_changes(ECO, cell_rules=[])
    world = parse(["R...", "....", "..g.", "...."], no_growth)  # iarba nu e lângă iepure
    world.agents[0].attrs["energy"] = 20
    world = step(world, no_growth, np.random.default_rng(0))
    assert len(world.agents) == 2
    assert (2, 2) in {a.pos for a in world.agents}  # singura celulă cu iarbă


def test_iarba_creste_doar_langa_iarba_cu_probabilitate():
    sure = with_changes(
        ECO,
        cell_rules=[
            {
                "from": "EMPTY",
                "to": "GRASS",
                "probability": 1.0,
                "when": [{"count": "GRASS", "op": "gte", "value": 1}],
            }
        ],
    )
    world = run(sure, ["g....", ".....", ".....", ".....", "....R"])
    assert world.cells[1, 1] == 1 and world.cells[2, 2] == 0


# --------------------------------------------------------------------------- #
# Validare
# --------------------------------------------------------------------------- #
def agents(**species):
    return {"kind": "agents", "name": "T", "cells": ["EMPTY", "WALL"], "agents": species}


@pytest.mark.parametrize(
    "species, message",
    [
        ({"X": {"actions": [{"do": "turn", "dir": "left"}]}}, "cere atributul 'dir'"),
        ({"X": {"actions": [{"do": "paint", "cell": "LAVA"}]}}, "'LAVA' nu e o stare"),
        ({"X": {"actions": [{"do": "set", "attr": "hp", "value": "1"}]}}, "'hp' nu e declarat"),
        ({"X": {"actions": [{"do": "move", "to": "up"}]}}, "direcție necunoscută"),
        ({"X": {"actions": [{"do": "move", "to": "forward"}]}}, "cere atributul 'dir'"),
        ({"X": {"actions": [{"do": "eat", "food": "PIZZA"}]}}, "nici celulă, nici agent"),
        ({"X": {"actions": [{"do": "die", "if": "energy < 0"}]}}, "nume necunoscut 'energy'"),
        ({"X": {"attributes": {"dir": "UP"}}}, "'dir' trebuie"),
        ({"X": {"attributes": {"pos": 3}}}, "rezervate"),
        ({"EMPTY": {}}, "și stare de celulă, și tip de agent"),
    ],
)
def test_agent_gresit_e_respins(species, message):
    with pytest.raises(ValidationError, match=message):
        parse_automaton(agents(**species))


def test_agent_nou_doar_din_json():
    # „un robot merge înainte; în fața unui perete se întoarce la dreapta”
    robot = parse_automaton({
        **agents(R={"attributes": {"dir": "E"},
                    "actions": [{"do": "move", "to": "forward",
                                 "else": [{"do": "turn", "dir": "right"}]}]}),
        "boundary": "fixed", "symbols": ".#R",
    })  # fmt: skip
    world = run(robot, ["R..", "...", "..."], 3)  # E, E, perete -> se întoarce spre S
    assert world.agents[0].pos == (0, 2) and world.agents[0].attrs["dir"] == "S"
    assert render(step(world, robot), robot) == ["...", "..R", "..."]


def test_agentworld_din_grila_si_inapoi():
    world = parse(["RF.", ".R."], PREDATOR)
    assert isinstance(world, AgentWorld)
    assert render(world, PREDATOR) == ["RF.", ".R."]
