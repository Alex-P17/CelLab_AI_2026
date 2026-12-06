---
tags: [cellab, fisier]
fisier: backend/src/cellab/cli.py
---
# cli.py

**Rol:** comenzile din terminal. Se rulează din `cellab/backend/`, cu `uv run cellab <comandă>`.

| Comandă | Ce face |
|---|---|
| `list` | automatele din `automata/`, experimentele din `experiments/`, simulările din `results/` |
| `run <experiment> [--save NUME]` | rulează experimentul, afișează generațiile păstrate și, opțional, salvează |
| `resume <NUME> --steps N` | încarcă simularea, afișează generația la care a rămas, continuă N generații, afișează și salvează la loc |
| `dataset <AUTOMAT> [--seed N]` | construiește setul de date pentru rețeaua neuronală ([[Livrabilul 3 - Reteaua neuronala]]) |
| `learn <AUTOMAT> [--quick]` | antrenează și evaluează rețeaua; scrie raportul și `cnn.pt` |
| `predict <AUTOMAT> --seed N [--boards M]` | rețeaua salvată lângă simulator, pe grile noi; celulele greșite apar ca `X` |

`<experiment>` poate fi un nume din `experiments/` (`glider`) sau o cale către un JSON.

## Exemplu de ieșire
```
Automat: Brian's Brain [rule]   Legendă: '.' = OFF, '#' = FIRING, '*' = DYING
--- generația 0 ---
..#..
.#.#.
.....
--- generația 1 ---
.#*#.
.*.*.
.#.#.
```

## Decizii
- **Fără logică de simulare.** Doar citește argumentele, apelează [[experiment.py]] / [[storage.py]] și afișează.
- **`argparse`**, din biblioteca standard.
- **PyTorch se importă doar în `learn` și `predict`**, ca restul comenzilor să meargă și fără el.
- **Ieșirea forțată la UTF-8** (`sys.stdout.reconfigure`), ca diacriticele să apară corect în terminalul Windows.
- **Erorile așteptate** (date greșite, fișiere lipsă) apar ca `Eroare: …`, cu cod de ieșire 1. Bug-urile reale nu sunt ascunse.
