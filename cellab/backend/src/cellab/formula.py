"""Un limbaj mic de formule, folosit de câmpurile numerice și de agenți.

Exemple (din automatele proiectului):
    (x + N + S + E + W) / 5                                difuzie
    x - 4 * (x >= 4) + (N >= 4) + (S >= 4) + (E >= 4) + (W >= 4)   sandpile
    min(speed + 1, 5)                                      trafic cu viteze
    count(A) < 0.4 * occupied()                            Schelling

Formula se scrie cu sintaxa expresiilor din Python, dar NU se execută cu `eval`:
textul devine un arbore (modulul `ast`), fiecare nod e verificat față de o listă
de construcții permise, iar evaluarea o facem noi, nod cu nod. O descriere
greșită sau rău intenționată nu poate rula cod arbitrar.

Valorile sunt numere sau matrici NumPy: la câmpuri, formula se calculează pentru
toate celulele deodată. Comparațiile dau 1 / 0, deci se pot aduna și înmulți.
"""

from __future__ import annotations

import ast
import operator
from collections.abc import Callable
from functools import lru_cache, reduce
from typing import Any

import numpy as np

Env = dict[str, Any]
Compiled = Callable[[Env], Any]


class FormulaError(ValueError):
    pass


def as_number(v: Any) -> Any:
    """Adevărat / fals -> 1 / 0, ca să se poată face calcule cu ele."""
    if isinstance(v, np.ndarray):
        return v.astype(np.int64) if v.dtype == bool else v
    if isinstance(v, (bool, np.bool_)):
        return int(v)
    return v


def _divide(op: Callable) -> Callable:
    def f(a: Any, b: Any) -> Any:
        with np.errstate(divide="ignore", invalid="ignore"):
            return op(a, b)

    return f


_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: _divide(np.true_divide),
    ast.FloorDiv: _divide(np.floor_divide),
    ast.Mod: _divide(np.mod),
    ast.Pow: np.power,
}
_COMPARE = {
    ast.Eq: np.equal,
    ast.NotEq: np.not_equal,
    ast.Lt: np.less,
    ast.LtE: np.less_equal,
    ast.Gt: np.greater,
    ast.GtE: np.greater_equal,
}
_MATH: dict[str, tuple[Callable, int | None]] = {  # nume -> (funcție, număr de argumente)
    "min": (lambda *a: reduce(np.minimum, a), None),
    "max": (lambda *a: reduce(np.maximum, a), None),
    "abs": (np.abs, 1),
    "floor": (np.floor, 1),
    "ceil": (np.ceil, 1),
    "round": (np.round, 1),
}


class Formula:
    """O formulă verificată, gata de evaluat: `formula.evaluate({"x": ..., ...})`."""

    def __init__(
        self,
        text: str,
        variables: frozenset[str],
        functions: tuple[tuple[str, int], ...] = (),
        name_functions: tuple[tuple[str, frozenset[str]], ...] = (),
    ) -> None:
        """variables      - numele care se pot folosi (ex. x, N, energy)
        functions      - funcții date la evaluare, cu argumente numerice: (nume, nr. argumente)
        name_functions - funcții al căror argument e un NUME de stare: count(FOX)
        """
        self.text = text
        self._variables = variables
        self._functions = dict(functions)
        self._name_functions = dict(name_functions)
        try:
            tree = ast.parse(text.strip(), mode="eval")
        except SyntaxError as e:
            raise FormulaError(f"formula '{text}' nu se poate citi: {e.msg}") from None
        self._fn = self._build(tree.body)

    def evaluate(self, env: Env) -> Any:
        return self._fn(env)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Formula) and other.text == self.text

    def __hash__(self) -> int:
        return hash(self.text)

    # ----------------------------------------------------------------------- #
    def _error(self, message: str) -> FormulaError:
        return FormulaError(f"formula '{self.text}': {message}")

    def _build(self, node: ast.AST) -> Compiled:
        match node:
            case ast.Constant(value=v) if isinstance(v, (int, float)) and not isinstance(v, bool):
                return lambda env: v

            case ast.Name(id=name):
                if name not in self._variables:
                    allowed = ", ".join(sorted(self._variables)) or "-"
                    raise self._error(f"nume necunoscut '{name}' (permise: {allowed})")
                return lambda env: env[name]

            case ast.BinOp(left=left, op=op, right=right):
                f = _BINARY.get(type(op))
                if f is None:
                    raise self._error(f"operatorul '{ast.unparse(node)}' nu e permis")
                lf, rf = self._build(left), self._build(right)
                return lambda env: f(as_number(lf(env)), as_number(rf(env)))

            case ast.UnaryOp(op=op, operand=operand):
                of = self._build(operand)
                if isinstance(op, ast.USub):
                    return lambda env: -as_number(of(env))
                if isinstance(op, ast.UAdd):
                    return lambda env: as_number(of(env))
                if isinstance(op, ast.Not):
                    return lambda env: as_number(np.equal(of(env), 0))
                raise self._error(f"operatorul din '{ast.unparse(node)}' nu e permis")

            case ast.Compare(left=left, ops=ops, comparators=comps):
                fs = [self._build(left)] + [self._build(c) for c in comps]
                cmps = []
                for op in ops:
                    if type(op) not in _COMPARE:
                        raise self._error(f"comparația '{ast.unparse(node)}' nu e permisă")
                    cmps.append(_COMPARE[type(op)])

                def compare(env: Env) -> Any:
                    values = [as_number(f(env)) for f in fs]
                    result: Any = True
                    for cmp, a, b in zip(cmps, values, values[1:], strict=False):
                        result = np.logical_and(result, cmp(a, b))
                    return as_number(result)

                return compare

            case ast.BoolOp(op=op, values=values):
                fs = [self._build(v) for v in values]
                combine = np.logical_and if isinstance(op, ast.And) else np.logical_or
                return lambda env: as_number(reduce(combine, [np.not_equal(f(env), 0) for f in fs]))

            case ast.IfExp(test=test, body=body, orelse=orelse):
                tf, bf, of = self._build(test), self._build(body), self._build(orelse)

                def choose(env: Env) -> Any:
                    result = np.where(
                        np.not_equal(tf(env), 0), as_number(bf(env)), as_number(of(env))
                    )
                    return result.item() if result.ndim == 0 else result

                return choose

            case ast.Call(func=ast.Name(id=fname), args=args, keywords=[]):
                return self._build_call(fname, args)

        raise self._error(f"construcția '{ast.unparse(node)}' nu e permisă")

    def _build_call(self, fname: str, args: list[ast.expr]) -> Compiled:
        known = [*_MATH, *self._functions, *self._name_functions]
        if fname not in known:
            raise self._error(
                f"funcție necunoscută '{fname}' (cunoscute: {', '.join(sorted(known))})"
            )
        if fname in self._name_functions:
            allowed = self._name_functions[fname]
            if len(args) != 1 or not isinstance(args[0], ast.Name) or args[0].id not in allowed:
                raise self._error(f"{fname}(...) cere un nume dintre: {', '.join(sorted(allowed))}")
            arg = args[0].id
            return lambda env: env[fname](arg)

        fs = [self._build(a) for a in args]
        if fname in _MATH:
            f, arity = _MATH[fname]
            if (arity is None and not fs) or (arity is not None and len(fs) != arity):
                raise self._error(f"număr greșit de argumente pentru {fname}(...)")
            return lambda env: f(*[as_number(a(env)) for a in fs])
        if len(fs) != self._functions[fname]:
            raise self._error(f"{fname}(...) cere {self._functions[fname]} argumente, nu {len(fs)}")
        return lambda env: env[fname](*[as_number(a(env)) for a in fs])


@lru_cache(maxsize=1024)
def compile_formula(
    text: str,
    variables: frozenset[str],
    functions: tuple[tuple[str, int], ...] = (),
    name_functions: tuple[tuple[str, frozenset[str]], ...] = (),
) -> Formula:
    """Ca `Formula(...)`, dar o formulă se analizează o singură dată."""
    return Formula(text, variables, functions, name_functions)


def to_python(value: Any) -> int | float:
    """Rezultatul unei formule ca număr Python (pentru atributele agenților)."""
    v = np.asarray(value).item()
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return v
