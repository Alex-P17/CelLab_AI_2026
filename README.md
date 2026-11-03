# CelLab: simulator de automate celulare

Proiect pentru disciplina **Inteligență Artificială**. **Livrabilul 2 (L6):** modelarea automatelor (lume, stări, reguli), parametrii experimentului, aplicarea regulilor, salvarea și recuperarea stării.

Cele 15 exemple din enunț au fost grupate în **4 automate generale** (vezi [`docs/Clasificarea automatelor.md`](docs/Clasificarea%20automatelor.md)). Pentru L6 sunt implementate două dintre ele:

| Automat general | Ideea | Automate concrete incluse |
|---|---|---|
| **Reguli locale** (`"kind": "rule"`) | starea nouă depinde de starea celulei și de **câți vecini** are în fiecare stare | Game of Life, Brian's Brain, Forest Fire |
| **Tabel 1D** (`"kind": "table"`) | starea nouă depinde de **configurația exactă** (stânga, centru, dreapta) | Rule 30, Traffic |

Un automat nou din aceste categorii se adaugă **doar printr-un fișier JSON**, fără cod.

Documentația completă (decizii și explicații pentru fiecare fișier) este în [`docs/`](docs/00%20-%20Index.md) și se poate deschide ca vault Obsidian.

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
uv sync               # creează .venv și instalează versiunile exacte din uv.lock
uv run pytest         # toate testele trebuie să treacă
```

În VS Code: extensiile *Python* și *Ruff*, apoi `Ctrl+Shift+P` → *Python: Select Interpreter* → `backend/.venv`.

## Utilizare

Toate comenzile se rulează din `backend/`:

```bash
uv run cellab list                           # automate, experimente, simulări salvate
uv run cellab run glider                     # rulează experiments/glider.json
uv run cellab run glider --save planor       # ... și salvează în results/planor.json
uv run cellab resume planor --steps 5        # încarcă simularea și o continuă 5 generații
```

În terminal: `.` = prima stare, `#` = a doua, `*` = a treia (legenda se afișează la rulare).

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
- `op`: `eq`, `ne`, `gt`, `gte`, `lt`, `lte`, `in`, `not_in`;
- automatele `table` se descriu cu `"rule_number": 30` sau cu `"table": {"111": 0, ..., "000": 0}`.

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
- `initial`: `{"type": "manual", "rows": [".#.", "..#"]}` sau `{"type": "random", "weights": {...}}` (cu `shape` și, opțional, `seed`);
- `store_intermediate`: `true` păstrează toate generațiile, `false` doar prima și ultima.

## Structura

```
cellab/
├── README.md
├── docs/                      documentație (vault Obsidian) + agent-logs/
└── backend/
    ├── automata/              automatele (JSON)
    ├── experiments/           experimentele (JSON)
    ├── results/               simulările salvate (nu se pun pe GitHub)
    ├── src/cellab/
    │   ├── spec.py            formatul unui automat + validare
    │   ├── grid.py            lumea (matrice) și scrierea ei ca text
    │   ├── neighbors.py       vecinătăți și margini
    │   ├── engines.py         aplicarea regulilor (reguli locale, tabel 1D)
    │   ├── experiment.py      parametri, stare inițială, simulare
    │   ├── storage.py         salvare / încărcare
    │   └── cli.py             comenzile din terminal
    ├── tests/
    ├── pyproject.toml
    └── uv.lock
```

**Tehnologii:** Python 3.13, NumPy, Pydantic, pytest, Ruff, uv.

**Interacțiuni cu asistenți AI:** salvate în `docs/agent-logs/`.
