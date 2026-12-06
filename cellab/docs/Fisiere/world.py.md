---
tags: [cellab, fisier]
fisier: backend/src/cellab/world.py
---
# world.py

**Rol:** **lumea, pentru oricare automat**: citire din text, afișare, salvare. Restul aplicației ([[experiment.py]], [[storage.py]], [[cli.py]]) lucrează doar prin aceste funcții și nu trebuie să știe cum arată lumea fiecărui automat general.

| Automat general | Lumea |
|---|---|
| `rule`, `table` | grilă de indici de stare (`np.ndarray`, 2D / 1D) |
| `field` | grilă de numere (`np.ndarray`, 2D) |
| `agents` | `AgentWorld` (celule + agenți, 1D sau 2D), vezi [[agents.py]] |

| Funcție | Ce face |
|---|---|
| `parse(rows, automaton)` | starea inițială scrisă de mână → lume; verifică simbolurile și dimensiunea |
| `render(world, automaton)` | lume → text pentru terminal (la numere, coloane aliniate) |
| `encode` / `decode` | lume ↔ valoare JSON, pentru fișierele salvate |
| `population(world, automaton)` | câte celule / câți agenți sunt în fiecare stare; la câmpuri, suma valorilor |
| `symbols_of`, `legend` | simbolurile automatului (`"symbols"` sau `.#*+@%&o`) și legenda |
| `check_dimensions` | `rule` și `field` cer 2D, `table` 1D, `agents` 1D sau 2D |

## Decizii
- **Un singur loc care cunoaște toate formele lumii.** Un automat general nou cu o lume diferită înseamnă modificări aici, nu în experiment, salvare și terminal.
- **`population`** e afișat de terminal la fiecare generație (`(EMPTY: 46, CAR: 14)`). Răspunde direct la întrebarea „câte celule de tipul X există după N iterații?” din enunț.
