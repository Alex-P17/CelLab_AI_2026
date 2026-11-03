"""Descrierea unui automat (formatul JSON) și validarea lui.

Toate automatele din proiect sunt cazuri particulare a două automate generale,
alese după câmpul "kind":

    rule   - reguli locale: starea nouă a unei celule depinde de starea ei
             și de CÂȚI vecini are în fiecare stare (Game of Life, Brian's Brain...)
    table  - tabel 1D: starea nouă depinde de configurația EXACTĂ
             (stânga, centru, dreapta) (Rule 30, Traffic...)
"""

from __future__ import annotations

import json
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator

AUTOMATA_DIR = Path(__file__).resolve().parents[2] / "automata"


class Neighborhood(StrEnum):
    MOORE = "moore"  # 8 vecini
    VON_NEUMANN = "von_neumann"  # 4 vecini: N, S, E, V


class Boundary(StrEnum):
    WRAP = "wrap"  # grila se închide ca un tor: dreapta continuă în stânga
    FIXED = "fixed"  # în afara grilei e prima stare din `states`


class Operator(StrEnum):
    EQ = "eq"  # =
    NE = "ne"  # ≠
    GT = "gt"  # >
    GTE = "gte"  # ≥
    LT = "lt"  # <
    LTE = "lte"  # ≤
    IN = "in"  # în listă
    NOT_IN = "not_in"  # nu e în listă


MAX_NEIGHBORS = {Neighborhood.MOORE: 8, Neighborhood.VON_NEUMANN: 4}


class Strict(BaseModel):
    """Bază comună: un câmp necunoscut (ex. scris greșit) este o eroare, nu e ignorat."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)


# --------------------------------------------------------------------------- #
# Automatul general 1: reguli locale
# --------------------------------------------------------------------------- #
class Condition(Strict):
    """Condiție pe numărul de vecini într-o stare. Ex: {"count": "ALIVE", "op": "eq", "value": 3}"""

    count: str
    op: Operator
    value: int | list[int]

    @model_validator(mode="after")
    def _value_matches_operator(self) -> Condition:
        needs_list = self.op in (Operator.IN, Operator.NOT_IN)
        if needs_list != isinstance(self.value, list):
            expected = "o listă de valori" if needs_list else "o singură valoare"
            raise ValueError(f"operatorul '{self.op}' cere {expected}")
        return self

    def values(self) -> list[int]:
        return self.value if isinstance(self.value, list) else [self.value]


class Rule(Strict):
    """Din starea `from` în starea `to`, dacă TOATE condițiile din `when` sunt adevărate."""

    from_: str = Field(alias="from")
    to: str
    when: list[Condition] = Field(default_factory=list)


class RuleAutomaton(Strict):
    kind: Literal["rule"]
    name: str
    description: str = ""
    states: list[str] = Field(min_length=2)
    neighborhood: Neighborhood = Neighborhood.MOORE
    boundary: Boundary = Boundary.WRAP
    rules: list[Rule] = Field(min_length=1)

    @model_validator(mode="after")
    def _check(self) -> RuleAutomaton:
        if len(set(self.states)) != len(self.states):
            raise ValueError("stările trebuie să fie unice")
        limit = MAX_NEIGHBORS[self.neighborhood]
        for i, rule in enumerate(self.rules, start=1):
            used = [rule.from_, rule.to] + [c.count for c in rule.when]
            for state in used:
                if state not in self.states:
                    raise ValueError(f"regula {i}: starea '{state}' nu e declarată în 'states'")
            for cond in rule.when:
                for v in cond.values():
                    if not 0 <= v <= limit:
                        raise ValueError(
                            f"regula {i}: {v} vecini e imposibil pentru "
                            f"'{self.neighborhood}' (maxim {limit})"
                        )
        return self


# --------------------------------------------------------------------------- #
# Automatul general 2: tabel 1D
# --------------------------------------------------------------------------- #
class TableAutomaton(Strict):
    """Starea nouă se ia din tabel, după (stânga, centru, dreapta).

    Se dă fie `rule_number` (0-255, numerotarea Wolfram), fie `table` explicit.
    """

    kind: Literal["table"]
    name: str
    description: str = ""
    states: list[str] = Field(default=["0", "1"], min_length=2, max_length=2)
    boundary: Boundary = Boundary.WRAP
    rule_number: int | None = Field(default=None, ge=0, le=255)
    table: dict[str, int] | None = None

    @model_validator(mode="after")
    def _check(self) -> TableAutomaton:
        if (self.rule_number is None) == (self.table is None):
            raise ValueError("dați exact unul dintre 'rule_number' și 'table'")
        if self.table is not None:
            if set(self.table) != {f"{i:03b}" for i in range(8)}:
                raise ValueError("'table' trebuie să aibă exact cheile 000, 001, ..., 111")
            if any(v not in (0, 1) for v in self.table.values()):
                raise ValueError("valorile din 'table' trebuie să fie 0 sau 1")
        return self

    def lookup(self) -> list[int]:
        """Tabelul ca listă: poziția 4*stânga + 2*centru + dreapta -> starea nouă."""
        if self.table is not None:
            return [self.table[f"{i:03b}"] for i in range(8)]
        return [(self.rule_number >> i) & 1 for i in range(8)]


# --------------------------------------------------------------------------- #
# Oricare dintre cele două, ales după "kind"
# --------------------------------------------------------------------------- #
Automaton = Annotated[RuleAutomaton | TableAutomaton, Field(discriminator="kind")]

_adapter: TypeAdapter[Automaton] = TypeAdapter(Automaton)


def parse_automaton(data: dict) -> Automaton:
    """Validează un dicționar. Ridică pydantic.ValidationError dacă e greșit."""
    return _adapter.validate_python(data)


def dump_automaton(automaton: Automaton) -> dict:
    """Inversul lui parse_automaton (păstrează "from", nu "from_")."""
    return _adapter.dump_python(automaton, mode="json", by_alias=True)


def list_automata() -> list[str]:
    return sorted(p.stem for p in AUTOMATA_DIR.glob("*.json"))


def load_automaton(name: str) -> Automaton:
    """Încarcă automata/<name>.json."""
    path = AUTOMATA_DIR / f"{name}.json"
    if not path.is_file():
        raise ValueError(f"automatul '{name}' nu există; disponibile: {list_automata()}")
    return parse_automaton(json.loads(path.read_text(encoding="utf-8")))
