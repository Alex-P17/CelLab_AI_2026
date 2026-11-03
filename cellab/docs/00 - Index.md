---
tags: [cellab, index]
---
# CelLab: documentație (Livrabilul 2)

> [!info] Pe scurt
> Cele 15 automate din enunț se reduc la **4 automate generale**. Pentru L6 am implementat **două**: *reguli locale* și *tabel 1D*. Orice automat din aceste două categorii se descrie **doar în JSON**, fără cod nou. Vezi [[Clasificarea automatelor]].

## Cerințele L6 → unde sunt acoperite
| Cerința din enunț | Rezolvare | Dovada |
|---|---|---|
| Modelarea automatului: **starea lumii** | matrice de indici de stare: [[grid.py]] | [[Teste]] |
| Modelarea automatului: **regulile** | JSON validat: [[spec.py]], [[Automate JSON]] | `test_spec.py` |
| **Parametrii experimentului** | generații, stare inițială, păstrarea generațiilor intermediare: [[experiment.py]], [[Experimente JSON]] | `test_experiment.py` |
| **Salvarea și recuperarea stării** | [[storage.py]] | `test_reluare_dupa_salvare_continua_identic` |
| **Citește generația curentă, aplică regulile, produce generația nouă** | [[engines.py]], [[neighbors.py]] | `test_engines.py` |
| **Testat pe 2–3 automate** | 2 automate generale, 5 automate concrete | [[Teste]] (74 de teste) |

## Pași
1. [[Pas 0 - Instalare]]
2. [[Pas 1 - Formatul automatului]]
3. [[Pas 2 - Aplicarea regulilor]]
4. [[Pas 3 - Experimentul]]
5. [[Pas 4 - Salvare si recuperare]]
6. [[Pas 5 - Linia de comanda si testele]]

## Concepte și decizii
- [[Clasificarea automatelor]]: **partea centrală**, cele 15 exemple grupate în 4 automate generale
- [[Automatul ca date]]: de ce JSON și nu cod
- [[Validare]]
- [[Vecinatati si margini]]
- [[Actualizare sincrona]]
- [[De ce un proiect minimal]]: ce am lăsat intenționat pe dinafară
- [[Glosar]]

## Fișiere
[[pyproject.toml]] · [[spec.py]] · [[grid.py]] · [[neighbors.py]] · [[engines.py]] · [[experiment.py]] · [[storage.py]] · [[cli.py]] · [[Automate JSON]] · [[Experimente JSON]] · [[Teste]]

## Ghiduri
- [[Cum adaug un automat]]
- [[Demonstratia L6]]: ce arătăm la laborator, pas cu pas
