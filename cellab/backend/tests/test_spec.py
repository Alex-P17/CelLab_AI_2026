"""Descrierea automatelor (spec.py): fișierele sunt valide, iar greșelile sunt prinse."""

import pytest
from pydantic import ValidationError

from cellab.spec import (
    RuleAutomaton,
    TableAutomaton,
    list_automata,
    load_automaton,
    parse_automaton,
)


@pytest.mark.parametrize("name", list_automata())
def test_fiecare_automat_din_folder_e_valid(name):
    assert load_automaton(name).name


def test_kind_alege_automatul_general():
    assert isinstance(load_automaton("game_of_life"), RuleAutomaton)
    assert isinstance(load_automaton("rule_30"), TableAutomaton)


def test_automat_inexistent():
    with pytest.raises(ValueError, match="nu există"):
        load_automaton("nu_exista")


# --------------------------------------------------------------------------- #
# Reguli locale: validare
# --------------------------------------------------------------------------- #
def rule(**overrides) -> dict:
    data = {
        "kind": "rule",
        "name": "Test",
        "states": ["DEAD", "ALIVE"],
        "rules": [{"from": "DEAD", "to": "ALIVE",
                   "when": [{"count": "ALIVE", "op": "eq", "value": 3}]}],
    }  # fmt: skip
    data.update(overrides)
    return data


def test_valori_implicite():
    a = parse_automaton(rule())
    assert a.neighborhood == "moore" and a.boundary == "wrap"


def test_stare_nedeclarata():
    with pytest.raises(ValidationError, match="'ZOMBIE' nu e declarată"):
        parse_automaton(rule(rules=[{"from": "DEAD", "to": "ZOMBIE"}]))


def test_stare_nedeclarata_in_conditie():
    bad = rule(rules=[{"from": "DEAD", "to": "ALIVE",
                       "when": [{"count": "ZOMBIE", "op": "eq", "value": 1}]}])  # fmt: skip
    with pytest.raises(ValidationError, match="nu e declarată"):
        parse_automaton(bad)


def test_numar_imposibil_de_vecini():
    bad = rule(neighborhood="von_neumann",
               rules=[{"from": "DEAD", "to": "ALIVE",
                       "when": [{"count": "ALIVE", "op": "eq", "value": 5}]}])  # fmt: skip
    with pytest.raises(ValidationError, match="imposibil"):
        parse_automaton(bad)


def test_stari_duplicate():
    with pytest.raises(ValidationError, match="unice"):
        parse_automaton(rule(states=["DEAD", "DEAD"]))


def test_camp_scris_gresit_e_respins():
    with pytest.raises(ValidationError):
        parse_automaton(rule(neighbourhood="moore"))


def test_operatorul_in_cere_lista():
    bad = rule(rules=[{"from": "DEAD", "to": "ALIVE",
                       "when": [{"count": "ALIVE", "op": "in", "value": 3}]}])  # fmt: skip
    with pytest.raises(ValidationError, match="listă"):
        parse_automaton(bad)


def test_kind_necunoscut():
    with pytest.raises(ValidationError):
        parse_automaton({"kind": "magic", "name": "x"})


# --------------------------------------------------------------------------- #
# Tabel 1D: validare
# --------------------------------------------------------------------------- #
def test_rule_30_corespunde_tabelului_din_enunt():
    lookup = load_automaton("rule_30").lookup()
    enunt = {"111": 0, "110": 0, "101": 0, "100": 1, "011": 1, "010": 1, "001": 1, "000": 0}
    for pattern, value in enunt.items():
        assert lookup[int(pattern, 2)] == value


def test_tabel_explicit_echivalent_cu_numarul_regulii():
    # traffic.json e scris ca tabel explicit; trebuie să fie exact Rule 184
    by_number = parse_automaton({"kind": "table", "name": "x", "rule_number": 184})
    assert load_automaton("traffic").lookup() == by_number.lookup()


def test_tabel_fara_regula():
    with pytest.raises(ValidationError, match="exact unul"):
        parse_automaton({"kind": "table", "name": "x"})


def test_tabel_incomplet():
    with pytest.raises(ValidationError, match="000"):
        parse_automaton({"kind": "table", "name": "x", "table": {"111": 1}})


# --------------------------------------------------------------------------- #
# Extensiile regulilor locale și simbolurile
# --------------------------------------------------------------------------- #
def test_kind_pentru_toate_automatele_generale():
    from cellab.spec import AgentAutomaton, FieldAutomaton

    assert isinstance(load_automaton("sandpile"), FieldAutomaton)
    assert isinstance(load_automaton("langtons_ant"), AgentAutomaton)


def test_comparatie_cu_alta_stare_trebuie_declarata():
    bad = rule(rules=[{"from": "DEAD", "to": "ALIVE",
                       "when": [{"count": "ALIVE", "op": "gt", "value": "ZOMBIE"}]}])  # fmt: skip
    with pytest.raises(ValidationError, match="'ZOMBIE' nu e declarată"):
        parse_automaton(bad)


def test_per_neighbor_fara_probabilitate():
    bad = rule(rules=[{"from": "DEAD", "to": "ALIVE", "per_neighbor": "ALIVE"}])
    with pytest.raises(ValidationError, match="doar împreună cu 'probability'"):
        parse_automaton(bad)


def test_probabilitate_in_afara_intervalului():
    with pytest.raises(ValidationError):
        parse_automaton(rule(rules=[{"from": "DEAD", "to": "ALIVE", "probability": 1.5}]))


@pytest.mark.parametrize("symbols", ["A", "ABC", "AA", "A "])
def test_simboluri_gresite(symbols):
    with pytest.raises(ValidationError, match="symbols"):
        parse_automaton(rule(symbols=symbols))
