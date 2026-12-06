---
tags: [cellab, pas]
---
# Pas 2: Aplicarea regulilor

**Cerința L6 acoperită:** *„the system is able to read the current generation (state), apply the rule(s) and generate a new state”.*

## Ce am făcut
1. [[grid.py]]: lumea e o matrice NumPy de indici de stare. Am adăugat conversia text ↔ grilă (`"..#.."`).
2. [[neighbors.py]]: numărarea vecinilor (Moore / von Neumann) cu margini (wrap / fixed), fără bucle pe celule.
3. [[engines.py]]:
   - `step_rule`: aplică regulile locale din JSON;
   - `step_table`: aplică tabelul 1D;
   - `step(grid, automaton)`: alege funcția după `kind`. (Ulterior și `step_field`, `step_agents`: [[Pas 6 - Celelalte automate generale]].)
4. Teste cu **rezultate cunoscute dinainte** (`test_engines.py`).

## Decizii
- **O funcție pentru fiecare automat general**, alese printr-un dicționar `ENGINES = {"rule": …, "table": …}`. Fără lanțuri de `if` împrăștiate prin cod.
- **Actualizare sincronă**: regulile se verifică pe generația curentă, iar rezultatul merge într-o grilă nouă. Vezi [[Actualizare sincrona]].
- **Prima regulă potrivită câștigă**, iar fără potrivire celula rămâne cum era. E cea mai simplă semantică și corespunde felului în care sunt formulate regulile în enunț.
- **Testele compară cu rezultate cunoscute**, nu verifică doar că „rulează”: blinker (perioada 2), block (stabil), glider (deplasare diagonală în 4 pași), ciclul din Brian's Brain, pădurea din enunț arde complet, triunghiul Rule 30 din enunț, mașinile se conservă pe drumul circular.

## Fișiere
[[grid.py]] · [[neighbors.py]] · [[engines.py]] · `tests/test_engines.py` ([[Teste]])

Anterior: [[Pas 1 - Formatul automatului]] · Următorul: [[Pas 3 - Experimentul]]
