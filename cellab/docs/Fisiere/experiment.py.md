---
tags: [cellab, fisier]
fisier: backend/src/cellab/experiment.py
---
# experiment.py

**Rol:** **parametrii experimentului**, starea inițială și rularea simulării.

## Parametri: `Experiment`
| Câmp | Ce înseamnă | Cerința din enunț |
|---|---|---|
| `automaton` | numele automatului din `automata/` | — |
| `generations` | câte generații se simulează | „number of generations” |
| `store_intermediate` | `true` = toate generațiile; `false` = doar prima și ultima | „whether to store or not intermediate generations” |
| `initial` | starea inițială (vezi mai jos) | „initial world can either be set or generated” |
| `shape` | dimensiunea lumii, doar pentru `random` | — |
| `seed` | pentru `random`; dacă lipsește, se alege și se păstrează | reproductibilitate |

**Starea inițială**, după `type`:
- `{"type": "manual", "rows": ["..#..", ".#.#."]}`: desenată ca text ([[grid.py]]);
- `{"type": "random", "weights": {"ALIVE": 0.3}}`: fiecare celulă e ALIVE cu probabilitatea 0,3, iar în rest e prima stare (DEAD).

`load_experiment("glider")` citește `experiments/glider.json`, sau orice cale către un JSON.

## Simularea
```python
@dataclass
class Run:
    automaton    # automatul
    experiment   # parametrii (cu seed-ul efectiv)
    generation   # generația curentă (0 = starea inițială)
    current      # grila curentă
    stored       # generațiile păstrate: {număr: grilă}
```
| Funcție | Ce face |
|---|---|
| `initial_grid(automaton, experiment)` | construiește generația 0; verifică stările și dimensiunea (1D / 2D) |
| `start(experiment)` | încarcă automatul, alege seed-ul dacă e nevoie, creează generația 0 |
| `advance(run, steps)` | aplică `step` de `steps` ori; păstrează generațiile după `store_intermediate` |
| `simulate(experiment)` | `start` + `advance(experiment.generations)` |

## Decizii
- **Separat de automat**: același automat, cu experimente diferite. Vezi [[Pas 3 - Experimentul]].
- **`random` cere `shape`; `manual` nu**, pentru că dimensiunea se deduce din desen. `shape` sau `seed` la `manual` sunt respinse, ca să nu existe parametri care par să conteze, dar sunt ignorați.
- **Probabilitatea rămasă revine primei stări.** Scrii doar ce te interesează: `{"ALIVE": 0.3}`.
- **Seed-ul ales automat se păstrează în `run.experiment`**, deci se salvează și simularea poate fi reprodusă.
- **`advance` poate fi apelat de mai multe ori**: o simulare încărcată de pe disc se continuă la fel ca una nouă.
- **La `store_intermediate: false`**, înainte de fiecare pas se șterge generația precedentă, cu excepția celei inițiale. În memorie rămân doar generația 0 și cea curentă.
