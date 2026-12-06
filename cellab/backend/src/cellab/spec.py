"""Descrierea unui automat (formatul JSON) și validarea lui.

Toate automatele din proiect sunt cazuri particulare a patru automate generale,
alese după câmpul "kind":

    rule    - reguli locale: starea nouă a unei celule depinde de starea ei
              și de CÂȚI vecini are în fiecare stare (Game of Life, Brian's Brain...)
    table   - tabel 1D: starea nouă depinde de configurația EXACTĂ
              (stânga, centru, dreapta) (Rule 30, Traffic...)
    field   - câmpuri numerice: fiecare celulă conține un număr, iar valoarea nouă
              se calculează cu o formulă din valorile vecinilor (Sandpile, Diffusion)
    agents  - agenți: entități care se mută pe grilă și au atribute proprii
              (Langton's Ant, Predator-Prey, Schelling, Falling Sand...)
"""

from __future__ import annotations

import json
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator

from cellab.formula import Formula, compile_formula
from cellab.grid import SYMBOLS

AUTOMATA_DIR = Path(__file__).resolve().parents[2] / "automata"


class Neighborhood(StrEnum):
    MOORE = "moore"  # 8 vecini
    VON_NEUMANN = "von_neumann"  # 4 vecini: N, S, E, V


class Boundary(StrEnum):
    WRAP = "wrap"  # grila se închide ca un tor: dreapta continuă în stânga
    FIXED = "fixed"  # în afara grilei e prima stare (la câmpuri: 0; la agenți: perete)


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

# Direcțiile, în sensul acelor de ceasornic (o întoarcere la dreapta = +2 poziții).
COMPASS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
RELATIVE = ["forward", "back", "left", "right"]


class Strict(BaseModel):
    """Bază comună: un câmp necunoscut (ex. scris greșit) este o eroare, nu e ignorat."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)


def _check_unique(names: list[str], what: str) -> None:
    if len(set(names)) != len(names):
        raise ValueError(f"{what} trebuie să fie unice")


def _check_symbols(symbols: str | None, states: list[str]) -> None:
    """`symbols`: câte un caracter pe stare, folosit în grilele scrise ca text."""
    if symbols is None:
        if len(states) > len(SYMBOLS):
            raise ValueError(f"peste {len(SYMBOLS)} stări: dați 'symbols', câte unul pe stare")
        return
    if len(symbols) != len(states):
        raise ValueError(f"'symbols' are {len(symbols)} caractere, dar sunt {len(states)} stări")
    if len(set(symbols)) != len(symbols) or any(c.isspace() for c in symbols):
        raise ValueError("'symbols' trebuie să fie caractere distincte, fără spații")


def _as_list(value: str | list[str]) -> list[str]:
    return [value] if isinstance(value, str) else value


# --------------------------------------------------------------------------- #
# Automatul general 1: reguli locale
# --------------------------------------------------------------------------- #
class Condition(Strict):
    """Condiție pe numărul de vecini într-o stare (sau într-un grup de stări).

    {"count": "ALIVE", "op": "eq", "value": 3}            exact 3 vecini ALIVE
    {"count": ["I1", "I2"], "op": "gte", "value": 2}      cel puțin 2 vecini I1 sau I2
    {"count": "A", "op": "gt", "value": "B"}              mai mulți vecini A decât B
    """

    count: str | list[str]
    op: Operator
    value: int | list[int] | str

    @model_validator(mode="after")
    def _value_matches_operator(self) -> Condition:
        needs_list = self.op in (Operator.IN, Operator.NOT_IN)
        if needs_list != isinstance(self.value, list):
            expected = "o listă de valori" if needs_list else "o singură valoare"
            raise ValueError(f"operatorul '{self.op}' cere {expected}")
        return self

    def states(self) -> list[str]:
        return _as_list(self.count)

    def values(self) -> list[int]:
        """Valorile numerice (goală dacă se compară cu numărul vecinilor într-o altă stare)."""
        if isinstance(self.value, str):
            return []
        return self.value if isinstance(self.value, list) else [self.value]


class Rule(Strict):
    """Din starea `from` în starea `to`, dacă TOATE condițiile din `when` sunt adevărate.

    `probability`: regula se aplică doar cu această probabilitate (variantele stocastice).
    `per_neighbor`: probabilitatea e pentru FIECARE vecin în aceste stări:
        p_total = 1 - (1 - p) ^ (numărul acestor vecini)
    """

    from_: str = Field(alias="from")
    to: str
    when: list[Condition] = Field(default_factory=list)
    probability: float | None = Field(default=None, gt=0, le=1)
    per_neighbor: str | list[str] | None = None

    @model_validator(mode="after")
    def _check(self) -> Rule:
        if self.per_neighbor is not None and self.probability is None:
            raise ValueError("'per_neighbor' se folosește doar împreună cu 'probability'")
        return self

    def used_states(self) -> list[str]:
        used = [self.from_, self.to]
        for c in self.when:
            used += c.states() + ([c.value] if isinstance(c.value, str) else [])
        return used + _as_list(self.per_neighbor or [])


def _check_rules(rules: list[Rule], states: list[str], neighborhood: Neighborhood) -> None:
    limit = MAX_NEIGHBORS[neighborhood]
    for i, rule in enumerate(rules, start=1):
        for state in rule.used_states():
            if state not in states:
                raise ValueError(f"regula {i}: starea '{state}' nu e declarată în 'states'")
        for cond in rule.when:
            for v in cond.values():
                if not 0 <= v <= limit:
                    raise ValueError(
                        f"regula {i}: {v} vecini e imposibil pentru "
                        f"'{neighborhood}' (maxim {limit})"
                    )


class RuleAutomaton(Strict):
    kind: Literal["rule"]
    name: str
    description: str = ""
    states: list[str] = Field(min_length=2)
    symbols: str | None = None
    neighborhood: Neighborhood = Neighborhood.MOORE
    boundary: Boundary = Boundary.WRAP
    rules: list[Rule] = Field(min_length=1)

    @model_validator(mode="after")
    def _check(self) -> RuleAutomaton:
        _check_unique(self.states, "stările")
        _check_symbols(self.symbols, self.states)
        _check_rules(self.rules, self.states, self.neighborhood)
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
    symbols: str | None = None
    boundary: Boundary = Boundary.WRAP
    rule_number: int | None = Field(default=None, ge=0, le=255)
    table: dict[str, int] | None = None

    @model_validator(mode="after")
    def _check(self) -> TableAutomaton:
        _check_unique(self.states, "stările")
        _check_symbols(self.symbols, self.states)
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
# Automatul general 3: câmpuri numerice
# --------------------------------------------------------------------------- #
# În formulă: x = valoarea celulei; N, NE, E, ... = valorile vecinilor;
# sum / mean = suma / media vecinilor din vecinătatea aleasă.
FIELD_VARIABLES = frozenset(["x", *COMPASS, "sum", "mean"])


def field_formula(text: str) -> Formula:
    return compile_formula(text, FIELD_VARIABLES)


class FieldAutomaton(Strict):
    """Valoarea nouă a fiecărei celule = `formula`, calculată pe generația curentă.

    values: "int" (numere întregi, ex. grăunțe de nisip) sau "float" (ex. temperatură);
    decimals: la "float", rotunjirea după fiecare generație (opțional).
    """

    kind: Literal["field"]
    name: str
    description: str = ""
    values: Literal["int", "float"] = "int"
    decimals: int | None = Field(default=None, ge=0, le=12)
    neighborhood: Neighborhood = Neighborhood.VON_NEUMANN
    boundary: Boundary = Boundary.FIXED
    formula: str

    @model_validator(mode="after")
    def _check(self) -> FieldAutomaton:
        if self.decimals is not None and self.values != "float":
            raise ValueError('\'decimals\' se folosește doar cu "values": "float"')
        field_formula(self.formula)  # ridică eroare dacă formula e greșită
        return self


# --------------------------------------------------------------------------- #
# Automatul general 4: agenți
# --------------------------------------------------------------------------- #
class _Action(Strict):
    """Câmpuri comune tuturor acțiunilor.

    if          - acțiunea se face doar dacă formula e adevărată (≠ 0)
    probability - acțiunea se face doar cu această probabilitate
    else        - acțiunile făcute dacă aceasta NU a reușit (condiție falsă, nicio
                  celulă liberă, nimic de mâncat...)
    """

    if_: str | None = Field(default=None, alias="if")
    probability: float | None = Field(default=None, gt=0, le=1)
    else_: list[Action] = Field(default_factory=list, alias="else")


class Turn(_Action):
    """Schimbă direcția agentului (atributul `dir`)."""

    do: Literal["turn"]
    dir: Literal["left", "right", "back"]


class Paint(_Action):
    """Schimbă starea celulei de sub agent."""

    do: Literal["paint"]
    cell: str


class Move(_Action):
    """Mută agentul într-o celulă liberă (fără alt agent).

    to: "forward" / "back" / "left" / "right"   relativ la direcția agentului
        "N", "NE", ..., "NW"                    o direcție fixă (în 1D: "E", "W")
        "neighbor"                              un vecin liber, la întâmplare
        "anywhere"                              o celulă liberă oriunde pe grilă
        o listă: opțiunile se încearcă în ordine; un element care e el însuși
                 o listă înseamnă „oricare dintre acestea, la întâmplare”
        ex. ["S", ["SW", "SE"], ["W", "E"]]  (apa: jos, apoi diagonal, apoi lateral)
    steps: câte celule (formulă, ex. "speed"); se oprește înaintea primului obstacol
    onto: doar celule în aceste stări (ex. ["GRASS"])
    """

    do: Literal["move"]
    to: str | list[str | list[str]]
    steps: str | int = 1
    onto: list[str] | None = None

    def options(self) -> list[list[str]]:
        if isinstance(self.to, str):
            return [[self.to]]
        return [[o] if isinstance(o, str) else o for o in self.to]


class Eat(_Action):
    """Caută hrana într-o celulă vecină, se mută acolo și o consumă.

    food: un tip de agent (ex. RABBIT, care dispare) sau o stare a celulei
          (ex. GRASS, care devine prima stare din `cells`)
    gain: cu cât cresc atributele, ex. {"energy": 4}
    """

    do: Literal["eat"]
    food: str
    gain: dict[str, int | float] = Field(default_factory=dict)


class Reproduce(_Action):
    """Apare un agent nou de același tip, cu atributele inițiale ale tipului.

    where: "neighbor" (o celulă vecină liberă) sau "anywhere" (oriunde pe grilă)
    onto:  doar celule în aceste stări (ex. ["GRASS"])
    cost:  cu cât scad atributele părintelui, ex. {"energy": 5}
    """

    do: Literal["reproduce"]
    where: Literal["neighbor", "anywhere"] = "neighbor"
    onto: list[str] | None = None
    cost: dict[str, int | float] = Field(default_factory=dict)


class Set(_Action):
    """Atributul `attr` primește valoarea formulei `value`, ex. "energy - 1"."""

    do: Literal["set"]
    attr: str
    value: str | int | float


class Die(_Action):
    """Agentul dispare."""

    do: Literal["die"]


Action = Annotated[Turn | Paint | Move | Eat | Reproduce | Set | Die, Field(discriminator="do")]
for _cls in (_Action, Turn, Paint, Move, Eat, Reproduce, Set, Die):
    _cls.model_rebuild()


class Species(Strict):
    """Un tip de agent: atributele inițiale și acțiunile făcute la fiecare generație.

    Atributul `dir` (direcția) este una dintre N, NE, E, ..., NW; celelalte sunt numere
    (ex. energy, speed, age), modificate de acțiunile "set", "eat", "reproduce".
    """

    attributes: dict[str, int | float | str] = Field(default_factory=dict)
    actions: list[Action] = Field(default_factory=list)


AGENT_FUNCTIONS = (("occupied", 0), ("gap", 0))
RESERVED = {"species", "pos"}


def agent_formula(
    text: str | float, attributes: frozenset[str], cells: frozenset[str], names: frozenset[str]
) -> Formula:
    """Formulele agenților. Pe lângă atributele numerice ale agentului:
    count(X)   - câți vecini sunt agenți de tipul X sau celule în starea X
    occupied() - câți vecini sunt ocupați de agenți (de orice tip)
    gap()      - câte celule libere sunt în fața agentului, până la primul agent
    on(X)      - 1 dacă celula de sub agent e în starea X
    """
    return compile_formula(
        str(text),
        attributes,
        AGENT_FUNCTIONS,
        (("count", names), ("on", cells)),
    )


class AgentAutomaton(Strict):
    """Celulele au o stare (`cells`), iar peste ele se mută agenți (`agents`).

    cell_rules: reguli locale pentru celule (ex. iarba crește), aplicate la începutul
                fiecărei generații, ca la automatele "rule"
    order:      ordinea în care acționează agenții: "random" sau "bottom_up"
                (de jos în sus, pentru materiale care cad)
    """

    kind: Literal["agents"]
    name: str
    description: str = ""
    cells: list[str] = Field(min_length=1)
    agents: dict[str, Species] = Field(min_length=1)
    symbols: str | None = None
    neighborhood: Neighborhood = Neighborhood.MOORE
    boundary: Boundary = Boundary.WRAP
    order: Literal["random", "bottom_up"] = "random"
    cell_rules: list[Rule] = Field(default_factory=list)

    @property
    def states(self) -> list[str]:
        """Celulele, apoi agenții: așa se scriu în grilele text (un agent ascunde celula)."""
        return self.cells + list(self.agents)

    def cell_automaton(self) -> RuleAutomaton:
        """Regulile celulelor, ca automat "rule" (folosit de engines.step_rule)."""
        return RuleAutomaton(
            kind="rule", name=self.name, states=self.cells, neighborhood=self.neighborhood,
            boundary=self.boundary, rules=self.cell_rules,
        )  # fmt: skip

    @model_validator(mode="after")
    def _check(self) -> AgentAutomaton:
        _check_unique(self.cells, "stările celulelor")
        if set(self.cells) & set(self.agents):
            raise ValueError("un nume nu poate fi și stare de celulă, și tip de agent")
        _check_symbols(self.symbols, self.states)
        if self.cell_rules:
            if len(self.cells) < 2:
                raise ValueError("'cell_rules' cer cel puțin două stări în 'cells'")
            _check_rules(self.cell_rules, self.cells, self.neighborhood)
        for name, species in self.agents.items():
            try:
                self._check_species(species)
            except ValueError as e:
                raise ValueError(f"agentul '{name}': {e}") from None
        return self

    def _check_species(self, species: Species) -> None:
        attrs = species.attributes
        if RESERVED & set(attrs):
            raise ValueError(f"atributele {sorted(RESERVED)} sunt rezervate")
        if "dir" in attrs and attrs["dir"] not in COMPASS:
            raise ValueError(f"'dir' trebuie să fie una dintre {COMPASS}")
        for key, value in attrs.items():
            if key != "dir" and isinstance(value, str):
                raise ValueError(f"atributul '{key}' trebuie să fie un număr")
        numeric = frozenset(k for k in attrs if k != "dir")
        context = (numeric, frozenset(self.cells), frozenset(self.states))

        def cell_names(names: list[str] | None) -> None:
            for n in names or []:
                if n not in self.cells:
                    raise ValueError(f"'{n}' nu e o stare din 'cells'")

        def attr_names(names: dict[str, int | float]) -> None:
            for n in names:
                if n not in numeric:
                    raise ValueError(f"atributul '{n}' nu e declarat (numeric) în 'attributes'")

        def check(actions: list[Action]) -> None:
            for a in actions:
                if a.if_ is not None:
                    agent_formula(a.if_, *context)
                match a:
                    case Turn():
                        if "dir" not in attrs:
                            raise ValueError("'turn' cere atributul 'dir'")
                    case Paint():
                        cell_names([a.cell])
                    case Move():
                        agent_formula(a.steps, *context)
                        cell_names(a.onto)
                        for option in a.options():
                            for d in option:
                                if d in ("neighbor", "anywhere") and len(a.options()) > 1:
                                    raise ValueError(f"'{d}' nu se combină cu alte direcții")
                                if d not in COMPASS + RELATIVE + ["neighbor", "anywhere"]:
                                    raise ValueError(f"direcție necunoscută '{d}'")
                                if d in RELATIVE and "dir" not in attrs:
                                    raise ValueError(f"mișcarea '{d}' cere atributul 'dir'")
                    case Eat():
                        if a.food not in self.states:
                            raise ValueError(f"hrana '{a.food}' nu e nici celulă, nici agent")
                        attr_names(a.gain)
                    case Reproduce():
                        cell_names(a.onto)
                        attr_names(a.cost)
                    case Set():
                        if a.attr not in numeric:
                            raise ValueError(f"'set': atributul '{a.attr}' nu e declarat")
                        agent_formula(a.value, *context)
                check(a.else_)

        check(species.actions)


# --------------------------------------------------------------------------- #
# Oricare dintre cele patru, ales după "kind"
# --------------------------------------------------------------------------- #
Automaton = Annotated[
    RuleAutomaton | TableAutomaton | FieldAutomaton | AgentAutomaton,
    Field(discriminator="kind"),
]

_adapter: TypeAdapter[Automaton] = TypeAdapter(Automaton)


def parse_automaton(data: dict) -> Automaton:
    """Validează un dicționar. Ridică pydantic.ValidationError dacă e greșit."""
    return _adapter.validate_python(data)


def dump_automaton(automaton: Automaton) -> dict:
    """Inversul lui parse_automaton (păstrează "from", nu "from_"; omite câmpurile goale)."""
    return _adapter.dump_python(automaton, mode="json", by_alias=True, exclude_none=True)


def list_automata() -> list[str]:
    return sorted(p.stem for p in AUTOMATA_DIR.glob("*.json"))


def load_automaton(name: str) -> Automaton:
    """Încarcă automata/<name>.json."""
    path = AUTOMATA_DIR / f"{name}.json"
    if not path.is_file():
        raise ValueError(f"automatul '{name}' nu există; disponibile: {list_automata()}")
    return parse_automaton(json.loads(path.read_text(encoding="utf-8")))
