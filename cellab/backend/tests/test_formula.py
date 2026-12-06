"""Limbajul de formule (formula.py): calcule corecte și construcții interzise respinse."""

import numpy as np
import pytest

from cellab.formula import Formula, FormulaError

XY = frozenset({"x", "y"})


def calc(text, **env):
    return Formula(text, frozenset(env) | XY).evaluate(env)


def test_aritmetica_si_precedenta():
    assert calc("x + 2 * y", x=1, y=3) == 7
    assert calc("(x + y) / 2", x=1, y=2) == 1.5
    assert calc("x // 2 + x % 2 + 2 ** 3", x=7) == 12


def test_comparatiile_dau_1_sau_0_si_se_pot_aduna():
    assert calc("(x >= 4) + (y >= 4)", x=5, y=7) == 2
    assert calc("1 < x < 3", x=2) == 1
    assert calc("1 < x < 3", x=3) == 0


def test_logica_si_if():
    assert calc("x > 0 and y > 0", x=1, y=0) == 0
    assert calc("x > 0 or y > 0", x=1, y=0) == 1
    assert calc("not x", x=0) == 1
    assert calc("10 if x > 1 else 20", x=5) == 10


def test_functii_matematice():
    assert calc("min(x + 1, 5)", x=7) == 5
    assert calc("max(x - 1, 0)", x=0) == 0
    assert calc("abs(x) + floor(2.7) + ceil(2.1) + round(2.5)", x=-1) == 1 + 2 + 3 + 2


def test_matrici_toate_celulele_deodata():
    x = np.array([[0, 5], [3, 9]])
    result = calc("x - 4 * (x >= 4)", x=x)
    np.testing.assert_array_equal(result, [[0, 1], [3, 5]])


def test_impartirea_la_zero_nu_opreste_simularea():
    assert calc("x / y < 1", x=1, y=0) == 0  # 1/0 = infinit


def test_functii_date_la_evaluare():
    f = Formula("count(FOX) + gap()", frozenset(), (("gap", 0),), (("count", frozenset({"FOX"})),))
    assert f.evaluate({"count": lambda name: {"FOX": 2}[name], "gap": lambda: 3}) == 5


@pytest.mark.parametrize(
    "text, message",
    [
        ("z + 1", "nume necunoscut 'z'"),
        ("__import__('os')", "funcție necunoscută"),
        ("x.__class__", "nu e permisă"),
        ("[x for x in y]", "nu e permisă"),
        ("lambda: 1", "nu e permisă"),
        ("'text'", "nu e permisă"),
        ("x +", "nu se poate citi"),
        ("min()", "argumente"),
        ("abs(x, y)", "argumente"),
        ("x @ y", "nu e permis"),
    ],
)
def test_constructii_respinse(text, message):
    with pytest.raises(FormulaError, match=message):
        Formula(text, XY)


def test_argumentul_unei_functii_de_nume_e_verificat():
    with pytest.raises(FormulaError, match="cere un nume dintre: FOX"):
        Formula("count(WOLF)", frozenset(), (), (("count", frozenset({"FOX"})),))
