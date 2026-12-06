"""Interfața în linia de comandă:  uv run cellab <comandă>

list                                automatele, experimentele, simulările salvate
run <experiment> [--save NUME]      rulează un experiment și afișează generațiile
resume <NUME> --steps N             încarcă o simulare salvată și o continuă
"""

from __future__ import annotations

import argparse
import sys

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
