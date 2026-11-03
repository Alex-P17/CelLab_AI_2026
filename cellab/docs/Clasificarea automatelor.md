---
tags: [cellab, concept, central]
---
# Clasificarea automatelor

## Ideea
Cele 15 exemple din enunț par foarte diferite, dar, dacă ne uităm la **cum se calculează generația următoare**, se reduc la **4 automate generale**. Fiecare exemplu e un **caz particular**, obținut prin alegerea stărilor, a vecinătății și a regulilor.

Criteriul de grupare e **informația de care are nevoie o celulă** ca să-și calculeze starea nouă:

| | Automat general | De ce informație are nevoie o celulă | Exemple din enunț |
|---|---|---|---|
| 1 | **Reguli locale** | starea ei + **câți** vecini sunt în fiecare stare | Brian's Brain, Cyclic CA, Forest Fire, Epidemic, Voter, Crystal Growth (+ Game of Life) |
| 2 | **Tabel 1D** | configurația **exactă** a vecinilor (cine e în stânga, cine e în dreapta) | Elementary CA / Rule 30, Traffic (simplu) |
| 3 | **Câmpuri numerice** | **valorile numerice** ale vecinilor (sume, medii) | Sandpile, Diffusion |
| 4 | **Agenți** | entități care **se mută** și au atribute proprii (direcție, energie, vârstă) | Langton's Ant, Traffic cu viteză, Predator–Prey, Schelling, Falling Sand, Ecosystem |

> [!success] Implementate în L6: 1 și 2
> Sunt singurele două care se descriu complet prin date (JSON). Împreună acoperă 8 din cele 15 exemple, plus Game of Life, și includ Rule 30, cerut explicit de enunț pentru notă mai mare. Vezi [[De ce un proiect minimal]].

## 1. Reguli locale
**Forma generală:** o listă de reguli de tipul
> *„o celulă în starea **X** trece în starea **Y** dacă numărul vecinilor în starea **Z** respectă o condiție”*

Exemplele din enunț, scrise în această formă:

| Automat | Stări | Reguli |
|---|---|---|
| Game of Life | DEAD, ALIVE | ALIVE → DEAD dacă vecinii ALIVE ∉ {2, 3}; DEAD → ALIVE dacă vecinii ALIVE = 3 |
| Brian's Brain | OFF, FIRING, DYING | FIRING → DYING; DYING → OFF; OFF → FIRING dacă vecinii FIRING = 2 |
| Forest Fire (determinist) | EMPTY, TREE, FIRE | FIRE → EMPTY; TREE → FIRE dacă vecinii FIRE ≥ 1 |
| Crystal Growth | EMPTY, CRYSTAL | EMPTY → CRYSTAL dacă vecinii CRYSTAL = 1 (sau ≥ 1, sau = 2) |
| Cyclic CA | 0, 1, 2, 3 | 0 → 1 dacă vecinii în 1 ≥ 2; 1 → 2 dacă vecinii în 2 ≥ 2; … |
| Epidemic (determinist) | S, I, R | I → R; S → I dacă vecinii I ≥ 2 |
| Voter | A, B | A → B dacă vecinii B ≥ 5; B → A dacă vecinii A ≥ 5 (majoritate din 8) |

Parametri comuni: **stările**, **vecinătatea** (Moore / von Neumann), **marginea** (wrap / fixed). Vezi [[Vecinatati si margini]].

Primele trei sunt în proiect, ca JSON. Crystal Growth e folosit într-un test ca dovadă că un automat nou nu cere cod (`test_automat_nou_doar_din_json`).

**Limite** (pentru variantele din enunț care ies din această formă):
- Epidemic „I → R **după N pași**” cere un contor pe celulă;
- variantele **probabiliste** (Forest Fire cu p și q, Epidemic cu probabilitate) cer reguli cu probabilitate.

## 2. Tabel 1D
**Forma generală:** lumea e un rând. Fiecare celulă se uită la **(stânga, centru, dreapta)**. Sunt 2³ = 8 combinații, iar pentru fiecare tabelul spune starea nouă:

```
combinația:   111  110  101  100  011  010  001  000
Rule 30:       0    0    0    1    1    1    1    0     → 00011110 = 30
Traffic:       1    0    1    1    1    0    0    0     → 10111000 = 184
```

Orice tabel are 8 biți, deci există exact **256 de automate** de acest tip, numerotate 0–255 (numerotarea Wolfram). Toate sunt acoperite.

**Traffic din enunț este Rule 184.** „O mașină avansează dacă celula din față e liberă” dă exact tabelul de mai sus. În `traffic.json` l-am scris ca tabel explicit, iar un test verifică faptul că e identic cu `rule_number: 184`.

**De ce nu încape în „reguli locale”:** acolo contează doar **câți** vecini sunt într-o stare. Aici contează **unde** sunt. `100` și `001` au amândouă un singur vecin 1, dar la Traffic `100 → 1` (mașina din stânga intră în celulă), iar `001 → 0`.

## 3. Câmpuri numerice (neimplementat în L6)
Celulele conțin **numere**, iar starea nouă e o **formulă** peste valorile vecinilor:
- Sandpile: `nou = x − 4·[x ≥ 4] + (numărul vecinilor cu ≥ 4)`;
- Diffusion: `nou = (x + suma vecinilor) / 5`.

> [!bug] Greșeală în enunț
> La Diffusion, enunțul spune că grila 3×3 cu 100 în centru ajunge la aproximativ 33 peste tot. Dacă se conservă căldura, totalul rămâne 100, deci fiecare celulă ajunge la 100 / 9 ≈ **11,1**.

## 4. Agenți (neimplementat în L6)
Entități care **se deplasează** pe grilă, au atribute proprii (direcția furnicii, energia vulpii) și pot intra în **conflict** (doi agenți vor aceeași celulă). Nu se pot descrie prin „starea celulei + vecinii”, deci cer un model separat.

## Cum se leagă clasificarea de cod
Câmpul `"kind"` din JSON alege automatul general:

```json
{ "kind": "rule",  ... }    →  step_rule   din engines.py
{ "kind": "table", ... }    →  step_table  din engines.py
```

Restul aplicației (experiment, salvare, terminal) apelează doar `step(grid, automaton)` și nu știe ce automat rulează. Vezi [[engines.py]].
