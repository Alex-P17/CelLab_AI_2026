---
tags: [cellab, concept]
---
# Actualizare sincronă

Toate celulele trec în generația următoare **în același timp**: regulile se verifică pe **generația curentă**, iar rezultatul se scrie într-o **grilă nouă**.

## De ce contează
Varianta greșită, în care modificăm grila pe loc, rând cu rând, pe un blinker:

```
. . . . .     Parcurgem de sus în jos:
. . # . .     - celula (1,2) are 1 vecin viu → moare, imediat
. . # . .     - celula (2,1) ar trebui să aibă 3 vecini vii, dar (1,2) a murit deja,
. . # . .       deci vede doar 2 → nu se naște
. . . . .     Rezultat greșit: blinker-ul se strică.
```

Rezultatul ar depinde de ordinea parcurgerii, ceea ce e greșit.

## Cum e implementat
În `step_rule` din [[engines.py]]:
- numărul de vecini se calculează **o dată**, pe grila curentă;
- `new = grid.copy()`: rezultatele se scriu în copie;
- condițiile se verifică pe `grid`, iar atribuirea se face în `new`.

`step_table` și `step_field` construiesc direct o grilă nouă din cea veche.

## Excepția: agenții
Langton's Ant e descris în enunț chiar prin opoziție: „Instead of all cells changing simultaneously, one agent moves around the grid”. La `agents`, agenții acționează **pe rând** (ca doi agenți să nu ajungă în aceeași celulă), dar **percep** lumea de la începutul generației. Vezi [[agents.py]]. Lumea primită tot nu se modifică: `act` lucrează pe o copie.

Testul `test_step_nu_modifica_grila_primita` verifică explicit că grila primită rămâne neatinsă. E important și pentru [[storage.py]]: generațiile păstrate nu trebuie să se schimbe ulterior.
