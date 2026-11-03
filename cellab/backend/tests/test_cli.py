"""Interfața în linia de comandă (cli.py)."""

import pytest

from cellab import cli, storage


@pytest.fixture(autouse=True)
def results_in_tmp(tmp_path, monkeypatch):
    """Simulările salvate în teste merg într-un folder temporar, nu în results/."""
    monkeypatch.setattr(storage, "RESULTS_DIR", tmp_path)
    return tmp_path


def test_list(capsys):
    assert cli.main(["list"]) == 0
    out = capsys.readouterr().out
    assert "game_of_life" in out and "rule_30" in out


def test_run_afiseaza_generatiile(capsys):
    assert cli.main(["run", "blinker"]) == 0
    out = capsys.readouterr().out
    assert "generația 4" in out and ".###." in out


def test_run_save_apoi_resume(results_in_tmp, capsys):
    assert cli.main(["run", "glider", "--save", "planor"]) == 0
    assert (results_in_tmp / "planor.json").is_file()
    capsys.readouterr()

    assert cli.main(["resume", "planor", "--steps", "3"]) == 0
    out = capsys.readouterr().out
    assert "Încărcat: generația 8" in out and "generația 11" in out


def test_eroare_fara_crash(capsys):
    assert cli.main(["run", "nu_exista"]) == 1
    assert "Eroare" in capsys.readouterr().err


def test_mesajul_de_validare_e_scurt(tmp_path, capsys):
    exp = tmp_path / "e.json"
    exp.write_text('{"automaton": "game_of_life", "generations": -1, '
                   '"initial": {"type": "manual", "rows": ["#"]}}', encoding="utf-8")  # fmt: skip
    assert cli.main(["run", str(exp)]) == 1
    err = capsys.readouterr().err
    assert err.startswith("Eroare: generations:") and "pydantic" not in err
