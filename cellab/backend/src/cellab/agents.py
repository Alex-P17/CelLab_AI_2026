"""Automatul general „agenți”: lumea și o generație.

Lumea are două straturi:
    cells  - starea fiecărei celule (ex. WHITE / BLACK, EMPTY / GRASS)
    agents - entitățile de pe grilă, fiecare cu tipul, poziția și atributele lui
             (dir, energy, speed, age...). Într-o celulă e cel mult un agent.

O generație:
    1. celulele se actualizează cu `cell_rules` (în engines.py, ca la "rule");
    2. fiecare agent care exista la începutul generației acționează o dată,
       în ordinea `order`, executând lista lui de acțiuni.

Agenții PERCEP lumea așa cum era la începutul generației (count, occupied, gap,
on), dar ACȚIONEAZĂ pe lumea curentă: o celulă ocupată între timp de alt agent nu
mai e liberă. Astfel, doi agenți nu ajung niciodată în aceeași celulă, iar
rezultatul nu depinde de ordine acolo unde n-ar trebui (ex. traficul cu viteze).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from cellab.formula import to_python
from cellab.neighbors import DIRECTIONS, VECTORS_1D, VECTORS_2D
from cellab.spec import (
    COMPASS,
    Action,
    AgentAutomaton,
    Boundary,
    Die,
    Eat,
    Move,
    Paint,
    Reproduce,
    Set,
    Turn,
    agent_formula,
)

Pos = tuple[int, ...]


@dataclass
class Agent:
    species: str
    pos: Pos
    attrs: dict[str, int | float | str] = field(default_factory=dict)
    alive: bool = True


@dataclass
class AgentWorld:
    cells: np.ndarray  # indici în automaton.cells
    agents: list[Agent]  # ordonați după poziție

    @property
    def shape(self) -> tuple[int, ...]:
        return self.cells.shape

    @property
    def ndim(self) -> int:
        return self.cells.ndim

    def copy(self) -> AgentWorld:
        return AgentWorld(
            self.cells.copy(), [Agent(a.species, a.pos, dict(a.attrs)) for a in self.agents]
        )

    def view(self, automaton: AgentAutomaton) -> np.ndarray:
        """Grila de indici în automaton.states: agentul ascunde celula de sub el."""
        grid = self.cells.copy()
        species = list(automaton.agents)
        for a in self.agents:
            grid[a.pos] = len(automaton.cells) + species.index(a.species)
        return grid

    @classmethod
    def from_view(cls, view: np.ndarray, automaton: AgentAutomaton) -> AgentWorld:
        """Inversul lui `view`: sub un agent se pune prima stare din `cells`."""
        n = len(automaton.cells)
        species = list(automaton.agents)
        agents = [
            new_agent(species[v - n], tuple(int(i) for i in pos), automaton)
            for pos, v in np.ndenumerate(view)
            if v >= n
        ]
        return cls(np.where(view >= n, 0, view).astype(np.int32), agents)

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, AgentWorld)
            and np.array_equal(self.cells, other.cells)
            and [(a.species, a.pos, a.attrs) for a in self.agents]
            == [(a.species, a.pos, a.attrs) for a in other.agents]
        )


def new_agent(species: str, pos: Pos, automaton: AgentAutomaton) -> Agent:
    return Agent(species, pos, dict(automaton.agents[species].attributes))


# --------------------------------------------------------------------------- #
# O generație
# --------------------------------------------------------------------------- #
def act(world: AgentWorld, automaton: AgentAutomaton, rng: np.random.Generator) -> AgentWorld:
    """Fiecare agent acționează o dată. Lumea primită nu se modifică."""
    return _Generation(world.copy(), automaton, rng).run()


class _Generation:
    def __init__(self, world: AgentWorld, automaton: AgentAutomaton, rng: np.random.Generator):
        self.a = automaton
        self.rng = rng
        self.cells = world.cells  # starea curentă (o copie, se poate modifica)
        self.agents = world.agents
        self.shape = world.shape
        self.vectors = VECTORS_2D if world.ndim == 2 else VECTORS_1D
        self.neighbor_dirs = (
            DIRECTIONS[automaton.neighborhood] if world.ndim == 2 else list(VECTORS_1D)
        )
        self.species = list(automaton.agents)
        self.cell_index = {name: i for i, name in enumerate(automaton.cells)}

        # occ: indicele agentului din fiecare celulă (-1 = liberă), starea curentă
        self.occ = np.full(self.shape, -1, dtype=np.int64)
        for i, agent in enumerate(self.agents):
            self.occ[agent.pos] = i
        # ce percep agenții: lumea de la începutul generației
        self.seen_cells = self.cells.copy()
        self.seen_species = np.full(self.shape, -1, dtype=np.int64)
        for agent in self.agents:
            self.seen_species[agent.pos] = self.species.index(agent.species)

    def run(self) -> AgentWorld:
        for i in self._order():
            agent = self.agents[i]
            if agent.alive:  # poate a fost mâncat între timp
                self._do_all(agent, self.a.agents[agent.species].actions)
        alive = sorted((a for a in self.agents if a.alive), key=lambda a: a.pos)
        return AgentWorld(self.cells, [Agent(a.species, a.pos, a.attrs) for a in alive])

    def _order(self) -> list[int]:
        n = len(self.agents)
        if self.a.order == "bottom_up":  # rândurile de jos primele
            return sorted(range(n), key=lambda i: (-self.agents[i].pos[0], self.agents[i].pos))
        return [int(i) for i in self.rng.permutation(n)]

    # ----------------------------------------------------------------------- #
    # Geometrie
    # ----------------------------------------------------------------------- #
    def _shift(self, pos: Pos, direction: str) -> Pos | None:
        """Poziția vecină în direcția dată; None dacă iese din grilă (margine fixed)."""
        vec = self.vectors.get(direction)
        if vec is None:
            raise ValueError(f"direcția '{direction}' nu există într-o grilă {len(self.shape)}D")
        new = tuple(p + d for p, d in zip(pos, vec, strict=True))
        if self.a.boundary == Boundary.WRAP:
            return tuple(p % s for p, s in zip(new, self.shape, strict=True))
        if all(0 <= p < s for p, s in zip(new, self.shape, strict=True)):
            return new
        return None

    def _absolute(self, agent: Agent, direction: str) -> str:
        """forward / back / left / right -> o direcție fixă, după `dir`-ul agentului."""
        if direction not in ("forward", "back", "left", "right"):
            return direction
        if len(self.shape) == 1 and direction in ("left", "right"):
            raise ValueError("într-o grilă 1D nu există stânga / dreapta, doar forward / back")
        turn = {"forward": 0, "right": 2, "back": 4, "left": -2}[direction]
        return COMPASS[(COMPASS.index(str(agent.attrs["dir"])) + turn) % 8]

    def _neighbors(self, pos: Pos) -> list[Pos]:
        return [p for d in self.neighbor_dirs if (p := self._shift(pos, d)) is not None]

    def _free(self, pos: Pos | None, onto: list[str] | None = None) -> bool:
        if pos is None or self.occ[pos] != -1:
            return False
        return onto is None or self.a.cells[self.cells[pos]] in onto

    def _free_anywhere(self, onto: list[str] | None) -> list[Pos]:
        mask = self.occ == -1
        if onto is not None:
            mask &= np.isin(self.cells, [self.cell_index[c] for c in onto])
        return [tuple(int(i) for i in p) for p in np.argwhere(mask)]

    def _pick(self, options: list):
        return options[int(self.rng.integers(len(options)))]

    def _place(self, agent: Agent, pos: Pos) -> None:
        index = self.occ[agent.pos]  # celula agentului conține indicele lui
        self.occ[agent.pos] = -1
        self.occ[pos] = index
        agent.pos = pos

    # ----------------------------------------------------------------------- #
    # Formule: ce percepe agentul
    # ----------------------------------------------------------------------- #
    def _eval(self, agent: Agent, text: str | float):
        spec = self.a.agents[agent.species]
        numeric = frozenset(k for k in spec.attributes if k != "dir")
        formula = agent_formula(text, numeric, frozenset(self.a.cells), frozenset(self.a.states))
        env = {k: v for k, v in agent.attrs.items() if k != "dir"}
        env.update(
            count=lambda name: self._count(agent, name),
            occupied=lambda: sum(self.seen_species[p] >= 0 for p in self._neighbors(agent.pos)),
            gap=lambda: self._gap(agent),
            on=lambda name: int(self.seen_cells[agent.pos] == self.cell_index[name]),
        )
        return formula.evaluate(env)

    def _count(self, agent: Agent, name: str) -> int:
        cells = self._neighbors(agent.pos)
        if name in self.cell_index:
            return sum(self.seen_cells[p] == self.cell_index[name] for p in cells)
        return sum(self.seen_species[p] == self.species.index(name) for p in cells)

    def _gap(self, agent: Agent) -> int:
        direction = self._absolute(agent, "forward")
        pos, gap = agent.pos, 0
        while gap < self.cells.size:
            pos = self._shift(pos, direction)
            if pos is None or self.seen_species[pos] != -1:
                break
            gap += 1
        return gap

    # ----------------------------------------------------------------------- #
    # Acțiuni
    # ----------------------------------------------------------------------- #
    def _do_all(self, agent: Agent, actions: list[Action]) -> None:
        for action in actions:
            if not agent.alive:
                return
            if not self._do(agent, action):
                self._do_all(agent, action.else_)

    def _do(self, agent: Agent, action: Action) -> bool:
        """Execută o acțiune; întoarce False dacă nu s-a putut face."""
        if action.if_ is not None and not self._eval(agent, action.if_):
            return False
        if action.probability is not None and self.rng.random() >= action.probability:
            return False
        match action:
            case Turn():
                agent.attrs["dir"] = self._absolute(agent, action.dir)
            case Paint():
                self.cells[agent.pos] = self.cell_index[action.cell]
            case Move():
                return self._move(agent, action)
            case Eat():
                return self._eat(agent, action)
            case Reproduce():
                return self._reproduce(agent, action)
            case Set():
                agent.attrs[action.attr] = to_python(self._eval(agent, action.value))
            case Die():
                agent.alive = False
                self.occ[agent.pos] = -1
        return True

    def _move(self, agent: Agent, action: Move) -> bool:
        if action.to == "anywhere":
            free = [p for p in self._free_anywhere(action.onto) if p != agent.pos]
            if not free:
                return False
            self._place(agent, self._pick(free))
            return True

        steps = int(to_python(self._eval(agent, action.steps)))
        if steps <= 0:
            return True  # nu are de mers nicăieri
        for option in action.options():
            directions = self.neighbor_dirs if option == ["neighbor"] else option
            paths = [self._walk(agent, self._absolute(agent, d), steps, action.onto)
                     for d in directions]  # fmt: skip
            paths = [p for p in paths if p is not None]
            if paths:
                self._place(agent, self._pick(paths))
                return True
        return False

    def _walk(self, agent: Agent, direction: str, steps: int, onto: list[str] | None) -> Pos | None:
        """Unde ajunge agentul mergând `steps` celule; None dacă nici prima nu e liberă."""
        pos, last = agent.pos, None
        for _ in range(steps):
            pos = self._shift(pos, direction)
            if not self._free(pos, onto):
                break
            last = pos
        return last

    def _eat(self, agent: Agent, action: Eat) -> bool:
        neighbors = self._neighbors(agent.pos)
        if action.food in self.cell_index:
            food = self.cell_index[action.food]
            targets = [p for p in neighbors if self._free(p) and self.cells[p] == food]
        else:
            targets = [
                p for p in neighbors
                if self.occ[p] != -1 and self.agents[self.occ[p]].species == action.food
            ]  # fmt: skip
        if not targets:
            return False
        target = self._pick(targets)
        if action.food in self.cell_index:
            self.cells[target] = 0  # celula devine prima stare (ex. EMPTY)
        else:
            prey = self.agents[self.occ[target]]
            prey.alive = False
            self.occ[target] = -1
        self._place(agent, target)
        for attr, amount in action.gain.items():
            agent.attrs[attr] = to_python(agent.attrs[attr] + amount)
        return True

    def _reproduce(self, agent: Agent, action: Reproduce) -> bool:
        if action.where == "anywhere":
            targets = self._free_anywhere(action.onto)
        else:
            targets = [p for p in self._neighbors(agent.pos) if self._free(p, action.onto)]
        if not targets:
            return False
        child = new_agent(agent.species, self._pick(targets), self.a)
        self.agents.append(child)
        self.occ[child.pos] = len(self.agents) - 1
        for attr, amount in action.cost.items():
            agent.attrs[attr] = to_python(agent.attrs[attr] - amount)
        return True
