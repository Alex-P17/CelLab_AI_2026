---
tags: [cellab, fisier, central]
fisier: backend/src/cellab/agents.py
---
# agents.py

**Rol:** automatul general **agenți**: cum arată lumea și cum se calculează o generație. Formatul JSON e în [[spec.py]] (`AgentAutomaton`).

## Lumea: `AgentWorld`
Două straturi:
- `cells`: matrice de indici în `automaton.cells` (ex. 0 = WHITE, 1 = BLACK);
- `agents`: listă de `Agent(species, pos, attrs)`, ordonată după poziție. Într-o celulă e cel mult un agent.

`view(automaton)` dă grila de indici în `automaton.states` = `cells + tipurile de agenți`, cu agentul deasupra celulei. Așa se afișează și se scrie starea inițială: la Langton, `.` = WHITE, `#` = BLACK, `A` = ANT. `from_view` face invers (sub un agent se pune prima stare din `cells`).

## O generație: `act(world, automaton, rng)`
```
1. (în engines.step_agents) celulele se actualizează cu cell_rules, ca la "rule"
2. se notează lumea de la începutul generației (ce PERCEP agenții)
3. ordinea: aleatoare (order: "random") sau de jos în sus (order: "bottom_up")
4. fiecare agent care exista la început și n-a fost mâncat execută acțiunile lui
5. agenții vii, sortați după poziție = lumea nouă
```

## Acțiunile
| Acțiune | Ce face | Poate eșua? |
|---|---|---|
| `turn` | `dir` se rotește: `left`, `right`, `back` | nu |
| `paint` | celula de sub agent primește starea `cell` | nu |
| `move` | se mută într-o celulă liberă: `forward`/`back`/`left`/`right`, `N`…`NW`, `neighbor`, `anywhere`, sau o listă de opțiuni încercate în ordine; `steps` (formulă) = câte celule | da, dacă nu există celulă liberă |
| `eat` | mănâncă `food` dintr-o celulă vecină (agent: dispare; celulă: devine prima stare) și se mută acolo; `gain` crește atributele | da, dacă nu are ce mânca |
| `reproduce` | un agent nou, cu atributele inițiale, `neighbor` sau `anywhere`, opțional doar pe celule `onto`; `cost` scade atributele părintelui | da, dacă nu e loc |
| `set` | `attr` = formula `value` | nu |
| `die` | agentul dispare | nu |

Comun tuturor: `if` (condiție), `probability`, `else` (acțiunile făcute dacă aceasta **n-a reușit**). Exemplu, vulpea:
```json
{ "do": "eat", "food": "RABBIT", "gain": { "energy": 2 }, "else": [{ "do": "move", "to": "neighbor" }] }
```

## Ce percepe un agent (în formule)
| Funcție | Valoare |
|---|---|
| `count(X)` | câți vecini sunt agenți de tipul X / celule în starea X |
| `occupied()` | câți vecini sunt ocupați de agenți |
| `gap()` | câte celule libere sunt în fața lui, până la primul agent |
| `on(X)` | 1 dacă celula de sub el e în starea X |
| atributele lui | `energy`, `speed`, `age`… |

## Decizii
- **Agenții acționează pe rând, nu simultan.** Doi agenți care vor aceeași celulă ar cere o regulă de conflict; pe rând, al doilea vede celula deja ocupată.
- **Percep lumea de la începutul generației, acționează pe cea curentă.** Astfel rezultatul nu depinde de ordine acolo unde n-ar trebui: traficul cu viteze e echivalent cu actualizarea simultană din literatura de specialitate (testul `test_fara_frane_si_viteza_maxima_1_e_rule_184`), dar două mașini tot nu pot ajunge în aceeași celulă.
- **Un vocabular mic de acțiuni**, nu cod per automat. Toate cele 6 exemple cu agenți din enunț sunt JSON; un robot care ocolește pereții (`test_agent_nou_doar_din_json`) la fel.
- **Fără atribute implicite** (ex. vârstă incrementată automat). O valoare care se schimbă la fiecare generație ar face ca lumea să nu mai fie niciodată „stabilă”, iar întrebările despre stări stabile și cicluri n-ar mai avea sens. Cine are nevoie de `age` îl declară și îl crește explicit (iepurele din Predator–Prey).
- **`order: "bottom_up"`** pentru materiale care cad: o coloană de nisip cade toată odată, nu cu goluri.

Teste: `test_agents.py` ([[Teste]]).
