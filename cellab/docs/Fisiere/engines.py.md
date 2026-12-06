---
tags: [cellab, fisier, central]
fisier: backend/src/cellab/engines.py
---
# engines.py

**Rol:** **citește generația curentă, aplică regulile, produce generația nouă**. Exact cerința L6.

## `step(world, automaton, rng)`
Singura funcție folosită de restul aplicației:
```python
ENGINES = {"rule": step_rule, "table": step_table, "field": step_field, "agents": step_agents}

def step(world, automaton, rng=None):
    return ENGINES[automaton.kind](world, automaton, rng)
```
Primește o lume și întoarce o lume **nouă**. Cea primită nu se modifică. `rng` (generatorul de numere aleatoare) e folosit doar de regulile cu probabilitate și de agenți; îl ține simularea ([[experiment.py]]), ca să poată fi salvat.

## `step_rule`: reguli locale
```
1. nume de stare → indice:  {"OFF": 0, "FIRING": 1, "DYING": 2}
2. pentru fiecare stare care apare în condiții:
       counts[stare] = câți vecini în acea stare are fiecare celulă     (o singură dată)
3. new = copie a grilei; decided = nicio celulă decisă încă
4. pentru fiecare regulă, în ordine:
       mask = celulele în starea `from` care nu au fost deja decise
       pentru fiecare condiție din `when`:  mask = mask ȘI condiția
       new[mask] = starea `to`;   decided = decided SAU mask
5. întoarce new
```
`mask` e o matrice True/False de aceeași formă cu grila, deci totul se calculează pentru toate celulele deodată.

`_holds(counts, condition)` traduce operatorul din JSON în comparația NumPy: `eq` → `==`, `in` → `np.isin` etc.

| Situație | Rezultat |
|---|---|
| mai multe reguli se potrivesc | prima din listă |
| nicio regulă nu se potrivește | celula rămâne neschimbată |
| regulă fără `when` | se aplică oricărei celule în starea `from` |
| `"count": ["I1", "I2"]` | se adună vecinii din toate stările din listă |
| `"value": "A"` (nume de stare) | se compară cu numărul vecinilor în acea stare |
| `"probability": p` | după condiții, fiecare celulă trage un număr aleator; regula se aplică dacă e `< p` |
| `"per_neighbor": stări` | probabilitatea devine `1 - (1 - p) ^ k`, unde k = vecinii în acele stări |

## `step_table`: tabel 1D
```python
padded = pad(grid, boundary)
left, center, right = padded[:-2], padded[1:-1], padded[2:]
return lookup[4 * left + 2 * center + right]
```
Pentru fiecare celulă, configurația (stânga, centru, dreapta) devine un număr între 0 și 7, iar starea nouă se citește din tabel.

## `step_field`: câmpuri numerice
```python
env = {"x": grid, **shifted(grid, boundary)}      # x, N, NE, E, ..., NW: grile întregi
env["sum"], env["mean"] = suma / media vecinilor din vecinătate
value = formula.evaluate(env)                      # toate celulele deodată
```
La `"values": "int"` rezultatul se rotunjește la întreg; la `"float"`, la `decimals` zecimale (dacă e dat). Vezi [[formula.py]].

## `step_agents`: agenți
Întâi celulele, cu `cell_rules` (refolosește `step_rule`), apoi agenții, pe rând (`act` din [[agents.py]]).

## Decizii
- **Funcții simple + un dicționar**, nu o ierarhie de clase. Un automat general nou înseamnă o funcție nouă și o linie în `ENGINES`.
- **Vecinii se numără doar pentru stările care apar în condiții.** Brian's Brain numără doar FIRING.
- **Fiecare funcție verifică dimensiunea grilei** (1D / 2D) și dă un mesaj clar, în loc de un rezultat absurd.
- **Numere aleatoare pentru toată grila**, chiar dacă regula se aplică doar unor celule: rezultatul depinde doar de seed, nu de câte celule s-au potrivit înainte.
- **Actualizare sincronă.** Vezi [[Actualizare sincrona]].

Teste: `test_engines.py` ([[Teste]]).
