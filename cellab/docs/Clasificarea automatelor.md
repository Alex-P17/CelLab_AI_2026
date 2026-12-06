---
tags: [cellab, concept, central]
---
# Clasificarea automatelor

## Ideea
Cele 15 exemple din enunț par foarte diferite, dar, dacă ne uităm la **cum se calculează generația următoare**, se reduc la **4 automate generale**. Fiecare exemplu e un **caz particular**, obținut prin alegerea stărilor, a vecinătății și a regulilor, adică **un fișier JSON**.

Criteriul de grupare e **informația de care are nevoie o celulă** ca să-și calculeze starea nouă:

| | Automat general (`kind`) | De ce informație are nevoie o celulă | Exemple din enunț |
|---|---|---|---|
| 1 | **Reguli locale** (`rule`) | starea ei + **câți** vecini sunt în fiecare stare | Brian's Brain, Cyclic CA, Forest Fire, Epidemic, Voter, Crystal Growth (+ Game of Life) |
| 2 | **Tabel 1D** (`table`) | configurația **exactă** a vecinilor (cine e în stânga, cine e în dreapta) | Elementary CA / Rule 30, Traffic (simplu) |
| 3 | **Câmpuri numerice** (`field`) | **valorile numerice** ale vecinilor (sume, medii) | Sandpile, Diffusion |
| 4 | **Agenți** (`agents`) | entități care **se mută** și au atribute proprii (direcție, energie, viteză) | Langton's Ant, Traffic cu viteze, Predator–Prey, Schelling, Falling Sand, Ecosystem |

> [!success] Toate cele 4 sunt implementate
> Toate cele 15 exemple din enunț (plus Game of Life) rulează, fiecare descris **doar printr-un fișier JSON** în `backend/automata/`. Niciun automat concret nu apare în cod.

## Cele 15 exemple → fișiere
| # | Exemplul din enunț | `kind` | Fișier(e) în `automata/` |
|---|---|---|---|
| 1 | Elementary CA (Rule 30) | `table` | `rule_30.json` |
| 2 | Brian's Brain | `rule` | `brians_brain.json` |
| 3 | Cyclic CA | `rule` | `cyclic.json` |
| 4 | Langton's Ant | `agents` | `langtons_ant.json` |
| 5 | Forest Fire | `rule` | `forest_fire.json` (determinist), `forest_fire_stochastic.json` (cu p și q) |
| 6 | Sandpile | `field` | `sandpile.json` |
| 7 | Traffic | `table` / `agents` | `traffic.json` (simplu, Rule 184), `traffic_speed.json` (viteze 0..5) |
| 8 | Predator–Prey | `agents` | `predator_prey.json` |
| 9 | Epidemic | `rule` | `epidemic.json` (determinist), `epidemic_stochastic.json` (probabilist) |
| 10 | Schelling | `agents` | `schelling.json` |
| 11 | Voter | `rule` | `voter.json` |
| 12 | Crystal Growth | `rule` | `crystal_growth.json` |
| 13 | Diffusion | `field` | `diffusion.json` |
| 14 | Falling Sand | `agents` | `falling_sand.json` |
| 15 | Artificial Ecosystem | `agents` | `ecosystem.json` |
| – | Game of Life (referința clasică) | `rule` | `game_of_life.json` |

## 1. Reguli locale
**Forma generală:** o listă de reguli de tipul
> *„o celulă în starea **X** trece în starea **Y** dacă numărul vecinilor în starea **Z** respectă o condiție”*

| Automat | Stări | Reguli |
|---|---|---|
| Game of Life | DEAD, ALIVE | ALIVE → DEAD dacă vecinii ALIVE ∉ {2, 3}; DEAD → ALIVE dacă vecinii ALIVE = 3 |
| Brian's Brain | OFF, FIRING, DYING | FIRING → DYING; DYING → OFF; OFF → FIRING dacă vecinii FIRING = 2 |
| Forest Fire | EMPTY, TREE, FIRE | FIRE → EMPTY; TREE → FIRE dacă vecinii FIRE ≥ 1 |
| Crystal Growth | EMPTY, CRYSTAL | EMPTY → CRYSTAL dacă vecinii CRYSTAL = 1 (sau ≥ 1, sau = 2) |
| Cyclic CA | 0, 1, 2, 3 | 0 → 1 dacă vecinii în 1 ≥ 2; 1 → 2 dacă vecinii în 2 ≥ 2; … ; 3 → 0 |
| Epidemic | S, I1, I2, I3, R | S → I1 dacă vecinii în I1, I2, I3 ≥ 2; I1 → I2 → I3 → R |
| Voter | A, B | A → B dacă vecinii B **>** vecinii A; B → A invers; la egalitate nimic |

Parametri comuni: **stările**, **vecinătatea** (Moore / von Neumann), **marginea** (wrap / fixed). Vezi [[Vecinatati si margini]].

Trei extensii fac ca toate variantele din enunț să încapă în această formă:

| Extensie | Exemplu JSON | Pentru |
|---|---|---|
| **Numărare pe un grup de stări** | `"count": ["I1", "I2", "I3"]` | Epidemic: „vecini infectați”, oricare ar fi ziua de boală |
| **Comparație cu altă stare** | `"count": "B", "op": "gt", "value": "A"` | Voter: „majoritatea vecinilor” |
| **Probabilitate** | `"probability": 0.05` | Forest Fire stocastic (p, q) |
| **Probabilitate pe vecin** | `"probability": 0.25, "per_neighbor": ["I1", "I2", "I3"]` | Epidemic probabilist: fiecare vecin infectat transmite cu p, deci `1 − (1 − p)^k` |

> [!tip] „I → R după N pași” fără contor
> Un contor pe celulă nu e necesar: stările `I1`, `I2`, `I3` sunt chiar zilele de boală. `I1 → I2 → I3 → R` înseamnă „vindecat după 3 generații”. Pentru alt N se adaugă / se scot stări.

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

## 3. Câmpuri numerice
Celulele conțin **numere**, iar valoarea nouă e o **formulă** peste valorile vecinilor, scrisă direct în JSON:

| Automat | Formula |
|---|---|
| Sandpile | `x - 4 * (x >= 4) + (N >= 4) + (S >= 4) + (E >= 4) + (W >= 4)` |
| Diffusion | `(x + N + S + E + W) / 5` |

`x` e celula, `N`, `NE`, `E`, … sunt vecinii, `sum` / `mean` sunt suma / media vecinilor. Comparațiile dau 1 sau 0, deci „+ (N >= 4)” înseamnă „primește un grăunte dacă vecinul de la nord se prăbușește”. Formula e verificată la încărcare și **nu se execută ca cod Python** (vezi [[formula.py]]).

„Repeat until no unstable cells remain” = rulăm generații până când grila nu se mai schimbă (o stare stabilă).

> [!bug] Greșeală în enunț
> La Diffusion, enunțul spune că grila 3×3 cu 100 în centru ajunge la aproximativ 33 peste tot. Dacă se conservă căldura, totalul rămâne 100, deci fiecare celulă ajunge la 100 / 9 ≈ **11,1**. Exact asta dă `diffusion.json` (testul `test_difuzia_ajunge_la_media`).

## 4. Agenți
Entități care **se deplasează** pe grilă, au atribute proprii (direcția furnicii, energia vulpii, viteza mașinii) și pot intra în **conflict** (doi agenți vor aceeași celulă). Nu se pot descrie prin „starea celulei + vecinii”, deci au un model separat (vezi [[agents.py]]):

- **celulele** au o stare (`WHITE` / `BLACK`, `EMPTY` / `GRASS`) și, opțional, reguli locale (`cell_rules`, ex. iarba crește);
- **agenții** au tip, poziție, atribute și o listă de **acțiuni** dintr-un vocabular mic: `turn`, `paint`, `move`, `eat`, `reproduce`, `set`, `die`. Fiecare acțiune poate avea o condiție (`if`), o probabilitate și o alternativă (`else`).

| Automat | Acțiunile, pe scurt |
|---|---|
| Langton's Ant | dacă e pe alb: `turn right`, `paint BLACK`; altfel `turn left`, `paint WHITE`; apoi `move forward` |
| Traffic cu viteze | `set speed = min(speed + 1, 5)`; `set speed = min(speed, gap())`; cu p = 0.3 `set speed = max(speed - 1, 0)`; `move forward` cu `steps: speed` |
| Predator–Prey | iepure: `move neighbor`, `reproduce` o dată la 3 generații; vulpe: `eat RABBIT`, altfel `move neighbor`; `energy - 1`; `die` la 0 |
| Schelling | `move anywhere` dacă `count(A) < 0.4 * occupied()` |
| Falling Sand | nisip: `move` în `["S", "SW", "SE"]` (prima liberă); apă: `["S", ["SW", "SE"], ["W", "E"]]`; piatra nu are acțiuni |
| Ecosystem | iarba crește (`cell_rules`); iepure: `eat GRASS`; vulpe: `eat RABBIT`; `reproduce` pe o celulă cu iarbă peste un prag de energie |

**Conflicte.** Agenții acționează pe rând, deci doi agenți nu ajung niciodată în aceeași celulă. Ce *percep* (vecini, `gap()`) e lumea de la începutul generației, ca la celelalte automate. Consecință verificată de un test: traficul cu viteză maximă 1 și fără frânări dă exact Rule 184.

## Cum se leagă clasificarea de cod
Câmpul `"kind"` din JSON alege automatul general:

```json
{ "kind": "rule",   ... }    →  step_rule    din engines.py
{ "kind": "table",  ... }    →  step_table   din engines.py
{ "kind": "field",  ... }    →  step_field   din engines.py
{ "kind": "agents", ... }    →  step_agents  din engines.py (+ agents.py)
```

Restul aplicației (experiment, salvare, terminal) apelează doar `step(world, automaton, rng)` și nu știe ce automat rulează. Vezi [[engines.py]].
