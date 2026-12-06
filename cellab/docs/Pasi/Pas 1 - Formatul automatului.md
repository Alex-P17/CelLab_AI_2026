---
tags: [cellab, pas]
---
# Pas 1: Formatul automatului

**Cerința L6 acoperită:** *modelarea automatului: stările și regulile.*

## Ce am făcut
1. Am grupat cele 15 exemple din enunț în 4 automate generale și am început cu două. Vezi [[Clasificarea automatelor]]. (Celelalte două: [[Pas 6 - Celelalte automate generale]].)
2. Am definit formatul JSON pentru cele două, în [[spec.py]]:
   - **reguli locale**: `states`, `neighborhood`, `boundary`, `rules` (din starea X în starea Y, dacă vecinii îndeplinesc o condiție);
   - **tabel 1D**: `states` (2), `boundary`, `rule_number` sau `table`.
3. Am adăugat [[Validare]]a: stări nedeclarate, câmpuri scrise greșit, număr imposibil de vecini, tabele incomplete.
4. Am scris automatele din enunț ca JSON: Game of Life, Brian's Brain, Forest Fire, Rule 30, Traffic. Vezi [[Automate JSON]].
5. Am scris [[pyproject.toml]].

## Decizii
- **Automatul e un fișier de date, nu cod.** Vezi [[Automatul ca date]].
- **Câmpul `kind`** alege automatul general. Pydantic alege automat modelul potrivit (`RuleAutomaton` / `TableAutomaton`).
- **Marginea e parametru explicit** (`wrap` / `fixed`): rezultatul nu trebuie să depindă de o decizie ascunsă în cod. Vezi [[Vecinatati si margini]].
- **Traffic scris ca tabel explicit**, deși e Rule 184. Așa sunt demonstrate ambele forme de descriere (`rule_number` la Rule 30, `table` la Traffic), iar un test verifică faptul că sunt echivalente.

## Fișiere
[[spec.py]] · [[Automate JSON]] · [[pyproject.toml]] · `tests/test_spec.py` ([[Teste]])

Anterior: [[Pas 0 - Instalare]] · Următorul: [[Pas 2 - Aplicarea regulilor]]
