---
tags: [cellab, fisier]
fisier: backend/tests/
---
# Teste

`uv run pytest` (din `backend/`): **74 de teste**.

| Fișier | Nr. | Ce verifică |
|---|---|---|
| `test_spec.py` | 19 | fiecare JSON din `automata/` e valid; validarea prinde stări nedeclarate, vecini imposibili, câmpuri scrise greșit, operatori greșiți, tabele incomplete; tabelul Rule 30 = cel din enunț; tabelul Traffic = Rule 184 |
| `test_engines.py` | 19 | vecinătăți și margini; **blinker** (perioada 2), **block** (stabil), **glider** (diagonal în 4 pași), celulă izolată; **Brian's Brain** (FIRING→DYING→OFF, naștere doar cu exact 2 vecini); **Forest Fire** pe exemplul din enunț; **Rule 30** pe exemplul din enunț; **Traffic** (avansează, așteaptă, numărul de mașini se păstrează); grila primită nu se modifică; **un automat nou (Crystal Growth) doar din JSON** |
| `test_experiment.py` | 24 | fiecare experiment din `experiments/` rulează; numărul de generații; `store_intermediate`; continuarea în etape; starea aleatoare (probabilitate, seed, seed ales automat, 1D); validarea parametrilor |
| `test_storage.py` | 7 | salvare = încărcare; **reluarea după salvare continuă identic**; fișierul e citibil; 1D; folder creat automat; fișier lipsă; fișier modificat greșit e respins |
| `test_cli.py` | 5 | `list`, `run`, `run --save` + `resume`, eroare fără crash, mesaje de validare scurte |

## Principii
1. **Rezultat cunoscut dinainte, nu doar „rulează”.** Un test care verifică doar că programul nu crapă ar trece și cu reguli greșite.
2. **Exemplele din enunț** sunt folosite ca date de test: grila Forest Fire, `0000001000000` la Rule 30, drumul la Traffic.
3. **Grile scrise ca text**, ușor de citit:
   ```python
   BLINKER_V = [".....", "..#..", "..#..", "..#..", "....."]
   BLINKER_H = [".....", ".....", ".###.", ".....", "....."]
   ```
4. **Nume care spun ce verifică**: `test_blinker_oscileaza_cu_perioada_2`.
5. **Fără fișiere lăsate în urmă**: testele scriu în foldere temporare (`tmp_path`).
6. **Fișierele noi sunt testate automat**: orice JSON adăugat în `automata/` sau `experiments/` intră singur în teste.

```bash
uv run pytest -v              # toate, cu nume
uv run pytest -k glider -v    # doar cele care conțin „glider”
```
