---
tags: [cellab, pas]
---
# Pas 3: Experimentul

**Cerința L6 acoperită:** *parametrii experimentului.*

## Ce am făcut
În [[experiment.py]]:
1. **`Experiment`**, adică parametrii:
   - `automaton`: ce automat;
   - `generations`: câte generații;
   - `store_intermediate`: se păstrează toate generațiile sau doar prima și ultima;
   - `initial`: starea inițială, **manuală** (desenată ca text) sau **aleatoare** (cu probabilități pe stări, `shape` și `seed`).
2. **`initial_grid`**: construiește generația 0.
3. **`start` / `advance` / `simulate`**: pornesc simularea și avansează cu N generații.
4. Experimentele exemplu, din enunț. Vezi [[Experimente JSON]].

## Decizii
- **Experimentul e separat de automat.** Automatul spune *cum* evoluează lumea; experimentul spune *de unde pornește* și *cât rulează*. Game of Life poate fi rulat cu un blinker, un glider sau o grilă aleatoare, fără să modificăm `game_of_life.json`.
- **Manual sau aleator**, pentru că enunțul cere ca lumea inițială să poată fi „set or generated”.
- **Seed la starea aleatoare.** Dacă lipsește, se alege unul și se păstrează în experiment. Orice grilă aleatoare poate fi reprodusă, iar după salvare știm exact de unde a pornit simularea.
- **`start` și `advance` separate**, ca o simulare să poată fi continuată oricând, inclusiv după încărcare de pe disc. Un test verifică faptul că 4 + 6 pași dau exact cât 10.
- **Cu `store_intermediate: false` se păstrează prima și ultima generație**: prima ca să știm de unde a pornit simularea, ultima ca să putem continua.

## Fișiere
[[experiment.py]] · [[Experimente JSON]] · `tests/test_experiment.py` ([[Teste]])

Anterior: [[Pas 2 - Aplicarea regulilor]] · Următorul: [[Pas 4 - Salvare si recuperare]]
