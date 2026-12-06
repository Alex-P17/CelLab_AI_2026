---
tags: [cellab, ghid, prezentare]
---
# Demonstrația L6

Scenariu de aproximativ 7 minute. Toate comenzile se rulează din `cellab/backend/` (`cd cellab/backend`).

## 1. Ideea (fără cod)
> „Cele 15 exemple din enunț se grupează în 4 automate generale: reguli locale, tabel 1D, câmpuri numerice și agenți. Toate patru sunt implementate, iar fiecare dintre cele 15 exemple e doar un fișier JSON.”

Arată tabelul „Cele 15 exemple → fișiere” din [[Clasificarea automatelor]].

## 2. Modelarea: un automat e un fișier
Deschide, în ordine:
- `automata/brians_brain.json`: stări, vecinătate, margine, reguli; fiecare regulă se citește ca o propoziție;
- `automata/sandpile.json`: o formulă;
- `automata/langtons_ant.json`: textul din enunț („on a white cell: turn right, change white → black, move forward”), scris ca acțiuni.

## 3. Citește starea, aplică regulile, produce starea nouă
Un exemplu din fiecare automat general, pe datele din enunț:
```bash
uv run cellab run brians_brain      # rule   – exemplul din enunț
uv run cellab run rule_30           # table  – 0000001000000
uv run cellab run sandpile          # field  – 0 1 2 / 2 8 1 / 1 2 0
uv run cellab run voter             # rule   – A A B A / B B A A / A B B B
uv run cellab run falling_sand      # agents – nisipul cade și se adună
uv run cellab run traffic_speed     # agents – ambuteiaje din frânări aleatoare
```
La fiecare generație se afișează și numărul de celule din fiecare stare: `(EMPTY: 46, CAR: 14)`.

## 4. Parametrii experimentului
Deschide `experiments/predator_prey.json`: număr de generații, stare inițială aleatoare (probabilitate pe tip de agent, dimensiune, seed), `store_intermediate: false`.
```bash
uv run cellab run predator_prey     # afișează doar generațiile 0 și 30
```

## 5. Salvare și recuperare (și pentru simulări aleatoare)
```bash
uv run cellab run ecosystem --save eco    # 30 de generații, salvate
uv run cellab resume eco --steps 5        # pornește de la 30, continuă până la 35
```
Deschide `results/eco.json`: automatul, parametrii, celulele, agenții cu energia lor și starea generatorului de numere aleatoare. Testul `test_reluare_identica_pentru_orice_automat` arată că reluarea dă exact același rezultat ca o rulare fără întrerupere.

## 6. Generalitatea: un automat nou, fără cod
Creează `automata/seeds.json` și un experiment (vezi [[Cum adaug un automat]]), apoi:
```bash
uv run cellab run seeds
```
Arată și o greșeală: schimbă `"to": "ALIVE"` în `"to": "ALIV"` → mesaj clar, simularea nu pornește.

## 7. Testele
```bash
uv run pytest -v
```
De arătat: `test_rule_30_primele_generatii`, `test_sandpile_exemplul_din_enunt`, `test_furnica_primii_4_pasi_fac_un_patrat`, `test_fara_frane_si_viteza_maxima_1_e_rule_184`, `test_reluare_identica_pentru_orice_automat`, `test_constructii_respinse`.

## Întrebări probabile
| Întrebare | Răspuns |
|---|---|
| De ce 4 automate generale? | Atâtea feluri de informație poate folosi o celulă: câți vecini, care vecini exact, valorile lor numerice, sau entități care se mută. Vezi [[Clasificarea automatelor]] |
| Ce e hardcodat? | Doar cele patru automate generale (cum se calculează o generație) și vocabularul de acțiuni al agenților. Niciun automat concret nu apare în cod |
| Formulele se execută cu `eval`? | Nu. Sunt verificate nod cu nod; `__import__('os')` e respins. Vezi [[formula.py]] |
| Ce se întâmplă când doi agenți vor aceeași celulă? | Agenții acționează pe rând; al doilea o găsește ocupată. Vezi [[agents.py]] |
| De ce Diffusion dă 11,11 și nu 33 ca în enunț? | Căldura se conservă: 100 / 9 = 11,11. Enunțul greșește |
| De ce Traffic e și tabel, și agenți? | Varianta simplă e Rule 184 (tabel); cea cu viteze are atribute (viteza), deci agenți. Un test arată că, fără frânări și cu viteza maximă 1, sunt identice |
| Ce se întâmplă la margine? | Parametrul `boundary`: `wrap` sau `fixed`. Vezi [[Vecinatati si margini]] |
| Ce se întâmplă dacă JSON-ul e greșit? | E respins cu mesaj clar. Vezi [[Validare]] |
