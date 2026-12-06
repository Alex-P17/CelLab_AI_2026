---
tags: [cellab, fisier]
fisier: backend/tests/
---
# Teste

`uv run pytest` (din `cellab/backend/`): **214 teste**.

| Fișier | Nr. | Ce verifică |
|---|---|---|
| `test_spec.py` | 41 | fiecare JSON din `automata/` e valid; `kind` alege automatul general; validarea prinde stări nedeclarate, vecini imposibili, câmpuri scrise greșit, operatori greșiți, tabele incomplete, probabilități în afara intervalului, simboluri greșite; Rule 30 = tabelul din enunț; Traffic = Rule 184 |
| `test_engines.py` | 27 | vecinătăți și margini; **Game of Life** (blinker, block, glider); **Brian's Brain**; **Forest Fire** pe exemplul din enunț; **Rule 30**, **Traffic**; **Cyclic**, **Voter** (exemplul din enunț, egalitatea), **Epidemic** (infectare cu ≥ 2 vecini, vindecare după 3 generații), **Crystal Growth**; reguli cu **probabilitate** (media, probabilitate pe vecin, același seed = același rezultat) |
| `test_fields.py` | 11 | **Sandpile** pe exemplul din enunț, stabilizare, conservare, pierderi la margine; **Diffusion** (un pas, media 11,11, conservarea exactă); un câmp nou doar din JSON; formule greșite respinse |
| `test_agents.py` | 34 | **Langton's Ant** (primii 4 pași, pe negru); **trafic cu viteze** (= Rule 184 fără frânări, fără coliziuni, accelerare); **Predator–Prey** (vulpea mănâncă, moare fără energie, iepurele se înmulțește); **Schelling** (mulțumit / nemulțumit, stare stabilă); **Falling Sand** (cade, ocolește, coloana cade odată, se așază); **Ecosystem** (mănâncă iarbă, puiul apare pe iarbă, iarba crește); un agent nou doar din JSON; validarea agenților |
| `test_formula.py` | 18 | aritmetică, comparații ca 1 / 0, logică, funcții, matrici; **construcții periculoase respinse** (`__import__`, atribute, `lambda`) |
| `test_experiment.py` | 46 | fiecare experiment din `experiments/` rulează; numărul de generații; `store_intermediate`; continuarea în etape; starea aleatoare (probabilitate, seed, 1D, agenți); `uniform` la câmpuri; simbolurile automatului; validarea parametrilor |
| `test_storage.py` | 18 | salvare = încărcare; **reluarea după salvare continuă identic, pentru toate automatele generale, inclusiv cele stocastice**; agenții cu atributele lor; câmpurile ca numere; fișier lipsă / modificat greșit |
| `test_dataset.py` | 5 | perechile din setul de date = generația următoare din simulator; același seed = același set; 3 stări; salvare / încărcare; doar automate `rule` |
| `test_learn.py` | 9 | experimentul rețelei neuronale în varianta scurtă: CNN-ul învață regula (512 / 512 vecinătăți, grile de altă dimensiune); MLP-ul nu se aplică pe altă dimensiune; raportul se scrie; metricile; margine `fixed` și 3 stări; comanda `predict` (fără greșeli cu rețeaua antrenată, `X` la o rețea neantrenată, mesaj clar dacă lipsește rețeaua) |
| `test_cli.py` | 5 | `list`, `run`, `run --save` + `resume`, eroare fără crash, mesaje de validare scurte |

## Principii
1. **Rezultat cunoscut dinainte, nu doar „rulează”.** Un test care verifică doar că programul nu crapă ar trece și cu reguli greșite.
2. **Exemplele din enunț** sunt folosite ca date de test: grila Forest Fire, `0000001000000` la Rule 30, `0 1 2 / 2 8 1 / 1 2 0` la Sandpile, `A A B A / …` la Voter.
3. **Proprietăți, acolo unde rezultatul exact e aleator**: numărul de mașini se păstrează, două mașini nu ajung în aceeași celulă, frecvența unei probabilități e aproape de valoarea ei.
4. **Grile scrise ca text**, ușor de citit:
   ```python
   assert show(SAND, ["..s..", ".##.."]) == [".....", ".##s."]   # nisipul ocolește la dreapta
   ```
5. **Nume care spun ce verifică**: `test_fara_frane_si_viteza_maxima_1_e_rule_184`.
6. **Fără fișiere lăsate în urmă**: testele scriu în foldere temporare (`tmp_path`).
7. **Fișierele noi sunt testate automat**: orice JSON adăugat în `automata/` sau `experiments/` intră singur în teste.

```bash
uv run pytest -v              # toate, cu nume
uv run pytest -k sand -v      # doar cele care conțin „sand”
```
