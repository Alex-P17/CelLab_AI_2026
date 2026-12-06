---
tags: [cellab, fisier, date]
fisier: backend/automata/
---
# Automate JSON

`backend/automata/`: automatele concrete, **toate cele 15 din enunț** (unele în două variante) plus Game of Life. Formatul e definit în [[spec.py]].

| Fișier | `kind` | Stări / agenți | Vecinătate | Margine | Enunț |
|---|---|---|---|---|---|
| `game_of_life.json` | rule | DEAD, ALIVE | moore | wrap | referința clasică |
| `rule_30.json` | table | 0, 1 | — | wrap | 1 |
| `brians_brain.json` | rule | OFF, FIRING, DYING | moore | wrap | 2 |
| `cyclic.json` | rule | 0, 1, 2, 3 | moore | wrap | 3 |
| `langtons_ant.json` | agents | WHITE, BLACK + ANT | — | wrap | 4 |
| `forest_fire.json` | rule | EMPTY, TREE, FIRE | von_neumann | fixed | 5 (determinist) |
| `forest_fire_stochastic.json` | rule | EMPTY, TREE, FIRE | von_neumann | wrap | 5 (cu p și q) |
| `sandpile.json` | field | numere întregi | von_neumann | fixed | 6 |
| `traffic.json` | table | EMPTY, CAR | — | wrap | 7 (simplu, Rule 184) |
| `traffic_speed.json` | agents | EMPTY + CAR (dir, speed) | — | wrap | 7 (cu viteze) |
| `predator_prey.json` | agents | EMPTY + RABBIT (age), FOX (energy) | moore | wrap | 8 |
| `epidemic.json` | rule | S, I1, I2, I3, R | moore | fixed | 9 (determinist) |
| `epidemic_stochastic.json` | rule | S, I1, I2, I3, R | moore | wrap | 9 (probabilist) |
| `schelling.json` | agents | EMPTY + A, B | moore | wrap | 10 |
| `voter.json` | rule | A, B | moore | wrap | 11 |
| `crystal_growth.json` | rule | EMPTY, CRYSTAL | von_neumann | fixed | 12 |
| `diffusion.json` | field | numere reale (2 zecimale) | von_neumann | wrap | 13 |
| `falling_sand.json` | agents | EMPTY + SAND, WATER, ROCK | moore | fixed | 14 |
| `ecosystem.json` | agents | EMPTY, GRASS + RABBIT, FOX (energy) | moore | wrap | 15 |

## Cum se citesc (câte unul din fiecare fel)
**Game of Life** (`rule`)
```json
{ "from": "ALIVE", "to": "DEAD",  "when": [{ "count": "ALIVE", "op": "not_in", "value": [2, 3] }] },
{ "from": "DEAD",  "to": "ALIVE", "when": [{ "count": "ALIVE", "op": "eq", "value": 3 }] }
```
Vie cu un număr de vecini vii diferit de 2 sau 3 → moare. Moartă cu exact 3 vecini vii → se naște. În rest, nimic nu se schimbă (supraviețuirea nu cere o regulă).

**Voter** (`rule`, comparație între stări)
```json
{ "from": "A", "to": "B", "when": [{ "count": "B", "op": "gt", "value": "A" }] }
```

**Epidemic probabilist** (`rule`, probabilitate pe vecin)
```json
{ "from": "S", "to": "I1", "probability": 0.25, "per_neighbor": ["I1", "I2", "I3"] }
```

**Rule 30** (`table`): `"rule_number": 30`. **Traffic**: tabel explicit, `"111": 1, "110": 0, …`, adică Rule 184.

**Sandpile** (`field`)
```json
"formula": "x - 4 * (x >= 4) + (N >= 4) + (S >= 4) + (E >= 4) + (W >= 4)"
```

**Langton's Ant** (`agents`)
```json
"cells": ["WHITE", "BLACK"],
"symbols": ".#A",
"agents": {
  "ANT": {
    "attributes": { "dir": "N" },
    "actions": [
      { "do": "turn",  "dir": "right",  "if": "on(WHITE)", "else": [{ "do": "turn",  "dir": "left" }] },
      { "do": "paint", "cell": "BLACK", "if": "on(WHITE)", "else": [{ "do": "paint", "cell": "WHITE" }] },
      { "do": "move",  "to": "forward" }
    ]
  }
}
```
Exact textul din enunț: pe alb, dreapta + negru + înainte; altfel, stânga + alb + înainte.

## Abateri de la enunț, explicate
| Automat | Abaterea | Motiv |
|---|---|---|
| Predator–Prey | vulpea se înmulțește (energie ≥ 12, costă 6) | enunțul nu-i dă vulpii nicio regulă de înmulțire, deci vulpile ar dispărea mereu |
| Ecosystem | pragurile, câștigurile de energie și creșterea ierbii (0.1 lângă iarbă, 0.002 altfel) | enunțul spune doar „after some growth condition”, „energy > threshold” |
| Diffusion | `wrap` și 2 zecimale | pe `wrap` căldura se păstrează; rotunjirea face ca simularea să ajungă la o stare stabilă |
| Epidemic | „după N pași” = stările I1, I2, I3 | fără contor pe celulă, vezi [[Clasificarea automatelor]] |

Pe o grilă mică, populațiile din Predator–Prey și Ecosystem cresc și apoi una se stinge. E comportamentul obișnuit al acestor modele pe grile mici, nu o eroare.

## De ce așa
- **Toate sunt din enunț**, cu aceleași stări și reguli. Exemplele din enunț sunt folosite ca experimente și teste.
- **Simbolurile din enunț** acolo unde enunțul folosește litere (`A A B A`, `. . C . C C`, `S I R`).
- **Toți parametrii sunt folosiți efectiv**: Moore și von Neumann; wrap și fixed; 2–5 stări; `rule_number` și `table`; `int` și `float`; 1D și 2D la agenți.

Cum adaugi unul: [[Cum adaug un automat]].
