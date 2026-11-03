---
tags: [cellab, ghid]
---
# Cum adaug un automat

Ai nevoie de **două fișiere JSON**, fără cod Python.

## Pasul 1: automatul
`backend/automata/crystal_growth.json` (exemplul 12 din enunț):
```json
{
  "kind": "rule",
  "name": "Crystal Growth",
  "description": "O celulă goală cu exact un vecin cristal devine cristal.",
  "states": ["EMPTY", "CRYSTAL"],
  "neighborhood": "moore",
  "boundary": "fixed",
  "rules": [
    { "from": "EMPTY", "to": "CRYSTAL", "when": [{ "count": "CRYSTAL", "op": "eq", "value": 1 }] }
  ]
}
```

| Câmp | Valori | Obligatoriu |
|---|---|---|
| `kind` | `rule` sau `table` | da |
| `name` | text | da |
| `states` | listă; **prima e starea „goală”** | da |
| `neighborhood` | `moore` (8) / `von_neumann` (4) | nu, implicit `moore` |
| `boundary` | `wrap` / `fixed` | nu, implicit `wrap` |
| `rules[].from`, `rules[].to` | nume din `states` | da |
| `rules[].when[]` | `{"count": stare, "op": operator, "value": număr sau listă}` | nu |

Operatori: `eq` (=), `ne` (≠), `gt` (>), `gte` (≥), `lt` (<), `lte` (≤), `in` (în listă), `not_in` (nu e în listă).

> [!tip] Reguli de scriere
> - Pune **prima** starea „goală”: e folosită în afara grilei la `fixed` și ca stare implicită la `random`.
> - Regulile se verifică **în ordine**, iar prima potrivită câștigă.
> - Nu scrie reguli pentru „rămâne la fel”.

**Automat 1D (tabel):**
```json
{ "kind": "table", "name": "Rule 90", "rule_number": 90 }
```
sau cu tabelul explicit: `"table": {"111": 0, "110": 1, "101": 0, "100": 1, "011": 1, "010": 0, "001": 1, "000": 0}`.

## Pasul 2: experimentul
`backend/experiments/crystal_growth.json`:
```json
{
  "automaton": "crystal_growth",
  "generations": 4,
  "initial": {
    "type": "manual",
    "rows": [".........", ".........", ".........", ".........", "....#....",
             ".........", ".........", ".........", "........."]
  }
}
```

## Pasul 3: rulezi
```bash
uv run cellab list                 # apare crystal_growth
uv run cellab run crystal_growth
uv run pytest                      # noile fișiere sunt testate automat
```

## Dacă greșești
Primești un mesaj clar, iar simularea nu pornește:
```
Eroare: regula 1: starea 'CRISTAL' nu e declarată în 'states'
```
Vezi [[Validare]].

## Ce NU se poate descrie (încă)
Automatele care cer numere (Sandpile, Diffusion), agenți (Langton's Ant), contoare („după N pași”) sau probabilități. Vezi [[Clasificarea automatelor]].
