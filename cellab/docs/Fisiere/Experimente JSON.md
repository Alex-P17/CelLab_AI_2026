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
| `rule_30.json` | rule_30 | **exemplul din enunț** (`0000001000000`) | 6 | triunghiul Rule 30 |
| `brians_brain.json` | brians_brain | **exemplul din enunț** | 4 | ciclul FIRING → DYING → OFF |
| `cyclic.json` | cyclic | random, 20×40 | 30 | regiunile cu aceeași stare cresc și se rotesc |
| `langtons_ant.json` | langtons_ant | o furnică în centru, 21×21 | 200 | drumul furnicii |
| `forest_fire.json` | forest_fire | **exemplul din enunț** | 6 | focul se extinde, apoi pădurea arde complet |
| `forest_fire_stochastic.json` | forest_fire_stochastic | random 60% copaci, 1% foc | 20 | copacii cresc la loc, fulgerele aprind |
| `sandpile.json` | sandpile | **exemplul din enunț** (`0 1 2 / 2 8 1 / 1 2 0`) | 3 | prăbușiri succesive |
| `sandpile_tower.json` | sandpile | 64 de grăunțe în centru, 9×9 | 40 | grămada se întinde simetric până devine stabilă |
| `traffic.json` | traffic | **exemplul din enunț** (`. . C . C C . . C .`) | 5 | mașinile avansează pe drum circular |
| `traffic_speed.json` | traffic_speed | random 25% mașini, 60 de celule | 15 | ambuteiaje care apar din frânări aleatoare |
| `predator_prey.json` | predator_prey | random 20% iepuri, 1% vulpi, 25×50 | 30 | iepurii se înmulțesc, vulpile îi urmează |
| `epidemic.json` | epidemic | 3 infectați | 8 | infecția se extinde, apoi toți se vindecă |
| `epidemic_stochastic.json` | epidemic_stochastic | random 2% infectați | 15 | epidemie probabilistă |
| `schelling.json` | schelling | random 40% A, 40% B | 15 | grupurile se separă |
| `voter.json` | voter | **exemplul din enunț** (`A A B A / B B A A / A B B B`) | 3 | ajunge într-o stare stabilă după un pas |
| `voter_random.json` | voter | random 50%, 20×40 | 10 | se formează regiuni de opinie |
| `crystal_growth.json` | crystal_growth | **un cristal în centru** (ca în enunț), 15×15 | 7 | model de fulg |
| `diffusion.json` | diffusion | **exemplul din enunț** (`100` în centru) | 10 | tinde spre 11,11 peste tot |
| `falling_sand.json` | falling_sand | nisip, apă și o poliță de piatră | 12 | nisipul se adună în grămadă, apa curge lateral |
| `ecosystem.json` | ecosystem | random iarbă, iepuri, vulpi, 20×40 | 30 | iarba e mâncată și crește la loc |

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
Simbolurile urmează ordinea din `states` (sau `symbols`, dacă automatul îl are): `.` = EMPTY, `#` = TREE, `*` = FIRE.

Aleator, cu agenți:
```json
{
  "automaton": "predator_prey",
  "generations": 30,
  "initial": { "type": "random", "weights": { "RABBIT": 0.2, "FOX": 0.01 } },
  "shape": [25, 50],
  "seed": 5
}
```

Câmp numeric:
```json
{ "automaton": "sandpile", "generations": 3, "initial": { "type": "manual", "rows": ["0 1 2", "2 8 1", "1 2 0"] } }
{ "automaton": "sandpile", "generations": 50, "initial": { "type": "uniform", "low": 0, "high": 6 }, "shape": [20, 20] }
```

Testul `test_fiecare_experiment_din_folder_ruleaza` rulează automat **toate** fișierele din acest folder, deci un exemplu stricat e prins imediat.
