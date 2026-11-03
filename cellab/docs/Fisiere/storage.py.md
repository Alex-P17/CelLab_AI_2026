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
  "generations": { "0": [".#......", ...], "8": [...] }
}
```
- `automaton`: copie completă, scrisă cu `dump_automaton`, ca să rămână `"from"`;
- `experiment`: inclusiv seed-ul efectiv;
- `generations`: grilele păstrate, ca text, cu aceleași simboluri ca în terminal. Cheile sunt șiruri (`"0"`, `"8"`), pentru că JSON nu permite chei numerice;
- generația curentă e întotdeauna printre cele păstrate.

## Pașii la încărcare
1. verifică existența fișierului;
2. `parse_automaton` și `Experiment.model_validate`, adică validare completă;
3. transformă textul înapoi în grile (`from_rows`);
4. verifică faptul că generația curentă există în fișier.

## Decizii
- **JSON, nu `pickle`.** `pickle` execută cod la încărcare (periculos), se strică între versiuni de Python și nu poate fi citit de om.
- **Grilele ca text**, nu ca liste de numere. Un fișier salvat se poate deschide și verifica direct.
- **`encoding="utf-8"` și `ensure_ascii=False`**: diacriticele din descrieri rămân corecte și pe Windows.
