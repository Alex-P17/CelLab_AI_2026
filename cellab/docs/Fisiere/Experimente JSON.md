---
tags: [cellab, fisier, date]
fisier: backend/experiments/
---
# Experimente JSON

`backend/experiments/`: experimente gata de rulat (`uv run cellab run <nume>`). Formatul e definit în [[experiment.py]].

| Fișier | Automat | Stare inițială | Generații | Ce arată |
|---|---|---|---|---|
| `blinker.json` | game_of_life | manual | 4 | oscilație cu perioada 2 |
| `glider.json` | game_of_life | manual | 8 | deplasare pe diagonală; trecere peste margine (wrap) |
| `game_of_life_random.json` | game_of_life | random 30%, 15×30, seed 42 | 30 | stare generată; `store_intermediate: false` |
| `brians_brain.json` | brians_brain | **exemplul din enunț** | 4 | ciclul FIRING → DYING → OFF |
| `forest_fire.json` | forest_fire | **exemplul din enunț** | 6 | focul se extinde, apoi pădurea arde complet |
| `rule_30.json` | rule_30 | **exemplul din enunț** (`0000001000000`) | 6 | triunghiul Rule 30 |
| `traffic.json` | traffic | **exemplul din enunț** (`. . C . C C . . C .`) | 5 | mașinile avansează pe drum circular |

## Exemple
Manual (fără `shape`: dimensiunea se deduce din desen):
```json
{
  "automaton": "forest_fire",
  "generations": 6,
  "store_intermediate": true,
  "initial": { "type": "manual", "rows": ["####.", "##.##", ".#*##", "#####"] }
}
```
Simbolurile urmează ordinea din `states`: `.` = EMPTY, `#` = TREE, `*` = FIRE. Grila e exact cea din enunț (T T T T . / T T . T T / . T F T T / T T T T T).

Aleator:
```json
{
  "automaton": "game_of_life",
  "generations": 30,
  "store_intermediate": false,
  "initial": { "type": "random", "weights": { "ALIVE": 0.3 } },
  "shape": [15, 30],
  "seed": 42
}
```

Testul `test_fiecare_experiment_din_folder_ruleaza` rulează automat **toate** fișierele din acest folder, deci un exemplu stricat e prins imediat.
