"""Interfața în linia de comandă:  uv run cellab <comandă>

list                                automatele, experimentele, simulările salvate
run <experiment> [--save NUME]      rulează un experiment și afișează generațiile
resume <NUME> --steps N             încarcă o simulare salvată și o continuă
dataset <AUTOMAT> [--seed N]        construiește setul de date (Livrabilul 3)
learn <AUTOMAT> [--quick]           antrenează și evaluează rețeaua neuronală
predict <AUTOMAT> --seed N          rețeaua antrenată vs. simulatorul, pe grile noi
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from cellab.experiment import EXPERIMENTS_DIR, Run, advance, load_experiment, simulate
from cellab.spec import list_automata
from cellab.storage import list_runs, load_run, save_run
from cellab.world import legend, population, render


def show(run: Run, generations: list[int]) -> None:
    a = run.automaton
    print(f"Automat: {a.name} [{a.kind}]   Legendă: {legend(a)}")
    for g in generations:
        world = run.stored[g]
        counts = ", ".join(f"{s}: {n}" for s, n in population(world, a).items())
        print(f"--- generația {g} ---   ({counts})")
        rows = render(world, a)
        print(rows if isinstance(rows, str) else "\n".join(rows))


def cmd_list(_: argparse.Namespace) -> None:
    print("Automate (automata/):      ", ", ".join(list_automata()))
    names = sorted(p.stem for p in EXPERIMENTS_DIR.glob("*.json"))
    print("Experimente (experiments/):", ", ".join(names))
    print("Simulări salvate (results/):", ", ".join(list_runs()) or "-")


def cmd_run(args: argparse.Namespace) -> None:
    run = simulate(load_experiment(args.experiment))
    show(run, sorted(run.stored))
    if args.save:
        print(f"\nSalvat în {save_run(run, args.save)}")


def cmd_resume(args: argparse.Namespace) -> None:
    run = load_run(args.name)
    before = run.generation
    print(f"Încărcat: generația {before}")
    show(run, [before])
    advance(run, args.steps)
    print(f"\nContinuat cu {args.steps} generații:")
    show(run, [g for g in sorted(run.stored) if g > before])
    print(f"\nSalvat în {save_run(run, args.name)}")


def cmd_dataset(args: argparse.Namespace) -> None:
    from cellab.dataset import build_dataset, dataset_path, save_dataset

    splits = build_dataset(args.automaton, seed=args.seed)
    path = save_dataset(splits, dataset_path(args.automaton), args.automaton, args.seed)
    for name, split in splits.items():
        size = f"{split.spec.size}×{split.spec.size}"
        print(f"{name:13} {len(split.x):4} grile {size:8} {split.spec.description}")
    print()
    print(f"Salvat în {path}")


def cmd_learn(args: argparse.Namespace) -> None:
    learn = _import_learn()
    from cellab.dataset import dataset_path, load_dataset

    splits, _ = load_dataset(dataset_path(args.automaton))
    report, model = learn.run_experiment(
        args.automaton, splits, learn.QUICK if args.quick else learn.FULL
    )
    folder = learn.save_report(report, model, learn.RESULTS_DIR / args.automaton)
    print()
    print(learn.format_report(report))
    print(f"Raportul și modelul: {folder}")


def _import_learn():
    try:
        from cellab import learn
    except ImportError:
        raise ValueError("lipsește PyTorch: rulați `uv sync` (grupul 'ml')") from None
    return learn


def cmd_predict(args: argparse.Namespace) -> None:
    import numpy as np

    from cellab.world import symbols_of

    learn = _import_learn()
    automaton = learn.rule_automaton(args.automaton)
    model = learn.load_model(args.automaton, Path(args.model) if args.model else None)
    symbols = symbols_of(automaton)
    if args.seed is None:  # se alege unul și se afișează, ca rezultatul să poată fi refăcut
        args.seed = int(np.random.default_rng().integers(1_000_000))
    rng = np.random.default_rng(args.seed)

    def rows(grid, wrong=None):
        return ["".join("X" if wrong is not None and wrong[r, c] else symbols[v]
                        for c, v in enumerate(line)) for r, line in enumerate(grid)]  # fmt: skip

    # 1. O grilă afișată: rețeaua (din propriile predicții) lângă simulator
    board = learn.new_board(automaton, args.rows, args.cols, args.density, rng)
    pairs = learn.side_by_side(model, automaton, board, args.generations)
    print(f"Grilă nouă {args.rows}×{args.cols}, densitate {args.density:.0%}, seed {args.seed}. "
          f"Rețeaua NU primește generațiile corecte: pornește de la generația 0 și "
          f"își folosește propriile predicții.  X = celulă greșită")  # fmt: skip
    print("\nGenerația 0")
    print("\n".join(rows(board)))
    width = args.cols + 4
    shown = [g for g in range(1, args.generations + 1) if g <= args.show]
    if args.generations > args.show:
        shown.append(args.generations)
    for g in shown:
        cnn, sim = pairs[g - 1]
        wrong = cnn != sim
        if g > args.show + 1:
            hidden = sum(int((c != s).sum()) for c, s in pairs[args.show : g - 1])
            print(f"\n... generațiile {args.show + 1}-{g - 1}: verificate, dar neafișate "
                  f"(celule greșite: {hidden}; toate se văd cu --show {args.generations})")  # fmt: skip
        print(f"\nGenerația {g}")
        print(f"{'Rețeaua':{width}}Simulatorul       celule greșite: {int(wrong.sum())}")
        for a, b in zip(rows(cnn, wrong), rows(sim), strict=True):
            print(f"{a:{width}}{b}")
    first = next((g for g, (c, s) in enumerate(pairs, 1) if not np.array_equal(c, s)), None)
    print()
    if first is None:
        print(f"Toate cele {args.generations} generații: identice cu simulatorul.")
    else:
        print(f"Prima diferență: generația {first}.")

    # 2. Opțional: multe grile noi, de dimensiuni și densități diferite
    if args.boards > 1:
        perfect, wrong_cells, cells = 0, 0, 0
        for _ in range(args.boards):
            h, w = rng.integers(10, 121, size=2)
            b = learn.new_board(automaton, int(h), int(w), float(rng.uniform(0.05, 0.9)), rng)
            result = learn.side_by_side(model, automaton, b, args.generations)
            bad = sum(int((c != s).sum()) for c, s in result)
            perfect += bad == 0
            wrong_cells += bad
            cells += b.size * args.generations
        print(f"\n{args.boards} grile noi (10-120 × 10-120, densitate 5-90%), câte "
              f"{args.generations} generații: {perfect} din {args.boards} identice cu "
              f"simulatorul; {wrong_cells} celule greșite din {cells:,}.")  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # diacritice corecte și în Windows

    parser = argparse.ArgumentParser(prog="cellab", description="CelLab - automate celulare")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list").set_defaults(func=cmd_list)

    p = sub.add_parser("run", help="rulează un experiment")
    p.add_argument("experiment", help="nume din experiments/ sau cale către un JSON")
    p.add_argument("--save", metavar="NUME", help="salvează în results/NUME.json")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("resume", help="continuă o simulare salvată")
    p.add_argument("name", help="nume din results/ sau cale către un JSON")
    p.add_argument("--steps", type=int, required=True)
    p.set_defaults(func=cmd_resume)

    p = sub.add_parser("dataset", help="construiește setul de date pentru rețeaua neuronală")
    p.add_argument("automaton", help="un automat 'rule' din automata/, ex. game_of_life")
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(func=cmd_dataset)

    p = sub.add_parser("learn", help="antrenează și evaluează rețeaua neuronală")
    p.add_argument("automaton", help="automatul pentru care există un set de date")
    p.add_argument("--quick", action="store_true", help="variantă scurtă, pentru verificare")
    p.set_defaults(func=cmd_learn)

    p = sub.add_parser("predict", help="rețeaua antrenată vs. simulatorul, pe grile noi")
    p.add_argument("automaton", help="automatul pentru care s-a rulat `cellab learn`")
    p.add_argument("--seed", type=int, default=None, help="grilele aleatoare (implicit: oricare)")
    p.add_argument("--rows", type=int, default=12)
    p.add_argument("--cols", type=int, default=30)
    p.add_argument("--density", type=float, default=0.35, help="proporția de celule vii")
    p.add_argument("--generations", type=int, default=50, help="câte generații prezice")
    p.add_argument("--show", type=int, default=3, help="câte generații se afișează")
    p.add_argument("--boards", type=int, default=1, help="în plus, verifică atâtea grile")
    p.add_argument("--model", help="alt fișier cnn.pt")
    p.set_defaults(func=cmd_predict)

    args = parser.parse_args(argv)
    try:
        args.func(args)
    except ValidationError as e:
        for line in _validation_messages(e):
            print(f"Eroare: {line}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Eroare: {e}", file=sys.stderr)
        return 1
    return 0


# Valorile lui "kind" (primul element din calea erorii), "type" și "do": Pydantic le
# pune în calea erorii, dar nu ajută la găsirea greșelii.
_KINDS = {"rule", "table", "field", "agents"}
_TAGS = {"manual", "random", "uniform", "turn", "paint", "move", "eat", "reproduce", "set", "die"}


def _validation_messages(e: ValidationError) -> list[str]:
    """Mesajele Pydantic, scurte: '<câmp>: <problema>'."""
    lines = []
    for err in e.errors():
        loc = list(err["loc"])
        if loc and loc[0] in _KINDS:
            loc = loc[1:]
        field = ".".join(str(p) for p in loc if p not in _TAGS)
        msg = err["msg"].removeprefix("Value error, ")
        lines.append(f"{field}: {msg}" if field else msg)
    return lines


if __name__ == "__main__":
    raise SystemExit(main())
