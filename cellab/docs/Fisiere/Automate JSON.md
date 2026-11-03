---
tags: [cellab, fisier, date]
fisier: backend/automata/
---
# Automate JSON

`backend/automata/`: automatele concrete. Formatul e definit în [[spec.py]].

| Fișier | Automat general | Stări | Vecinătate | Margine | Sursa |
|---|---|---|---|---|---|
| `game_of_life.json` | reguli locale | DEAD, ALIVE | moore | wrap | reperul clasic (referință în enunț) |
| `brians_brain.json` | reguli locale | OFF, FIRING, DYING | moore | wrap | enunț, exemplul 2 |
| `forest_fire.json` | reguli locale | EMPTY, TREE, FIRE | von_neumann | fixed | enunț, exemplul 5 (varianta deterministă) |
| `rule_30.json` | tabel 1D | 0, 1 | — | wrap | enunț, exemplul 1 |
| `traffic.json` | tabel 1D | EMPTY, CAR | — | wrap | enunț, exemplul 7 (varianta simplă) |

## Cum se citesc
**Game of Life**
```json
{ "from": "ALIVE", "to": "DEAD",  "when": [{ "count": "ALIVE", "op": "not_in", "value": [2, 3] }] },
{ "from": "DEAD",  "to": "ALIVE", "when": [{ "count": "ALIVE", "op": "eq", "value": 3 }] }
```
Vie cu un număr de vecini vii diferit de 2 sau 3 → moare. Moartă cu exact 3 vecini vii → se naște. În rest, nimic nu se schimbă (supraviețuirea nu cere o regulă).

**Forest Fire**
```json
{ "from": "FIRE", "to": "EMPTY" },
{ "from": "TREE", "to": "FIRE", "when": [{ "count": "FIRE", "op": "gte", "value": 1 }] }
```
„EMPTY → EMPTY” din enunț nu cere regulă: e comportamentul implicit.

**Rule 30**: `"rule_number": 30`. **Traffic**: tabel explicit, `"111": 1, "110": 0, "101": 1, "100": 1, "011": 1, "010": 0, "001": 0, "000": 0`, adică Rule 184. Vezi [[Clasificarea automatelor]].

## De ce aceste 5
- **Toate sunt din enunț** (plus Game of Life, referința clasică).
- **Ambele automate generale**: 3 de reguli locale, 2 de tabel 1D.
- **Toți parametrii sunt folosiți efectiv**: Moore și von Neumann; wrap și fixed; 2 și 3 stări; `rule_number` și `table`.

Cum adaugi unul: [[Cum adaug un automat]].
