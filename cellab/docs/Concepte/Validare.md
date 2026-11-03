---
tags: [cellab, concept]
---
# Validare

Orice automat și orice experiment sunt verificate **înainte** de rulare, cu **Pydantic**. Modelele sunt în [[spec.py]] și [[experiment.py]].

## Ce se verifică
**La automat** ([[spec.py]]):
- câmpurile obligatorii există și au tipul corect;
- `neighborhood`, `boundary`, `op` au doar valori permise;
- **câmpurile necunoscute sunt respinse**: `"neighbourhood"` scris greșit e o eroare, nu e ignorat în tăcere;
- stările sunt unice;
- orice stare folosită în reguli (`from`, `to`, `count`) e declarată în `states`;
- numărul de vecini e posibil: 5 vecini la von Neumann (maximum 4) e o eroare;
- `in` / `not_in` primesc o listă, iar ceilalți operatori un singur număr;
- la `table`: exact unul dintre `rule_number` (0–255) și `table`, iar tabelul are exact cheile `000`…`111`, cu valori 0 sau 1.

**La experiment** ([[experiment.py]]):
- `generations` ≥ 0;
- `random` are `shape`; `shape` și `seed` apar doar la `random`;
- probabilitățile sunt între 0 și 1, cu suma maxim 1.

**La pornirea simulării** (când avem și automatul, și experimentul):
- stările din `weights` există în automat;
- grila manuală nu folosește simboluri pentru stări inexistente (un `*` la Game of Life);
- `table` primește o grilă 1D, iar `rule` o grilă 2D.

**La încărcarea unei simulări salvate** ([[storage.py]]): automatul și experimentul se **validează din nou**. Un fișier modificat greșit de mână e respins (`test_fisier_modificat_gresit_e_respins`).

## Exemple de mesaje
```
regula 1: starea 'ZOMBIE' nu e declarată în 'states'
regula 1: 5 vecini e imposibil pentru 'von_neumann' (maxim 4)
operatorul 'in' cere o listă de valori
starea 'ZOMBIE' nu există; stări: ['DEAD', 'ALIVE']
'random' cere 'shape': [lungime] sau [rânduri, coloane]
neighbourhood: Extra inputs are not permitted        ← câmp scris greșit
```
În terminal, [[cli.py]] afișează fiecare problemă pe un rând: `Eroare: <câmp>: <problema>`.

## De ce Pydantic
- regulile de validare stau **lângă** definiția datelor, nu împrăștiate prin cod;
- mesajele indică exact câmpul greșit;
- câmpul `kind` alege automat modelul (`RuleAutomaton` sau `TableAutomaton`), adică o *uniune discriminată*. La fel, câmpul `type` pentru starea inițială.
