---
tags: [cellab, ghid, prezentare]
---
# Demonstrația L6

Scenariu de aproximativ 5 minute. Toate comenzile se rulează din `backend/`.

## 1. Ideea (fără cod)
> „Cele 15 exemple din enunț se grupează în 4 automate generale. Pentru L6 am implementat două: **reguli locale** și **tabel 1D**. Orice automat din aceste două categorii se descrie doar în JSON.”

Arată tabelul din [[Clasificarea automatelor]].

## 2. Modelarea: un automat e un fișier
Deschide `automata/brians_brain.json`: stări, vecinătate, margine, reguli. Fiecare regulă se citește ca o propoziție.

## 3. Citește starea, aplică regulile, produce starea nouă
```bash
uv run cellab run brians_brain      # exemplul din enunț
uv run cellab run forest_fire       # exemplul din enunț
uv run cellab run rule_30           # exemplul din enunț: 0000001000000
uv run cellab run traffic           # exemplul din enunț
```

## 4. Parametrii experimentului
Deschide `experiments/game_of_life_random.json`: număr de generații, stare inițială aleatoare (probabilitate, dimensiune, seed), `store_intermediate: false`.
```bash
uv run cellab run game_of_life_random     # afișează doar generațiile 0 și 30
```

## 5. Salvare și recuperare
```bash
uv run cellab run glider --save planor    # 8 generații, salvate
uv run cellab resume planor --steps 4     # pornește de la generația 8, continuă până la 12
```
Deschide `results/planor.json`: se văd automatul, parametrii și grilele, ca text.

## 6. Generalitatea: un automat nou, fără cod
Creează `automata/crystal_growth.json` și un experiment (vezi [[Cum adaug un automat]]), apoi:
```bash
uv run cellab run crystal_growth
```

## 7. Testele
```bash
uv run pytest -v
```
De arătat: `test_glider_se_deplaseaza_diagonal_in_4_pasi`, `test_rule_30_primele_generatii`, `test_reluare_dupa_salvare_continua_identic`, `test_automat_nou_doar_din_json`.

## Întrebări probabile
| Întrebare | Răspuns |
|---|---|
| De ce doar 2 automate generale? | L6 cere 2–3; acestea două se descriu complet prin date. Vezi [[De ce un proiect minimal]] |
| Ce e hardcodat? | Doar cele două automate generale (cum se calculează o generație). Niciun automat concret nu apare în cod |
| De ce Traffic e tabel 1D? | Regula lui depinde de *unde* e mașina (în față / în spate), nu de *câte* mașini sunt în jur. Este Rule 184 |
| Ce se întâmplă la margine? | Parametrul `boundary`: `wrap` sau `fixed`. Vezi [[Vecinatati si margini]] |
| Ce se întâmplă dacă JSON-ul e greșit? | E respins cu mesaj clar. Vezi [[Validare]] |
