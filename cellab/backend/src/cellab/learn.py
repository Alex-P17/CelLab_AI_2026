"""Livrabilul 3: o rețea neuronală învață regula unui automat din setul de date.

Sarcina: primind generația t, rețeaua prezice generația t + 1, celulă cu celulă
(clasificare: în ce stare va fi fiecare celulă).

Ca să arătăm că rețeaua a ÎNVĂȚAT regula, nu doar a memorat exemplele, comparăm:

    copy       - referință fără învățare: „nimic nu se schimbă”
    mlp        - rețea densă care vede toată grila deodată, fără noțiunea de vecin;
                 poate memora orice, deci arată cum arată „doar memorare”
    cnn        - rețea convoluțională care vede doar vecinătatea 3×3 a fiecărei
                 celule și aplică aceleași ponderi peste tot, la fel ca regula

și le testăm pe date pe care nu le-au văzut (vezi dataset.py), pe toate cele
2^9 = 512 vecinătăți posibile și pe simulări lungi în care rețeaua își folosește
propriile predicții (rollout).
"""

from __future__ import annotations

import copy
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

from cellab.dataset import Split, random_board, rule_automaton
from cellab.engines import step
from cellab.spec import Boundary, RuleAutomaton

RESULTS_DIR = Path(__file__).resolve().parents[2] / "results" / "learn"


# --------------------------------------------------------------------------- #
# Modelele
# --------------------------------------------------------------------------- #
def one_hot_padded(x: torch.Tensor, k: int, boundary: Boundary) -> torch.Tensor:
    """(B, H, W) indici de stare -> (B, k, H + 2, W + 2), bordat după regula de margine."""
    padded = F.pad(
        x[:, None].float(),
        (1, 1, 1, 1),
        mode="circular" if boundary == Boundary.WRAP else "constant",
    )  # la "fixed": în afara grilei e starea 0, ca în simulator
    return F.one_hot(padded[:, 0].long(), k).permute(0, 3, 1, 2).float()


class LocalCNN(nn.Module):
    """Convoluție 3×3, apoi două straturi 1×1: fiecare celulă vede doar vecinii ei,
    iar aceleași ponderi se aplică în toate celulele. Funcționează pe orice dimensiune."""

    def __init__(self, k: int, boundary: Boundary, hidden: int = 16) -> None:
        super().__init__()
        self.k, self.boundary = k, boundary
        self.net = nn.Sequential(
            nn.Conv2d(k, hidden, kernel_size=3),
            nn.ReLU(),
            nn.Conv2d(hidden, hidden, kernel_size=1),
            nn.ReLU(),
            nn.Conv2d(hidden, k, kernel_size=1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(one_hot_padded(x, self.k, self.boundary))  # (B, k, H, W)


class GlobalMLP(nn.Module):
    """Rețea densă: toată grila intră deodată, fiecare celulă de ieșire depinde de toate.
    Nu știe ce e un vecin; merge doar pe dimensiunea pe care a fost antrenată."""

    def __init__(self, k: int, size: int, hidden: int = 1024) -> None:
        super().__init__()
        self.k, self.size = k, size
        n = size * size * k
        self.net = nn.Sequential(
            nn.Linear(n, hidden), nn.ReLU(), nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, n),
        )  # fmt: skip

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        b, h, w = x.shape
        if (h, w) != (self.size, self.size):
            raise ValueError(f"MLP-ul merge doar pe grile {self.size}×{self.size}")
        out = self.net(F.one_hot(x.long(), self.k).float().flatten(1))
        return out.view(b, h, w, self.k).permute(0, 3, 1, 2)


# --------------------------------------------------------------------------- #
# Antrenare și predicție
# --------------------------------------------------------------------------- #
@dataclass
class TrainConfig:
    steps: int = 1500  # pași de optimizare
    batch: int = 32  # grile pe pas
    lr: float = 1e-2
    eval_every: int = 100  # la câți pași se măsoară eroarea pe validare
    seed: int = 0
    keep_best: bool = True  # păstrează modelul cu cea mai mică eroare pe validare


def _tensors(split: Split) -> tuple[torch.Tensor, torch.Tensor]:
    return torch.from_numpy(split.x.astype(np.int64)), torch.from_numpy(split.y.astype(np.int64))


def train(model: nn.Module, train_split: Split, val: Split, cfg: TrainConfig) -> list[dict]:
    """Adam + entropie încrucișată. Cu `keep_best`, se păstrează modelul cu cea mai mică
    eroare pe validare; altfel, cel de la final."""
    x, y = _tensors(train_split)
    vx, vy = _tensors(val)
    gen = torch.Generator().manual_seed(cfg.seed)
    opt = torch.optim.Adam(model.parameters(), lr=cfg.lr)
    best_loss, best_state, history = float("inf"), copy.deepcopy(model.state_dict()), []
    for s in range(1, cfg.steps + 1):
        idx = torch.randint(len(x), (min(cfg.batch, len(x)),), generator=gen)
        loss = F.cross_entropy(model(x[idx]), y[idx])
        opt.zero_grad()
        loss.backward()
        opt.step()
        if s % cfg.eval_every == 0 or s == cfg.steps:
            with torch.no_grad():
                val_loss = F.cross_entropy(model(vx), vy).item()
            history.append({"step": s, "train_loss": loss.item(), "val_loss": val_loss})
            if val_loss < best_loss:
                best_loss, best_state = val_loss, copy.deepcopy(model.state_dict())
    if cfg.keep_best:
        model.load_state_dict(best_state)
    return history


@torch.no_grad()
def predict(model: nn.Module, x: np.ndarray, batch: int = 256) -> np.ndarray:
    """Starea cea mai probabilă pentru fiecare celulă."""
    model.eval()
    out = [
        model(torch.from_numpy(x[i : i + batch].astype(np.int64))).argmax(1).numpy()
        for i in range(0, len(x), batch)
    ]
    model.train()
    return np.concatenate(out).astype(np.uint8)


def metrics(pred: np.ndarray, x: np.ndarray, y: np.ndarray) -> dict[str, float | None]:
    """cell    - proporția celulelor prezise corect
    changed - la fel, dar doar pentru celulele care își schimbă starea (partea grea)
    board   - proporția grilelor prezise corect în întregime
    """
    correct = pred == y
    changed = x != y
    return {
        "cell": float(correct.mean()),
        "changed": float(correct[changed].mean()) if changed.any() else None,
        "board": float(correct.reshape(len(y), -1).all(1).mean()),
    }


# --------------------------------------------------------------------------- #
# Teste de generalizare dincolo de seturile de date
# --------------------------------------------------------------------------- #
def distinct_neighborhoods(board: np.ndarray, k: int, boundary: Boundary) -> int:
    """Câte vecinătăți 3×3 diferite conține o grilă (adică ce a putut vedea rețeaua)."""
    padded = np.pad(
        board.astype(np.int64), 1, mode="wrap" if boundary == Boundary.WRAP else "constant"
    )
    h, w = board.shape
    codes = sum(
        padded[1 + dr : 1 + dr + h, 1 + dc : 1 + dc + w] * k ** (3 * (dr + 1) + dc + 1)
        for dr in (-1, 0, 1)
        for dc in (-1, 0, 1)
    )
    return len(np.unique(codes))


def neighborhood_test(model: nn.Module, automaton: RuleAutomaton, limit: int = 20000) -> dict:
    """Toate vecinătățile 3×3 posibile (k^9; peste `limit`, un eșantion aleator):
    rețeaua dă starea corectă pentru celula din centru?"""
    k = len(automaton.states)
    total = k**9
    if total <= limit:
        codes = np.arange(total)
    else:
        codes = np.random.default_rng(0).choice(total, size=limit, replace=False)
    digits = (codes[:, None] // k ** np.arange(9)[::-1]) % k
    boards = digits.reshape(-1, 3, 3).astype(np.int32)
    truth = np.array([step(b, automaton)[1, 1] for b in boards])
    pred = predict(model, boards)[:, 1, 1]
    correct = int((pred == truth).sum())
    return {"tested": len(boards), "possible": int(total), "correct": correct}


def rollout_test(
    model: nn.Module, automaton: RuleAutomaton, boards: int = 20, size: int = 64,
    steps: int = 100, seed: int = 123,
) -> dict:  # fmt: skip
    """Rețeaua rulează singură `steps` generații, pornind de la grile noi, folosindu-și
    propriile predicții. O singură greșeală s-ar propaga, deci e un test sever."""
    rng = np.random.default_rng(seed)
    first_errors = []
    for _ in range(boards):
        truth = random_board(automaton, size, rng.uniform(0.2, 0.5), rng)
        guess = truth.astype(np.uint8)
        first_error = None
        for t in range(1, steps + 1):
            truth = step(truth, automaton)
            guess = predict(model, guess[None])[0]
            if first_error is None and not np.array_equal(guess, truth):
                first_error = t
                break
        first_errors.append(first_error)
    perfect = sum(e is None for e in first_errors)
    return {"boards": boards, "size": size, "steps": steps, "perfect": perfect,
            "first_errors": first_errors}  # fmt: skip


# --------------------------------------------------------------------------- #
# Experimentul complet
# --------------------------------------------------------------------------- #
@dataclass
class ExperimentConfig:
    cnn: TrainConfig
    mlp: TrainConfig
    cnn_seeds: int = 5  # de câte ori se antrenează CNN-ul, cu inițializări diferite
    curve_sizes: tuple[int, ...] = (4, 6, 8, 12, 16, 32)  # o singură grilă, size × size
    curve_seeds: int = 3
    rollout_boards: int = 20
    rollout_steps: int = 100


# MLP-ul e antrenat până își știe perfect datele de antrenare (fără oprire după
# validare): arată cum arată un model care memorează.
FULL = ExperimentConfig(
    cnn=TrainConfig(),
    mlp=TrainConfig(steps=3000, lr=1e-3, keep_best=False),
)
QUICK = ExperimentConfig(  # pentru teste: aceeași procedură, mult mai mică
    cnn=TrainConfig(steps=300),
    mlp=TrainConfig(steps=100, lr=1e-3, keep_best=False),
    cnn_seeds=2, curve_sizes=(8, 16), curve_seeds=1, rollout_boards=3, rollout_steps=10,
)  # fmt: skip


def _single_board(split: Split, index: int, size: int, automaton: RuleAutomaton) -> Split:
    """O singură grilă size × size, decupată dintr-o grilă de antrenare. Generația
    următoare se recalculează, pentru că pe grila mică marginea e alta."""
    x = split.x[index, :size, :size].astype(np.int32)
    return Split(split.spec, x[None].astype(np.uint8), step(x, automaton)[None].astype(np.uint8))


def run_experiment(
    name: str, splits: dict[str, Split], cfg: ExperimentConfig = FULL, log=print
) -> tuple[dict[str, Any], LocalCNN]:
    automaton = rule_automaton(name)
    k, boundary = len(automaton.states), automaton.boundary
    tr, val = splits["train"], splits["val"]
    tests = {n: s for n, s in splits.items() if n not in ("train", "val")}
    report: dict[str, Any] = {"automaton": name, "states": automaton.states}

    # 1. CNN, de mai multe ori: cât de sigur învață?
    runs = []
    for seed in range(cfg.cnn_seeds):
        torch.manual_seed(seed)
        model = LocalCNN(k, boundary)
        start = time.perf_counter()
        history = train(model, tr, val, TrainConfig(**{**asdict(cfg.cnn), "seed": seed}))
        val_loss = min(h["val_loss"] for h in history)
        test = metrics(predict(model, tests["test_same"].x), tests["test_same"].x,
                       tests["test_same"].y)  # fmt: skip
        runs.append({"seed": seed, "val_loss": val_loss, "seconds": time.perf_counter() - start,
                     "test_same": test, "history": history, "model": model})  # fmt: skip
        log(f"CNN seed {seed}: val_loss {val_loss:.5f}, test_same board {test['board']:.3f}")
    best = min(runs, key=lambda r: r["val_loss"])  # alegerea se face DOAR după validare
    cnn: LocalCNN = best["model"]
    report["cnn_runs"] = [{k: v for k, v in r.items() if k != "model"} for r in runs]
    report["cnn_chosen_seed"] = best["seed"]
    report["cnn_parameters"] = sum(p.numel() for p in cnn.parameters())

    # 2. MLP-ul de control, pe aceleași date
    torch.manual_seed(0)
    mlp = GlobalMLP(k, tr.spec.size)
    report["mlp_history"] = train(mlp, tr, val, cfg.mlp)
    report["mlp_parameters"] = sum(p.numel() for p in mlp.parameters())
    log("MLP antrenat")

    # 3. Toate modelele pe toate părțile setului de date
    table = {}
    for split_name, split in {"train": tr, **tests}.items():
        row = {"copy": metrics(split.x, split.x, split.y),
               "cnn": metrics(predict(cnn, split.x), split.x, split.y)}  # fmt: skip
        if split.spec.size == tr.spec.size:
            row["mlp"] = metrics(predict(mlp, split.x), split.x, split.y)
        table[split_name] = row
    report["results"] = table
    report["splits"] = {n: s.spec.description for n, s in splits.items()}

    # 4. Vecinătățile posibile și simulări lungi
    report["neighborhoods"] = neighborhood_test(cnn, automaton)
    report["rollout"] = rollout_test(
        cnn, automaton, boards=cfg.rollout_boards, steps=cfg.rollout_steps
    )
    log("teste de generalizare gata")

    # 5. Curba de învățare: CNN-ul antrenat pe O SINGURĂ grilă, din ce în ce mai mare.
    #    Grila mică nu conține toate vecinătățile posibile: răspunde corect și la
    #    cele pe care nu le-a văzut niciodată?
    curve = []
    for size in cfg.curve_sizes:
        for seed in range(cfg.curve_seeds):
            single = _single_board(tr, seed, size, automaton)
            torch.manual_seed(seed)
            model = LocalCNN(k, boundary)
            train(model, single, val, TrainConfig(**{**asdict(cfg.cnn), "seed": seed}))
            m = metrics(predict(model, tests["test_same"].x), tests["test_same"].x,
                        tests["test_same"].y)  # fmt: skip
            nt = neighborhood_test(model, automaton)
            curve.append({
                "size": size, "seed": seed,
                "seen": distinct_neighborhoods(single.x[0], k, boundary),
                "neighborhoods_correct": nt["correct"], "neighborhoods_tested": nt["tested"],
                **m,
            })  # fmt: skip
        log(f"curba de învățare: grilă {size}×{size}")
    report["learning_curve"] = curve
    return report, cnn


# --------------------------------------------------------------------------- #
# Raportul
# --------------------------------------------------------------------------- #
def _pct(v: float | None) -> str:
    return "—" if v is None else f"{100 * v:.2f}%"


def format_report(r: dict[str, Any]) -> str:
    lines = [
        f"# Rețeaua neuronală pe {r['automaton']}",
        "",
        (
            "Sarcina: din generația t, prezice generația t + 1. "
            "`cell` = celule corecte, `changed` = corecte dintre cele care își schimbă "
            "starea, `board` = grile corecte în întregime."
        ),
        "",
        "## Rezultate (seturile `test_*` nu au fost văzute la antrenare)",
        "",
        "| Set | Ce verifică | Model | cell | changed | board |",
        "|---|---|---|---|---|---|",
    ]
    for split, row in r["results"].items():
        for model in ("copy", "mlp", "cnn"):
            if model not in row:
                continue
            m = row[model]
            lines.append(
                f"| `{split}` | {r['splits'][split]} | {model} | {_pct(m['cell'])} | "
                f"{_pct(m['changed'])} | {_pct(m['board'])} |"
            )
    n = r["neighborhoods"]
    ro = r["rollout"]
    errors = [e for e in ro["first_errors"] if e is not None]
    lines += [
        "",
        "## Toate vecinătățile posibile",
        (
            f"CNN-ul dă starea corectă pentru **{n['correct']} din {n['tested']}** "
            f"vecinătăți 3×3 (din {n['possible']} posibile)."
        ),
        "",
        "## Simulare lungă cu propriile predicții",
        f"{ro['boards']} grile noi {ro['size']}×{ro['size']}, {ro['steps']} generații: "
        f"**{ro['perfect']} din {ro['boards']}** identice cu simulatorul la fiecare pas."
        + (f" Prima greșeală (la celelalte): generațiile {errors}." if errors else ""),
        "",
        "## Cât de sigur învață CNN-ul (inițializări diferite)",
        "",
        "| seed | val_loss | test_same board | secunde |",
        "|---|---|---|---|",
    ]
    for run in r["cnn_runs"]:
        chosen = " (ales)" if run["seed"] == r["cnn_chosen_seed"] else ""
        lines.append(
            f"| {run['seed']}{chosen} | {run['val_loss']:.6f} | "
            f"{_pct(run['test_same']['board'])} | {run['seconds']:.1f} |"
        )
    lines += [
        "",
        "## Curba de învățare: CNN antrenat pe o singură grilă",
        "",
        (
            "`văzute` = câte vecinătăți diferite conținea grila de antrenare; "
            "`corecte` = pentru câte dintre toate vecinătățile posibile răspunde corect."
        ),
        "",
        "| grilă | seed | vecinătăți văzute | vecinătăți corecte | test_same cell | board |",
        "|---|---|---|---|---|---|",
    ]
    for c in r["learning_curve"]:
        lines.append(
            f"| {c['size']}×{c['size']} | {c['seed']} | {c['seen']} | "
            f"{c['neighborhoods_correct']} / {c['neighborhoods_tested']} | "
            f"{_pct(c['cell'])} | {_pct(c['board'])} |"
        )
    lines += [
        "",
        f"Parametri: CNN {r['cnn_parameters']}, MLP {r['mlp_parameters']}.",
    ]
    return "\n".join(lines) + "\n"


def save_report(report: dict[str, Any], model: LocalCNN, folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (folder / "report.md").write_text(format_report(report), encoding="utf-8")
    torch.save(model.state_dict(), folder / "cnn.pt")
    return folder


# --------------------------------------------------------------------------- #
# Demonstrația: rețeaua salvată, pe grile noi
# --------------------------------------------------------------------------- #
def model_path(name: str) -> Path:
    return RESULTS_DIR / name / "cnn.pt"


def load_model(name: str, path: Path | None = None) -> LocalCNN:
    """Rețeaua salvată de `cellab learn` (implicit results/learn/<automat>/cnn.pt)."""
    automaton = rule_automaton(name)
    path = path or model_path(name)
    if not path.is_file():
        raise ValueError(f"rețeaua nu există: {path} (antrenați-o cu `cellab learn {name}`)")
    model = LocalCNN(len(automaton.states), automaton.boundary)
    model.load_state_dict(torch.load(path, weights_only=True))
    model.eval()
    return model


def new_board(
    automaton: RuleAutomaton, rows: int, cols: int, density: float, rng: np.random.Generator
) -> np.ndarray:
    """Grilă aleatoare rows × cols; celulele sunt nenule cu probabilitatea `density`."""
    alive = rng.random((rows, cols)) < density
    states = rng.integers(1, len(automaton.states), size=(rows, cols))
    return np.where(alive, states, 0).astype(np.int32)


def side_by_side(
    model: nn.Module, automaton: RuleAutomaton, board: np.ndarray, generations: int
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Rețeaua și simulatorul pornesc de la aceeași grilă. Rețeaua își folosește
    propriile predicții: (predicția rețelei, simulatorul) pentru fiecare generație."""
    cnn, sim = board.astype(np.uint8), board.astype(np.int32)
    out = []
    for _ in range(generations):
        sim = step(sim, automaton)
        cnn = predict(model, cnn[None])[0]
        out.append((cnn, sim.astype(np.uint8)))
    return out
