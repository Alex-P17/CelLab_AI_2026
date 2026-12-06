---
tags: [cellab, ghid]
---
# Cum adaug un automat

Ai nevoie de **două fișiere JSON**, fără cod Python: automatul (`backend/automata/<nume>.json`) și un experiment (`backend/experiments/<nume>.json`). Mai întâi alegi automatul general potrivit ([[Clasificarea automatelor]]):

| Întrebarea | `kind` |
|---|---|
| Starea nouă depinde de **câți** vecini sunt într-o stare? | `rule` |
| Lumea e un rând și contează **exact** stânga / centru / dreapta? | `table` |
| Celulele conțin **numere** calculate dintr-o formulă? | `field` |
| Există entități care **se mută** și au atribute (direcție, energie)? | `agents` |

## `rule`: reguli locale
Exemplu: „Seeds” (o celulă moartă cu exact 2 vecini vii se naște; toate celulele vii mor).
```json
{
  "kind": "rule",
  "name": "Seeds",
  "states": ["DEAD", "ALIVE"],
  "neighborhood": "moore",
  "boundary": "wrap",
  "rules": [
    { "from": "ALIVE", "to": "DEAD" },
    { "from": "DEAD", "to": "ALIVE", "when": [{ "count": "ALIVE", "op": "eq", "value": 2 }] }
  ]
}
```

| Câmp | Valori | Obligatoriu |
|---|---|---|
| `states` | listă; **prima e starea „goală”** | da |
| `symbols` | câte un caracter pe stare, ex. `"AB"` | nu, implicit `.#*+@%&o` |
| `neighborhood` | `moore` (8) / `von_neumann` (4) | nu, implicit `moore` |
| `boundary` | `wrap` / `fixed` | nu, implicit `wrap` |
| `rules[].from`, `rules[].to` | nume din `states` | da |
| `rules[].when[]` | `{"count": stare sau listă de stări, "op": operator, "value": număr, listă sau altă stare}` | nu |
| `rules[].probability` | între 0 și 1 | nu |
| `rules[].per_neighbor` | stare sau listă: probabilitatea e pentru fiecare vecin în aceste stări | nu |

Operatori: `eq` (=), `ne` (≠), `gt` (>), `gte` (≥), `lt` (<), `lte` (≤), `in` (în listă), `not_in` (nu e în listă).

> [!tip] Reguli de scriere
> - Pune **prima** starea „goală”: e folosită în afara grilei la `fixed` și ca stare implicită la `random`.
> - Regulile se verifică **în ordine**, iar prima potrivită câștigă.
> - Nu scrie reguli pentru „rămâne la fel”.
> - „După N pași” = N stări intermediare (vezi `epidemic.json`).

## `table`: automat 1D
```json
{ "kind": "table", "name": "Rule 90", "rule_number": 90 }
```
sau cu tabelul explicit: `"table": {"111": 0, "110": 1, "101": 0, "100": 1, "011": 1, "010": 0, "001": 1, "000": 0}`.

## `field`: câmp numeric
Exemplu: o celulă devine media vecinilor ei, fără ea însăși.
```json
{
  "kind": "field",
  "name": "Media vecinilor",
  "values": "float",
  "decimals": 3,
  "neighborhood": "moore",
  "boundary": "wrap",
  "formula": "mean"
}
```
În formulă: `x` (celula), `N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW` (vecinii), `sum`, `mean`; operatorii `+ - * / // % **`, comparațiile (dau 1 / 0), `and`, `or`, `not`, `a if c else b`, `min`, `max`, `abs`, `floor`, `ceil`, `round`. Vezi [[formula.py]].

## `agents`: agenți
Exemplu: un robot merge înainte; la marginea grilei se întoarce la dreapta.
```json
{
  "kind": "agents",
  "name": "Robot",
  "cells": ["EMPTY"],
  "symbols": ".R",
  "boundary": "fixed",
  "agents": {
    "R": {
      "attributes": { "dir": "E" },
      "actions": [
        { "do": "move", "to": "forward", "else": [{ "do": "turn", "dir": "right" }] }
      ]
    }
  }
}
```
Acțiuni: `turn`, `paint`, `move`, `eat`, `reproduce`, `set`, `die`; fiecare cu `if`, `probability`, `else` opționale. În formule: atributele agentului și `count(X)`, `occupied()`, `gap()`, `on(X)`. Detalii și exemple: [[agents.py]], `automata/predator_prey.json`.

> [!warning] Obstacolele sunt agenți
> Doar **agenții** ocupă o celulă. Un perete pe care nu-l poate traversa nimeni se scrie ca tip de agent fără acțiuni (vezi ROCK în `falling_sand.json`). O stare de celulă (ex. GRASS) se poate folosi ca restricție cu `"onto"` la `move` și `reproduce`.

## Experimentul
`backend/experiments/<nume>.json`:
```json
{
  "automaton": "seeds",
  "generations": 10,
  "initial": { "type": "random", "weights": { "ALIVE": 0.1 } },
  "shape": [20, 40],
  "seed": 1
}
```
Starea inițială poate fi și desenată: `{"type": "manual", "rows": ["..#..", ".#.#."]}`; la câmpuri, `["0 1 2", "2 8 1"]` sau `{"type": "uniform", "low": 0, "high": 5}`. Vezi [[Experimente JSON]].

## Rulezi
```bash
uv run cellab list                 # apare noul automat
uv run cellab run seeds
uv run pytest                      # noile fișiere sunt testate automat
```

## Dacă greșești
Primești un mesaj clar, iar simularea nu pornește:
```
Eroare: regula 1: starea 'CRISTAL' nu e declarată în 'states'
Eroare: agentul 'R': formula 'energy < 0': nume necunoscut 'energy' (permise: -)
```
Vezi [[Validare]].
