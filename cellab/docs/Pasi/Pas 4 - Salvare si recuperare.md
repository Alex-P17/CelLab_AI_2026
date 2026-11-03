---
tags: [cellab, pas]
---
# Pas 4: Salvare și recuperare

**Cerința L6 acoperită:** *state storage and recovery.*

## Ce am făcut
În [[storage.py]]: `save_run` scrie simularea într-un fișier JSON, iar `load_run` o reface. Simularea încărcată se continuă cu `advance`, exact ca una care n-a fost întreruptă.

## Ce conține fișierul salvat
`backend/results/planor.json`:
```json
{
  "automaton":  { "kind": "rule", "name": "Game of Life", "states": [...], "rules": [...] },
  "experiment": { "automaton": "game_of_life", "generations": 8, "initial": {...}, ... },
  "generation": 8,
  "generations": {
    "0": [".#......", "..#.....", "###.....", "........", "........", "........"],
    "1": [...],
    "8": [...]
  }
}
```

## Decizii
- **Un singur fișier JSON per simulare.** E simplu de citit și de verificat de mână: deschizi fișierul și vezi grilele, scrise ca text, cu aceleași simboluri ca în terminal. Pentru grilele mici din L6, un format binar n-ar aduce nimic.
- **Automatul se copiază în fișier.** Dacă `automata/game_of_life.json` se modifică ulterior, simulările salvate rămân valide și se continuă cu regulile cu care au pornit.
- **Experimentul se salvează cu seed-ul efectiv**, inclusiv cel ales automat.
- **La încărcare, totul se validează din nou.** Un fișier stricat sau modificat greșit e respins cu un mesaj clar.
- **Folderul `results/` se creează automat** dacă lipsește (de exemplu, după o clonare nouă: e în `.gitignore`).
- **`results/` nu se pune pe GitHub.** Rezultatele se pot regenera oricând din automat + experiment.

## Dovada
`test_reluare_dupa_salvare_continua_identic`: o simulare rulată 12 generații fără întrerupere e **identică** cu una rulată 5 generații → salvată → încărcată → încă 7.

În terminal:
```bash
uv run cellab run glider --save planor      # 8 generații, salvate
uv run cellab resume planor --steps 4       # încarcă generația 8 și continuă până la 12
```

## Fișiere
[[storage.py]] · `tests/test_storage.py` ([[Teste]])

Anterior: [[Pas 3 - Experimentul]] · Următorul: [[Pas 5 - Linia de comanda si testele]]
