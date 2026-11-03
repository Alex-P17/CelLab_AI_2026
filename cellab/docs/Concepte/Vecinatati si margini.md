---
tags: [cellab, concept]
---
# Vecinătăți și margini

Implementate în [[neighbors.py]].

## Vecinătăți (doar la reguli locale)
```
Moore (8 vecini)       von Neumann (4 vecini)
  V V V                      V
  V C V                    V C V
  V V V                      V
```
- **Moore**: Game of Life, Brian's Brain.
- **von Neumann**: Forest Fire. Enunțul spune doar „neighboring cell”, deci am ales von Neumann, ca ambele vecinătăți să fie folosite efectiv, nu doar implementate.

La **tabel 1D**, vecinii sunt mereu stânga și dreapta.

## Margini (`boundary`)
Ce vecini are o celulă de pe marginea grilei?

| Valoare | Ce e în afara grilei | Folosit la |
|---|---|---|
| `wrap` | marginea opusă: grila se închide ca un **tor** (o gogoașă) | Game of Life (glider-ul iese prin dreapta și intră prin stânga), Brian's Brain, Rule 30, Traffic (drum circular) |
| `fixed` | **prima stare** din `states` (DEAD, EMPTY) | Forest Fire: focul nu „sare” peste margine |

> [!important] De ce marginea e un parametru
> Același automat dă rezultate diferite cu margini diferite: un colț are 8 vecini cu `wrap` și 3 cu `fixed`, iar asta e testat. Dacă marginea n-ar fi în JSON, rezultatul ar depinde de o decizie ascunsă în cod.

## Cum se numără vecinii, eficient
Varianta naivă: două bucle `for` pe celule și încă o buclă pe vecini. Pentru 100×100 celule cu Moore, asta înseamnă 80.000 de operații Python per generație.

Varianta noastră, cu NumPy:
1. **bordăm** grila cu un strat de celule: `np.pad` cu `wrap` sau cu valoarea 0;
2. pentru fiecare direcție de vecin luăm grila **deplasată** cu o poziție în acea direcție. Pe locul fiecărei celule ajunge vecinul ei;
3. **adunăm** cele 8 (sau 4) grile deplasate.

Sunt 8 operații pe matrici întregi, executate rapid de NumPy, fără bucle pe celule.

```
grila:      bordată (wrap):     deplasată „vecinul de sus”:
. # .       . . # . .
. # .       . . # . .   ──►    rândurile 0..2, coloanele 1..3
. # .       . . # . .          din grila bordată
            . . # . .
            . . # . .
```
