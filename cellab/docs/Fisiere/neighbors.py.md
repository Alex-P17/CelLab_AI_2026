---
tags: [cellab, fisier]
fisier: backend/src/cellab/neighbors.py
---
# neighbors.py

**Rol:** vecinătăți și margini. Explicația cu desene e în [[Vecinatati si margini]].

| Element | Ce face |
|---|---|
| `OFFSETS` | direcțiile vecinilor: 8 pentru Moore, 4 pentru von Neumann. `(-1, 0)` = vecinul de deasupra |
| `pad(grid, boundary)` | adaugă un strat de celule în jurul grilei: copia marginii opuse (`wrap`) sau 0 (`fixed`). Merge pentru grile 1D și 2D |
| `count_neighbors(grid, state, neighborhood, boundary)` | matricea cu numărul de vecini în starea `state` ai fiecărei celule |

## Cum funcționează `count_neighbors`
1. bordează grila și marchează cu `True` celulele în starea căutată;
2. pentru fiecare direcție `(dr, dc)` din `OFFSETS`, ia felia `[1+dr : 1+dr+rânduri, 1+dc : 1+dc+coloane]`. Pe poziția fiecărei celule e vecinul ei din acea direcție;
3. adună feliile.

## Decizii
- **Bordarea se face pe grila de stări**, înainte de comparație. La `fixed`, în afara grilei e starea 0 (DEAD, EMPTY), deci, dacă numărăm vecinii în starea 0, celulele din afară se numără corect.
- **Separat de [[engines.py]]**, pentru că `pad` e folosit de toate automatele generale cu grilă; `shifted` dă valorile vecinilor pe direcții (`N`, `NE`, …) pentru formulele câmpurilor, iar `VECTORS_2D` / `VECTORS_1D` sunt folosite de agenți. O regulă de margine nouă se adaugă aici o singură dată.
- **Vectorizat**, fără bucle pe celule.
