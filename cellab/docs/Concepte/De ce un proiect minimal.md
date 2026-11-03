---
tags: [cellab, concept, decizie]
---
# De ce un proiect minimal

Livrabilul 2 cere modelarea, parametrii, aplicarea regulilor, salvarea/recuperarea și testarea pe 2–3 automate. Proiectul face **exact asta**, fără pregătiri pentru etapele următoare. Ce se poate cere ulterior se adaugă atunci, fără să schimbăm ce există.

## Ce am inclus și de ce
| Inclus | Motiv |
|---|---|
| 2 automate generale (reguli locale, tabel 1D) | singurele care se descriu complet prin date; vezi [[Clasificarea automatelor]] |
| 5 automate concrete, toate din enunț (+ Game of Life) | „test your model on 2–3 different automata”; am folosit chiar exemplele din enunț |
| Moore + von Neumann, wrap + fixed | sunt parte din modelarea lumii; fiecare e folosit de cel puțin un automat |
| Stare inițială manuală **și** aleatoare | enunțul: „the initial world can either be set or generated” |
| Seed la starea aleatoare | fără el, o stare aleatoare n-ar putea fi reprodusă după salvare |
| `store_intermediate` | enunțul: „whether to store or not intermediate generations” |
| Validare cu mesaje clare | descrierea trebuie „validated by the system” |
| Terminal (`cellab run / resume / list`) | e nevoie de un mod de a demonstra la laborator |

## Ce am lăsat intenționat pe dinafară
| Lăsat pe dinafară | De ce | Când ar veni |
|---|---|---|
| Câmpuri numerice (Sandpile, Diffusion) | nu se pot generaliza fără un limbaj de formule; o variantă „pe jumătate” ar fi fost hardcodare | dacă alegem acest automat general |
| Agenți (Langton's Ant etc.) | model separat, mult mai complex | idem |
| Reguli cu probabilitate | nu sunt necesare pentru variantele deterministe din enunț | când adăugăm variantele stocastice |
| Hash-uri pe generații, detectarea ciclurilor | servesc întrebărilor din etapele următoare, nu L6 | la implementarea întrebărilor |
| Interfață grafică, API | cerute doar la final | la final |
| Margine `reflect` | niciun automat implementat nu are nevoie de ea | dacă apare un automat care o cere |

## De ce un pachet „plat” (fără subfoldere)
7 fișiere, fiecare cu o singură responsabilitate:

```
spec.py → grid.py → neighbors.py → engines.py → experiment.py → storage.py → cli.py
```
Fiecare fișier folosește doar fișierele din stânga lui. Pentru 650 de linii de cod, subfolderele ar fi adăugat structură fără folos. Dacă proiectul crește, un fișier se poate transforma oricând într-un folder.

## Principiul care rămâne valabil
O schimbare se face **într-un singur loc**:
- regulă de margine nouă → [[neighbors.py]];
- automat concret nou → un JSON în `automata/`;
- automat general nou → un model în [[spec.py]] + o funcție și o linie în `ENGINES` în [[engines.py]];
- alt format de salvare → [[storage.py]].
