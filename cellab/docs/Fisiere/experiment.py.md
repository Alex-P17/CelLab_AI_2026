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
| `shape` | dimensiunea lumii, pentru `random` / `uniform` | — |
| `seed` | starea inițială aleatoare **și** regulile cu probabilitate / agenții; dacă lipsește, se alege și se păstrează | reproductibilitate |

**Starea inițială**, după `type`:
- `{"type": "manual", "rows": ["..#..", ".#.#."]}`: desenată ca text ([[grid.py]]);
- `{"type": "random", "weights": {"ALIVE": 0.3}}`: fiecare celulă e ALIVE cu probabilitatea 0,3, iar în rest e prima stare (DEAD). La agenți, ponderile pot fi și pe tipuri de agenți: `{"RABBIT": 0.2, "FOX": 0.01}`;
- `{"type": "uniform", "low": 0, "high": 7}`: doar la câmpuri numerice; fiecare celulă primește un număr aleator între `low` și `high`.

`load_experiment("glider")` citește `experiments/glider.json`, sau orice cale către un JSON.

## Simularea
```python
@dataclass
class Run:
    automaton    # automatul
    experiment   # parametrii (cu seed-ul efectiv)
    generation   # generația curentă (0 = starea inițială)
    current      # lumea curentă (grilă sau AgentWorld, vezi world.py)
    stored       # generațiile păstrate: {număr: lume}
    rng          # generatorul de numere aleatoare (se salvează și el)
```
| Funcție | Ce face |
|---|---|
| `initial_world(automaton, experiment, rng)` | construiește generația 0; verifică stările și dimensiunea (1D / 2D) |
| `start(experiment)` | încarcă automatul, alege seed-ul dacă lipsește, creează generatorul și generația 0 |
| `advance(run, steps)` | aplică `step` de `steps` ori; păstrează generațiile după `store_intermediate` |
| `simulate(experiment)` | `start` + `advance(experiment.generations)` |

## Decizii
- **Separat de automat**: același automat, cu experimente diferite. Vezi [[Pas 3 - Experimentul]].
- **`random` / `uniform` cer `shape`; `manual` nu**, pentru că dimensiunea se deduce din desen. `shape` la `manual` e respins, ca să nu existe parametri care par să conteze, dar sunt ignorați. `seed` e permis și la `manual`, pentru că regulile cu probabilitate și agenții îl folosesc.
- **Un singur generator (`rng`) pentru toată simularea**, pornit din `seed`: întâi starea inițială, apoi fiecare generație. Starea lui se salvează, deci o simulare stocastică reluată după salvare continuă identic.
- **Probabilitatea rămasă revine primei stări.** Scrii doar ce te interesează: `{"ALIVE": 0.3}`.
- **Seed-ul ales automat se păstrează în `run.experiment`**, deci se salvează și simularea poate fi reprodusă.
- **`advance` poate fi apelat de mai multe ori**: o simulare încărcată de pe disc se continuă la fel ca una nouă.
- **La `store_intermediate: false`**, înainte de fiecare pas se șterge generația precedentă, cu excepția celei inițiale. În memorie rămân doar generația 0 și cea curentă.
