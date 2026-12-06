---
tags: [cellab, index]
---
# CelLab: documentație

> [!info] Pe scurt
> Cele 15 automate din enunț se reduc la **4 automate generale**: *reguli locale*, *tabel 1D*, *câmpuri numerice* și *agenți*. Toate patru sunt implementate, iar **toate cele 15 exemple** (plus Game of Life) rulează, fiecare descris **doar în JSON**, fără cod nou. Vezi [[Clasificarea automatelor]].

> [!info] Livrabilul 3 (rețeaua neuronală)
> [[Livrabilul 3 - Reteaua neuronala]]: setul de date, modelele, rezultatele și dovezile de generalizare. Raportul generat: [[Raport Game of Life]].

## Cerințele L6 → unde sunt acoperite
| Cerința din enunț | Rezolvare | Dovada |
|---|---|---|
| Modelarea automatului: **starea lumii** | grilă de stări, grilă de numere sau celule + agenți: [[grid.py]], [[world.py]], [[agents.py]] | [[Teste]] |
| Modelarea automatului: **regulile** | JSON validat: [[spec.py]], [[formula.py]], [[Automate JSON]] | `test_spec.py`, `test_formula.py` |
| **Parametrii experimentului** | generații, stare inițială, păstrarea generațiilor intermediare: [[experiment.py]], [[Experimente JSON]] | `test_experiment.py` |
| **Salvarea și recuperarea stării** | [[storage.py]] | `test_reluare_identica_pentru_orice_automat` |
| **Citește generația curentă, aplică regulile, produce generația nouă** | [[engines.py]], [[neighbors.py]], [[agents.py]] | `test_engines.py`, `test_fields.py`, `test_agents.py` |
| **Testat pe 2–3 automate** | 4 automate generale, 19 automate concrete (toate cele 15 din enunț) | [[Teste]] (214 teste) |

## Pași
1. [[Pas 0 - Instalare]]
2. [[Pas 1 - Formatul automatului]]
3. [[Pas 2 - Aplicarea regulilor]]
4. [[Pas 3 - Experimentul]]
5. [[Pas 4 - Salvare si recuperare]]
6. [[Pas 5 - Linia de comanda si testele]]
7. [[Pas 6 - Celelalte automate generale]]

## Concepte și decizii
- [[Clasificarea automatelor]]: **partea centrală**, cele 15 exemple grupate în 4 automate generale
- [[Automatul ca date]]: de ce JSON și nu cod
- [[Validare]]
- [[Vecinatati si margini]]
- [[Actualizare sincrona]]
- [[De ce un proiect minimal]]: ce am lăsat intenționat pe dinafară
- [[Glosar]]

## Fișiere
[[pyproject.toml]] · [[spec.py]] · [[formula.py]] · [[grid.py]] · [[neighbors.py]] · [[engines.py]] · [[agents.py]] · [[world.py]] · [[experiment.py]] · [[storage.py]] · [[cli.py]] · [[Automate JSON]] · [[Experimente JSON]] · [[Teste]]

## Ghiduri
- [[Cum adaug un automat]]
- [[Demonstratia L6]]: ce arătăm la laborator, pas cu pas
