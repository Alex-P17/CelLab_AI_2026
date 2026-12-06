---
tags: [cellab, fisier]
fisier: backend/src/cellab/storage.py
---
# storage.py

**Rol:** **salvarea și recuperarea** simulărilor. Argumentarea formatului: [[Pas 4 - Salvare si recuperare]].

| Funcție | Ce face |
|---|---|
| `save_run(run, "planor")` | scrie `results/planor.json` (sau calea dată, dacă se termină în `.json`). Creează folderul dacă lipsește |
| `load_run("planor")` | citește fișierul, validează din nou automatul și experimentul, reface `Run` |
| `list_runs()` | numele simulărilor din `results/` |

## Formatul
```json
{
  "automaton":   { ... },
  "experiment":  { ... },
  "generation":  8,
  "generations": { "0": [".#......", ...], "8": [...] },
  "rng":         { ... }
}
```
- `automaton`: copie completă, scrisă cu `dump_automaton`, ca să rămână `"from"`;
- `experiment`: inclusiv seed-ul efectiv;
- `generations`: grilele păstrate, ca text, cu aceleași simboluri ca în terminal. Cheile sunt șiruri (`"0"`, `"8"`), pentru că JSON nu permite chei numerice;
- generația curentă e întotdeauna printre cele păstrate;
- `rng`: starea generatorului de numere aleatoare, ca o simulare cu probabilități să continue **identic** după încărcare.

Forma unei generații depinde de automat ([[world.py]], `encode` / `decode`):
| Automat | Generația salvată |
|---|---|
| `rule`, `table` | `[".#..", "#.#."]` |
| `field` | `["0 1 2", "2 8 1"]` |
| `agents` | `{"cells": ["...."], "agents": [{"species": "FOX", "pos": [2, 3], "energy": 4}]}` |

## Pașii la încărcare
1. verifică existența fișierului;
2. `parse_automaton` și `Experiment.model_validate`, adică validare completă;
3. transformă textul înapoi în lume (`decode`) și reface generatorul de numere aleatoare;
4. verifică faptul că generația curentă există în fișier.

## Decizii
- **JSON, nu `pickle`.** `pickle` execută cod la încărcare (periculos), se strică între versiuni de Python și nu poate fi citit de om.
- **Grilele ca text**, nu ca liste de numere. Un fișier salvat se poate deschide și verifica direct.
- **`encoding="utf-8"` și `ensure_ascii=False`**: diacriticele din descrieri rămân corecte și pe Windows.
