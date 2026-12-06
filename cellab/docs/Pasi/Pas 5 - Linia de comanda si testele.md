---
tags: [cellab, pas]
---
# Pas 5: Linia de comandă și testele

## Ce am făcut
1. [[cli.py]]: trei comenzi, `list`, `run` și `resume`.
2. Testele complete: 74. Vezi [[Teste]].
3. `README.md` (instalare, configurare, utilizare) și această documentație.

## Decizii
- **Terminal, nu interfață grafică.** L6 nu cere interfață grafică, dar avem nevoie de un mod de a demonstra. `cli.py` doar citește argumentele, apelează [[experiment.py]] / [[storage.py]] și afișează rezultatul.
- **`argparse` din biblioteca standard**, fără dependențe în plus.
- **Doar caractere ASCII** pentru grile (`.`, `#`, `*`), ca să meargă în orice terminal, inclusiv în Windows.
- **Erorile apar ca mesaje clare** (`Eroare: …`), fără stack trace.

## Cum se folosește
```bash
uv run cellab list
uv run cellab run rule_30
uv run cellab run glider --save planor
uv run cellab resume planor --steps 4
```
Scenariul complet pentru laborator: [[Demonstratia L6]].

Anterior: [[Pas 4 - Salvare si recuperare]] · Următorul: [[Pas 6 - Celelalte automate generale]]
