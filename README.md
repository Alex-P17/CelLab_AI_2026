# CelLab: simulator de automate celulare

Proiect pentru disciplina **Inteligență Artificială**. **Livrabilul 2 (L6):** modelarea automatelor (lume, stări, reguli), parametrii experimentului, aplicarea regulilor, salvarea și recuperarea stării.

Cele 15 exemple din enunț au fost grupate în **4 automate generale** (vezi [`cellab/docs/Clasificarea automatelor.md`](cellab/docs/Clasificarea%20automatelor.md)). Toate patru sunt implementate, iar **toate cele 15 exemple** rulează:

| Automat general | Ideea | Automate concrete incluse |
|---|---|---|
| **Reguli locale** (`"kind": "rule"`) | starea nouă depinde de starea celulei și de **câți vecini** are în fiecare stare (opțional cu probabilitate) | Game of Life, Brian's Brain, Cyclic CA, Forest Fire (determinist și stocastic), Epidemic (determinist și probabilist), Voter, Crystal Growth |
| **Tabel 1D** (`"kind": "table"`) | starea nouă depinde de **configurația exactă** (stânga, centru, dreapta) | Rule 30, Traffic |
| **Câmpuri numerice** (`"kind": "field"`) | fiecare celulă conține un **număr**; valoarea nouă e o **formulă** din valorile vecinilor | Sandpile, Diffusion |
| **Agenți** (`"kind": "agents"`) | entități care **se mută** și au atribute (direcție, energie, viteză), cu acțiuni ca `move`, `eat`, `reproduce` | Langton's Ant, Traffic cu viteze, Predator–Prey, Schelling, Falling Sand, Ecosystem |

Un automat nou se adaugă **doar printr-un fișier JSON**, fără cod.

**Livrabilul 3 (L11):** set de date de generații + rețea neuronală (PyTorch) care învață regula Game of Life și generalizează: 100% pe grile nevăzute, de altă densitate și de 16 ori mai mari, 512 / 512 vecinătăți posibile corecte. Detalii și rezultate: [`cellab/docs/Livrabilul3/`](cellab/docs/Livrabilul3/Livrabilul%203%20-%20Reteaua%20neuronala.md).

Documentația completă (decizii și explicații pentru fiecare fișier) este în [`cellab/docs/`](cellab/docs/00%20-%20Index.md) și se poate deschide ca vault Obsidian.

---

## Instalare

Cerințe: **Git** și **[uv](https://docs.astral.sh/uv/)**. Python se instalează prin uv.

```bash
# uv (o singură dată)
# Windows (PowerShell):
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# macOS / Linux:
curl -LsSf https://astral.sh/uv/install.sh | sh

# proiectul
cd cellab/backend
uv python install 3.13
uv sync               # creează .venv și instalează versiunile exacte din uv.lock (inclusiv PyTorch)
uv run pytest         # toate testele trebuie să treacă
```

În VS Code: extensiile *Python* și *Ruff*, apoi `Ctrl+Shift+P` → *Python: Select Interpreter* → `backend/.venv`.

## Utilizare

Toate comenzile `uv` se rulează din **`cellab/backend/`** (acolo e `pyproject.toml`). Din altă parte, `uv` dă eroarea „No `pyproject.toml` found”.

```bash
cd cellab/backend
```

```bash
uv run cellab list                           # automate, experimente, simulări salvate
uv run cellab run glider                     # rulează experiments/glider.json
uv run cellab run glider --save planor       # ... și salvează în results/planor.json
uv run cellab resume planor --steps 5        # încarcă simularea și o continuă 5 generații
uv run cellab run sandpile                   # câmp numeric, exemplul din enunț
uv run cellab run predator_prey              # agenți
uv run cellab dataset game_of_life           # Livrabilul 3: setul de date
uv run cellab learn game_of_life             # Livrabilul 3: antrenare + evaluare (~70 s)
uv run cellab predict game_of_life --seed 7  # rețeaua vs. simulatorul, pe o grilă nouă
```

În terminal: `.` = prima stare, `#` = a doua, `*` = a treia, sau simbolurile alese de automat (`"symbols"`); legenda și numărul de celule din fiecare stare se afișează la rulare.

## Configurare

**Automat**: `backend/automata/<nume>.json`
```json
{
  "kind": "rule",
  "name": "Brian's Brain",
  "states": ["OFF", "FIRING", "DYING"],
  "neighborhood": "moore",
  "boundary": "wrap",
  "rules": [
    { "from": "FIRING", "to": "DYING" },
    { "from": "DYING",  "to": "OFF" },
    { "from": "OFF",    "to": "FIRING", "when": [{ "count": "FIRING", "op": "eq", "value": 2 }] }
  ]
}
```
- `neighborhood`: `moore` (8 vecini) sau `von_neumann` (4 vecini);
- `boundary`: `wrap` (marginile opuse se unesc) sau `fixed` (în afara grilei e prima stare);
- `op`: `eq`, `ne`, `gt`, `gte`, `lt`, `lte`, `in`, `not_in`; `count` poate fi o listă de stări, iar `value` numele altei stări (`"count": "B", "op": "gt", "value": "A"`);
- o regulă poate avea `"probability": 0.05` și `"per_neighbor": "I"` (probabilitate pentru fiecare vecin);
- automatele `table` se descriu cu `"rule_number": 30` sau cu `"table": {"111": 0, ..., "000": 0}`.

**Câmp numeric**:
```json
{
  "kind": "field",
  "name": "Sandpile",
  "values": "int",
  "neighborhood": "von_neumann",
  "boundary": "fixed",
  "formula": "x - 4 * (x >= 4) + (N >= 4) + (S >= 4) + (E >= 4) + (W >= 4)"
}
```
- în formulă: `x` (celula), `N`, `NE`, …, `NW` (vecinii), `sum`, `mean`; comparațiile dau 1 / 0; `min`, `max`, `abs`, `floor`, `ceil`, `round`. Formula e verificată, nu executată ca cod Python;
- `values`: `int` sau `float` (cu `decimals` opțional).

**Agenți** (Langton's Ant):
```json
{
  "kind": "agents",
  "name": "Langton's Ant",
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
}
```
- acțiuni: `turn`, `paint`, `move`, `eat`, `reproduce`, `set`, `die`, fiecare cu `if`, `probability`, `else` opționale;
- în formule: atributele agentului și `count(X)`, `occupied()`, `gap()`, `on(X)`;
- `cell_rules` (reguli locale pentru celule, ex. iarba crește) și `order` (`random` / `bottom_up`) sunt opționale.

**Experiment**: `backend/experiments/<nume>.json`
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
- `initial`: `{"type": "manual", "rows": [".#.", "..#"]}`, `{"type": "random", "weights": {...}}` (cu `shape`) sau, la câmpuri numerice, `{"type": "uniform", "low": 0, "high": 5}` (cu `shape`) / `"rows": ["0 1 2", "2 8 1"]`;
- `seed`: pentru starea aleatoare și regulile cu probabilitate; dacă lipsește, se alege unul și se salvează;
- `store_intermediate`: `true` păstrează toate generațiile, `false` doar prima și ultima.

## Structura

```
cellab/
├── docs/                      documentație (vault Obsidian) + agent-logs/
└── backend/
    ├── automata/              automatele (JSON)
    ├── experiments/           experimentele (JSON)
    ├── datasets/              setul de date pentru rețeaua neuronală
    ├── results/               simulările salvate și rapoartele rețelei (nu se pun pe GitHub)
    ├── src/cellab/
    │   ├── formula.py         limbajul de formule (verificat, fără eval)
    │   ├── grid.py            grile de stări / numere și scrierea lor ca text
    │   ├── spec.py            formatul unui automat + validare (4 automate generale)
    │   ├── neighbors.py       vecinătăți și margini
    │   ├── agents.py          lumea cu agenți și acțiunile lor
    │   ├── engines.py         aplicarea regulilor (rule, table, field, agents)
    │   ├── world.py           lumea oricărui automat: text, afișare, salvare
    │   ├── experiment.py      parametri, stare inițială, simulare
    │   ├── storage.py         salvare / încărcare
    │   ├── dataset.py         Livrabilul 3: setul de date (generația t -> t + 1)
    │   ├── learn.py           Livrabilul 3: rețelele neuronale, antrenare, evaluare
    │   └── cli.py             comenzile din terminal
    ├── tests/
    ├── pyproject.toml
    └── uv.lock
```

**Tehnologii:** Python 3.13, NumPy, Pydantic, PyTorch, pytest, Ruff, uv.

**Interacțiuni cu asistenți AI:** salvate în `docs/agent-logs/`.
