---
tags: [cellab, concept, decizie]
---
# De ce un proiect minimal

Livrabilul 2 cere modelarea, parametrii, aplicarea regulilor, salvarea/recuperarea și testarea pe 2–3 automate. Proiectul face asta pentru **toate** automatele din enunț, pentru că proiectul final cere răspunsuri „for each known automata”. Restul (întrebările, interfața, rețeaua neuronală, limbajul natural) vine în etapele următoare, fără să schimbăm ce există.

## Ce am inclus și de ce
| Inclus | Motiv |
|---|---|
| 4 automate generale | acoperă toate cele 15 exemple; vezi [[Clasificarea automatelor]] |
| 19 automate concrete, toate din enunț (+ Game of Life) | „test your model on 2–3 different automata”; am folosit chiar exemplele din enunț, iar proiectul final le cere pe toate |
| Un limbaj de formule ([[formula.py]]) | câmpurile numerice și agenții nu se pot descrie fără formule; fără `eval`, deci sigur |
| Un vocabular de 7 acțiuni pentru agenți | suficient pentru cele 6 exemple cu agenți, fără cod per automat |
| Reguli și acțiuni cu probabilitate | variantele stocastice din enunț (Forest Fire cu p și q, Epidemic probabilist, frânarea în trafic) |
| Moore + von Neumann, wrap + fixed | parte din modelarea lumii; fiecare e folosit de cel puțin un automat |
| Stare inițială manuală **și** aleatoare | enunțul: „the initial world can either be set or generated” |
| Seed + starea generatorului salvată | fără ele, o simulare aleatoare n-ar putea fi reprodusă sau reluată identic |
| `store_intermediate` | enunțul: „whether to store or not intermediate generations” |
| Validare cu mesaje clare | descrierea trebuie „validated by the system” |
| Terminal (`cellab run / resume / list`) | e nevoie de un mod de a demonstra la laborator |

## Ce am lăsat intenționat pe dinafară
| Lăsat pe dinafară | De ce | Când ar veni |
|---|---|---|
| Răspunsurile la cele 5 întrebări (stare stabilă, cicluri, configurație, număr de celule) | servesc etapelor următoare; lumea e deja comparabilă (`==`) și numărabilă (`population`), deci se pot adăuga direct | la implementarea întrebărilor |
| Interfață grafică, API | cerute doar la final | la final |
| Limbaj natural → JSON | Livrabilul 4 | L13 |
| Margine `reflect`, vecinătăți mai mari (raza 2) | niciun automat din enunț nu are nevoie de ele | dacă apare un automat care le cere |
| Mai mulți agenți în aceeași celulă | niciun exemplu nu o cere; ar complica mult conflictele | dacă apare un automat care o cere |

## De ce un pachet „plat” (fără subfoldere)
10 fișiere, fiecare cu o singură responsabilitate:

```
formula.py → grid.py → spec.py → neighbors.py → agents.py → engines.py → world.py → experiment.py → storage.py → cli.py
```
Fiecare fișier folosește doar fișierele din stânga lui. Dacă proiectul crește, un fișier se poate transforma oricând într-un folder.

## Principiul care rămâne valabil
O schimbare se face **într-un singur loc**:
- regulă de margine nouă → [[neighbors.py]];
- automat concret nou → un JSON în `automata/`;
- funcție nouă în formule → [[formula.py]] (sau `AGENT_FUNCTIONS` în [[spec.py]]);
- acțiune nouă pentru agenți → un model în [[spec.py]] + un `case` în [[agents.py]];
- automat general nou → un model în [[spec.py]] + o funcție și o linie în `ENGINES` în [[engines.py]] + forma lumii în [[world.py]];
- alt format de salvare → [[storage.py]] / [[world.py]].
