---
tags: [cellab, fisier, central]
fisier: backend/src/cellab/engines.py
---
# engines.py

**Rol:** **citește generația curentă, aplică regulile, produce generația nouă**. Exact cerința L6.

## `step(grid, automaton)`
Singura funcție folosită de restul aplicației:
```python
ENGINES = {"rule": step_rule, "table": step_table}

def step(grid, automaton):
    return ENGINES[automaton.kind](grid, automaton)
```
Primește o grilă și întoarce o grilă **nouă**. Cea primită nu se modifică.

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

## `step_table`: tabel 1D
```python
padded = pad(grid, boundary)
left, center, right = padded[:-2], padded[1:-1], padded[2:]
return lookup[4 * left + 2 * center + right]
```
Pentru fiecare celulă, configurația (stânga, centru, dreapta) devine un număr între 0 și 7, iar starea nouă se citește din tabel.

## Decizii
- **Funcții simple + un dicționar**, nu o ierarhie de clase. Un automat general nou înseamnă o funcție nouă și o linie în `ENGINES`.
- **Vecinii se numără doar pentru stările care apar în condiții.** Brian's Brain numără doar FIRING.
- **Fiecare funcție verifică dimensiunea grilei** (1D / 2D) și dă un mesaj clar, în loc de un rezultat absurd.
- **Actualizare sincronă.** Vezi [[Actualizare sincrona]].

Teste: `test_engines.py` ([[Teste]]).
