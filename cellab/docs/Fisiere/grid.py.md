---
tags: [cellab, fisier]
fisier: backend/src/cellab/grid.py
---
# grid.py

**Rol:** reprezentarea **stării lumii**.

## Cum arată lumea
O **matrice NumPy de întregi**:
- 2D (rânduri × coloane) la reguli locale;
- 1D (un rând) la tabel 1D.

Fiecare celulă conține **indicele stării** în `states`. Pentru `["OFF", "FIRING", "DYING"]`: 0 = OFF, 1 = FIRING, 2 = DYING.

## Scrierea ca text
| Simbol | `.` | `#` | `*` | `+` | `@` | … |
|---|---|---|---|---|---|---|
| Starea | 0 | 1 | 2 | 3 | 4 | … |

- `from_rows(["..#", ".#."])` → grilă 2D; `from_rows("..#..")` → grilă 1D;
- `to_rows(grid)` face conversia inversă;
- ambele primesc opțional simbolurile automatului (`"symbols": "AB"` la Voter: `A` = 0, `B` = 1).

**Grile de numere** (câmpuri numerice): `from_numbers(["0 1 2", "2 8 1"], integer=True)` și `to_numbers(grid, align=False)`. Numerele se scriu cu cea mai scurtă formă din care se pot reciti exact (`11.11`, nu `11.110000000000001`), deci o simulare salvată și reluată dă exact aceleași valori.

`from_rows` verifică faptul că rândurile au aceeași lungime și că nu există simboluri necunoscute.

## Decizii
- **Numere, nu text**, în matrice. NumPy compară numere foarte rapid, iar `"ALIVE"` în fiecare celulă ar fi lent și ar ocupa mai multă memorie.
- **NumPy**, nu liste de liste Python: permite numărarea vecinilor fără bucle ([[neighbors.py]]).
- **Aceeași reprezentare text peste tot**: în experimente (starea inițială manuală), în fișierele salvate ([[storage.py]]), în terminal ([[cli.py]]) și în teste. O grilă se scrie și se citește la fel oriunde apare.
- **Simbolurile depind de poziția stării, nu de numele ei.** Funcționează pentru orice automat, fără configurare suplimentară. Un automat își poate alege simbolurile (`"symbols"`), ca grila să arate ca în enunț (`A A B A`, `. . C . C C`).
