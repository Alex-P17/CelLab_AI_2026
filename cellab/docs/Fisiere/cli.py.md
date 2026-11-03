---
tags: [cellab, fisier]
fisier: backend/src/cellab/cli.py
---
# cli.py

**Rol:** comenzile din terminal. Se rulează din `backend/`, cu `uv run cellab <comandă>`.

| Comandă | Ce face |
|---|---|
| `list` | automatele din `automata/`, experimentele din `experiments/`, simulările din `results/` |
| `run <experiment> [--save NUME]` | rulează experimentul, afișează generațiile păstrate și, opțional, salvează |
| `resume <NUME> --steps N` | încarcă simularea, afișează generația la care a rămas, continuă N generații, afișează și salvează la loc |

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
- **Ieșirea forțată la UTF-8** (`sys.stdout.reconfigure`), ca diacriticele să apară corect în terminalul Windows.
- **Erorile așteptate** (date greșite, fișiere lipsă) apar ca `Eroare: …`, cu cod de ieșire 1. Bug-urile reale nu sunt ascunse.
