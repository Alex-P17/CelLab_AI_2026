"""Rețeaua neuronală (learn.py): experimentul complet, în varianta scurtă."""

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from cellab import learn
from cellab.dataset import SplitSpec, build_dataset
from cellab.spec import load_automaton

LIFE = load_automaton("game_of_life")
SPLITS = [
    SplitSpec("train", "antrenare", 40, 16, (0.1, 0.6)),
    SplitSpec("val", "validare", 10, 16, (0.1, 0.6)),
    SplitSpec("test_same", "aceeași distribuție", 20, 16, (0.1, 0.6)),
    SplitSpec("test_large", "mai mari", 2, 40, (0.1, 0.6)),
]


@pytest.fixture(scope="module")
def experiment():
    splits = build_dataset("game_of_life", seed=0, splits=SPLITS)
    return learn.run_experiment("game_of_life", splits, learn.QUICK, log=lambda _: None)


def test_cnn_invata_regula_si_generalizeaza(experiment):
    report, _ = experiment
    assert report["results"]["test_same"]["cnn"]["board"] == 1.0
    assert report["results"]["test_large"]["cnn"]["board"] == 1.0  # altă dimensiune
    assert report["neighborhoods"]["correct"] == 512


def test_mlp_nu_se_aplica_pe_alta_dimensiune(experiment):
    report, _ = experiment
    assert "mlp" in report["results"]["test_same"]
    assert "mlp" not in report["results"]["test_large"]


def test_raportul_se_scrie(experiment, tmp_path):
    report, model = experiment
    folder = learn.save_report(report, model, tmp_path / "out")
    text = (folder / "report.md").read_text(encoding="utf-8")
    assert "512 din 512" in text and (folder / "cnn.pt").is_file()


def test_metrici():
    x = np.array([[[0, 1], [1, 0]]])
    y = np.array([[[1, 1], [1, 0]]])
    assert learn.metrics(x, x, y) == {"cell": 0.75, "changed": 0.0, "board": 0.0}
    assert learn.metrics(y, x, y) == {"cell": 1.0, "changed": 1.0, "board": 1.0}


def test_vecinatati_distincte():
    assert learn.distinct_neighborhoods(np.zeros((5, 5)), 2, LIFE.boundary) == 1
    board = np.zeros((5, 5))
    board[2, 2] = 1
    assert learn.distinct_neighborhoods(board, 2, LIFE.boundary) == 10  # 9 cu celula + 1 fără


def test_cnn_cu_margine_fixed_si_3_stari():
    brain = load_automaton("brians_brain").model_copy(update={"boundary": "fixed"})
    model = learn.LocalCNN(3, brain.boundary)
    out = model(torch.zeros((2, 5, 7), dtype=torch.long))
    assert out.shape == (2, 3, 5, 7)


def test_predict_retea_antrenata_fara_greseli(experiment, tmp_path, capsys):
    from cellab import cli

    _, model = experiment
    torch.save(model.state_dict(), tmp_path / "cnn.pt")
    args = ["predict", "game_of_life", "--model", str(tmp_path / "cnn.pt"), "--seed", "5"]
    assert cli.main([*args, "--generations", "8", "--boards", "3"]) == 0
    out = capsys.readouterr().out
    assert "seed 5" in out and "Toate cele 8 generații: identice cu simulatorul." in out
    assert "3 din 3 identice" in out


def test_predict_marcheaza_celulele_gresite(tmp_path, capsys):
    from cellab import cli

    torch.manual_seed(0)
    torch.save(learn.LocalCNN(2, LIFE.boundary).state_dict(), tmp_path / "cnn.pt")  # neantrenat
    args = ["predict", "game_of_life", "--model", str(tmp_path / "cnn.pt"), "--seed", "5"]
    assert cli.main(args) == 0
    out = capsys.readouterr().out
    assert "X" in out and "Prima diferență: generația 1." in out


def test_predict_fara_retea_antrenata(tmp_path, capsys):
    from cellab import cli

    assert cli.main(["predict", "game_of_life", "--model", str(tmp_path / "lipsa.pt")]) == 1
    assert "cellab learn game_of_life" in capsys.readouterr().err
