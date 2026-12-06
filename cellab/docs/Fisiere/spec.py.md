---
tags: [cellab, fisier]
fisier: backend/src/cellab/spec.py
---
# spec.py

**Rol:** definește **formatul JSON al unui automat** pentru cele patru automate generale și îl validează. E fișierul central: toate celelalte se bazează pe el.

## Conținut
**Enumerări** (valori permise în JSON):
- `Neighborhood`: `moore`, `von_neumann`; `MAX_NEIGHBORS = {moore: 8, von_neumann: 4}`;
- `Boundary`: `wrap`, `fixed`;
- `Operator`: `eq`, `ne`, `gt`, `gte`, `lt`, `lte`, `in`, `not_in`.

**`Strict`**: baza tuturor modelelor. `extra="forbid"` face ca un câmp necunoscut să fie o eroare.

**Reguli locale**
- `Condition`: `{"count": "ALIVE", "op": "in", "value": [2, 3]}`, cu verificarea că `in` / `not_in` primesc liste. `count` poate fi și o listă de stări (`["I1", "I2", "I3"]`), iar `value` poate fi numele altei stări (`"count": "B", "op": "gt", "value": "A"`: mai mulți vecini B decât A);
- `Rule`: `from`, `to`, `when`, opțional `probability` și `per_neighbor`. În Python câmpul se numește `from_`, pentru că `from` e cuvânt rezervat, dar în JSON se scrie `from`;
- `RuleAutomaton`: verifică stările unice, stările folosite în reguli și numărul posibil de vecini.

**Câmpuri numerice**
- `FieldAutomaton`: `values` (`int` / `float`), `decimals`, `neighborhood`, `boundary` și `formula`. Formula e verificată la încărcare (`field_formula`), cu variabilele `x`, `N`, `NE`, …, `NW`, `sum`, `mean`. Vezi [[formula.py]].

**Agenți**
- acțiunile `Turn`, `Paint`, `Move`, `Eat`, `Reproduce`, `Set`, `Die`, alese după `"do"`; toate au `if`, `probability`, `else`;
- `Species`: `attributes` (valorile inițiale; `dir` e o direcție, restul numere) și `actions`;
- `AgentAutomaton`: `cells`, `agents`, `cell_rules`, `order`. Verifică: nume unice (o stare de celulă nu poate fi și tip de agent), fiecare formulă, fiecare atribut folosit, stările din `paint` / `onto`, direcțiile din `move`, `dir` acolo unde e nevoie de el. Mesajele spun agentul: `agentul 'ANT': 'turn' cere atributul 'dir'`. Vezi [[agents.py]].

**Tabel 1D**
- `TableAutomaton`: `rule_number` (0–255) **sau** `table`;
- `lookup()` întoarce tabelul ca listă de 8 valori, indexată după `4·stânga + 2·centru + dreapta`. Pentru `rule_number`, bitul `i` al numărului e starea nouă pentru combinația `i`.

**Comun**
- `Automaton = RuleAutomaton | TableAutomaton | FieldAutomaton | AgentAutomaton`, ales după `kind`;
- `symbols` (opțional, la toate automatele cu stări): câte un caracter pe stare, folosit în grilele text, ex. `"AB"` la Voter. Implicit `.#*+@%&o`;
- `parse_automaton(dict)`: validează;
- `dump_automaton(automaton)`: inversul; păstrează `"from"`, folosit la salvare;
- `load_automaton("game_of_life")`: citește `automata/game_of_life.json`;
- `list_automata()`.

## Valori implicite
| Câmp | Implicit | Motiv |
|---|---|---|
| `neighborhood` | `moore` | cea mai frecventă în exemple |
| `boundary` | `wrap` | fără efecte la margini; standard pentru Game of Life |
| `states` (table) | `["0", "1"]` | automatele 1D au 2 stări |
| `neighborhood` / `boundary` (field) | `von_neumann` / `fixed` | ca în Sandpile din enunț (N, S, E, V; grăunțele ies din grilă) |
| `order` (agents) | `random` | niciun agent nu e favorizat |

## Decizii
- **Validarea semantică stă lângă model** (`@model_validator`), nu într-un fișier separat. Cine citește modelul vede și regulile lui.
- **Mesajele de eroare spun regula și starea greșite**: `regula 2: starea 'ZOMBIE' nu e declarată în 'states'`. Vezi [[Validare]].
- **Două forme pentru tabel**: `rule_number` e compact și standard; `table` e mai ușor de citit și corespunde direct felului în care enunțul scrie Rule 30 (`111 -> 0` …).

Pentru un automat general nou: un model nou cu `kind: Literal["..."]`, adăugat în `Automaton`. Vezi [[De ce un proiect minimal]].
