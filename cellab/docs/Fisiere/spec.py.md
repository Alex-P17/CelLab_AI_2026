---
tags: [cellab, fisier]
fisier: backend/src/cellab/spec.py
---
# spec.py

**Rol:** definește **formatul JSON al unui automat** pentru cele două automate generale și îl validează. E fișierul central: toate celelalte se bazează pe el.

## Conținut
**Enumerări** (valori permise în JSON):
- `Neighborhood`: `moore`, `von_neumann`; `MAX_NEIGHBORS = {moore: 8, von_neumann: 4}`;
- `Boundary`: `wrap`, `fixed`;
- `Operator`: `eq`, `ne`, `gt`, `gte`, `lt`, `lte`, `in`, `not_in`.

**`Strict`**: baza tuturor modelelor. `extra="forbid"` face ca un câmp necunoscut să fie o eroare.

**Reguli locale**
- `Condition`: `{"count": "ALIVE", "op": "in", "value": [2, 3]}`, cu verificarea că `in` / `not_in` primesc liste;
- `Rule`: `from`, `to`, `when`. În Python câmpul se numește `from_`, pentru că `from` e cuvânt rezervat, dar în JSON se scrie `from`;
- `RuleAutomaton`: verifică stările unice, stările folosite în reguli și numărul posibil de vecini.

**Tabel 1D**
- `TableAutomaton`: `rule_number` (0–255) **sau** `table`;
- `lookup()` întoarce tabelul ca listă de 8 valori, indexată după `4·stânga + 2·centru + dreapta`. Pentru `rule_number`, bitul `i` al numărului e starea nouă pentru combinația `i`.

**Comun**
- `Automaton = RuleAutomaton | TableAutomaton`, ales după `kind`;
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

## Decizii
- **Validarea semantică stă lângă model** (`@model_validator`), nu într-un fișier separat. Cine citește modelul vede și regulile lui.
- **Mesajele de eroare spun regula și starea greșite**: `regula 2: starea 'ZOMBIE' nu e declarată în 'states'`. Vezi [[Validare]].
- **Două forme pentru tabel**: `rule_number` e compact și standard; `table` e mai ușor de citit și corespunde direct felului în care enunțul scrie Rule 30 (`111 -> 0` …).

Pentru un automat general nou: un model nou cu `kind: Literal["..."]`, adăugat în `Automaton`. Vezi [[De ce un proiect minimal]].
