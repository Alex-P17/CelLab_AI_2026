---
tags: [cellab, livrabil3, central]
---
# Livrabilul 3: rețeaua neuronală

**Cerința (L11):** *„Building a dataset of generations and running a NN or RL experiment on it.”* Profesorul cere în plus să arătăm că rețeaua **generalizează**, adică a învățat ceva, nu doar a memorat datele de antrenare.

> [!success] Pe scurt
> O rețea convoluțională cu **610 parametri**, antrenată pe 200 de grile 32×32 de **Game of Life**, prezice generația următoare **100% corect** pe toate seturile de test nevăzute: alte densități, grile de 16 ori mai mari, configurații „mature”. Dă răspunsul corect pentru **toate cele 512 vecinătăți posibile** și rulează singură **100 de generații** fără nicio greșeală. Antrenată pe **o singură grilă 12×12**, care conține doar ~125 din cele 512 vecinătăți, ghicește corect și vecinătățile pe care **nu le-a văzut niciodată**. O rețea de control, care poate doar memora, ajunge la 100% pe antrenare, dar la **0%** grile corecte pe date noi.

## 1. Sarcina
- **Automatul:** Game of Life (`automata/game_of_life.json`), cel mai cunoscut automat celular. Nu e o sarcină trivială pentru rețele mici: Springer & Kenyon, *„It's Hard for Neural Networks to Learn the Game of Life”* (2020).
- **Intrarea:** generația *t* (o grilă de 0 / 1).
- **Ieșirea:** generația *t + 1*: pentru fiecare celulă, starea ei (clasificare cu 2 clase).
- **Răspunsul corect** e calculat de simulatorul nostru (`engines.step`), deci e exact.

Codul e general: merge pentru orice automat `rule` (de exemplu `uv run cellab dataset brians_brain`, cu 3 stări).

## 2. Setul de date (`dataset.py`)
Perechi (generația *t*, generația *t + 1*), produse cu simulatorul, salvate în `backend/datasets/game_of_life.npz` (0,5 MB, reproductibil din seed).

| Parte | Grile | Ce conține | Folosită pentru |
|---|---|---|---|
| `train` | 200 × 32×32 | aleatoare, densitate 10–60% | **antrenare** |
| `val` | 100 × 32×32 | aceeași distribuție | alegerea modelului (nu antrenare) |
| `test_same` | 500 × 32×32 | aceeași distribuție | generalizare la grile noi |
| `test_sparse` | 300 × 32×32 | densitate 3–8% | **altă distribuție** (sub intervalul de antrenare) |
| `test_dense` | 300 × 32×32 | densitate 70–90% | **altă distribuție** (peste interval) |
| `test_large` | 30 × 128×128 | grile de 16 ori mai mari | **altă dimensiune** |
| `test_evolved` | 300 × 32×32 | grile evoluate 30–80 de generații: blocuri, oscilatoare, planoare | **configurații structurate**, foarte diferite de zgomotul aleator |

Fiecare parte are propriul generator de numere aleatoare (din același seed), deci părțile sunt independente.

## 3. Modelele (`learn.py`)
| Model | Ce vede | Parametri | Rol |
|---|---|---|---|
| **copy** | — | 0 | referință: „nimic nu se schimbă”. Arată că 66% celule corecte nu înseamnă nimic |
| **MLP** | toată grila deodată (1024 de celule → 2 straturi de 1024 → 1024 de celule) | 5,2 milioane | **control**: poate memora orice, dar nu știe ce e un vecin |
| **CNN** | doar vecinătatea 3×3 a fiecărei celule; aceleași ponderi în toate celulele | **610** | modelul propus |

CNN-ul: convoluție 3×3 (16 filtre) → ReLU → convoluție 1×1 (16) → ReLU → convoluție 1×1 (2 clase). Marginea grilei e tratată ca în automat (`wrap`: grila se închide ca un tor), deci rețeaua merge pe orice dimensiune.

**Antrenare:** PyTorch, Adam (lr 0,01), entropie încrucișată, 1500 de pași cu câte 32 de grile. Se păstrează modelul cu cea mai mică eroare pe `val`. CNN-ul e antrenat de 5 ori, cu inițializări diferite; modelul final e ales **doar după `val`**, niciodată după test. MLP-ul e antrenat 3000 de pași, fără oprire după validare, până își știe perfect datele de antrenare.

**Metrici:**
- `cell`: proporția celulelor corecte;
- `changed`: proporția corectă **doar printre celulele care își schimbă starea**. E partea grea: modelul „copy” are 0% aici;
- `board`: proporția grilelor corecte **în întregime** (o singură celulă greșită = grilă greșită).

## 4. Rezultate
Comanda: `uv run cellab learn game_of_life` (~70 s pe procesor). Raportul complet: [[Raport Game of Life]].

| Set (nevăzut la antrenare, cu excepția `train`) | copy, board | MLP: cell / board | **CNN: cell / board** |
|---|---|---|---|
| `train` | 0% | 100% / 100% | 100% / 100% |
| `test_same` | 0% | 71,5% / **0%** | **100% / 100%** |
| `test_sparse` | 0% | 98,9% / 8,3% | **100% / 100%** |
| `test_dense` | 0% | 97,7% / 0% | **100% / 100%** |
| `test_large` (128×128) | 0% | nu se poate aplica | **100% / 100%** |
| `test_evolved` | 0,3% | 88,3% / 0% | **100% / 100%** |

Pe celulele care se schimbă (`changed`), la `test_same`: copy 0%, MLP 61%, **CNN 100%**.

**Teste suplimentare ale CNN-ului:**
- **Toate vecinătățile:** există 2⁹ = 512 configurații 3×3 posibile. CNN-ul dă starea corectă a celulei din centru pentru **512 din 512**, adică implementează exact regula Game of Life.
- **Rulare autonomă:** pornind de la 20 de grile noi 64×64, rețeaua își folosește propriile predicții timp de 100 de generații. O singură greșeală s-ar propaga, dar **20 din 20** simulări sunt identice cu simulatorul la fiecare pas.
- **Stabilitatea antrenării:** toate cele 5 inițializări ajung la 100% pe `test_same`.

### Curba de învățare: o singură grilă de antrenare
CNN-ul antrenat pe **o singură** grilă, din ce în ce mai mare. O grilă mică nu conține toate cele 512 vecinătăți; întrebarea e dacă răspunde corect și la cele nevăzute.

| Grila de antrenare | Vecinătăți diferite văzute | Vecinătăți corecte (din 512) | Grile `test_same` corecte |
|---|---|---|---|
| 4×4 | 16 | 197–376 | 0% |
| 6×6 | ~35 | 354–398 | 0% |
| 8×8 | ~60 | 442–460 | 0% |
| 12×12 | ~125 | 475, **512, 512** | 0%, **100%, 100%** |
| 16×16 | ~200 | 484, **512, 512** | 0%, **100%, 100%** |
| 32×32 | ~420 | **512, 512, 512** | **100%, 100%, 100%** |

(3 grile diferite pe fiecare rând.) De la 12×12, în 2 din 3 cazuri rețeaua a văzut **doar ~125 de vecinătăți și le rezolvă corect pe toate cele 512**: cele ~390 nevăzute le deduce din regulă. Sub ~60 de vecinătăți, informația nu ajunge.

## 5. Concluzia: a învățat, nu a memorat
1. **Aceleași date, două rezultate opuse.** MLP-ul și CNN-ul văd aceleași 200 de grile și ambele ajung la 100% pe ele. Pe grile noi, MLP-ul are 0% grile corecte (pe celulele care se schimbă e aproape de ghicit la întâmplare), iar CNN-ul are 100%. Diferența nu vine din date, ci din ce poate reprezenta modelul: MLP-ul memorează grile întregi; CNN-ul e forțat să găsească **o regulă locală, aceeași peste tot**, adică exact forma unui automat celular.
2. **Generalizează în afara distribuției de antrenare:** alte densități, dimensiuni de 16 ori mai mari, configurații structurate pe care nu le-a văzut.
3. **E corect pe toate intrările posibile** (512 / 512), deci rezultatul nu depinde de alegerea seturilor de test.
4. **Deduce cazuri nevăzute:** antrenat pe ~125 de vecinătăți, le rezolvă corect pe toate 512.
5. **610 parametri** pentru 200 × 1024 = 204 800 de exemple de celule. Rețeaua e prea mică pentru a memora, deci e obligată să generalizeze. Prin contrast, MLP-ul are 5,2 milioane.

### Limite (spuse deschis)
- Game of Life e determinist, cu o regulă locală exactă, deci 100% e posibil. Pe un automat stocastic (`forest_fire_stochastic`) acuratețea maximă ar fi mai mică, iar evaluarea s-ar face pe probabilități.
- Pe date foarte puține (o grilă sub 12×12, sau unele grile 12×12 / 16×16), antrenarea poate eșua. E fenomenul descris de Springer & Kenyon; de aceea modelul final e ales din 5 antrenări, după validare.
- CNN-ul are, prin construcție, „câmp vizual” 3×3, cât vecinătatea Moore. Pentru o regulă cu vecinătate mai mare, ar trebui mai multe straturi 3×3.

## 6. Cum se rulează
```bash
cd cellab/backend
uv sync                                 # instalează și PyTorch (grupul "ml")
uv run cellab dataset game_of_life      # setul de date -> datasets/game_of_life.npz
uv run cellab learn game_of_life        # antrenare + evaluare (~70 s)
uv run cellab learn game_of_life --quick    # verificare rapidă (câteva secunde)
uv run cellab predict game_of_life --seed 777               # demonstrația
uv run cellab predict game_of_life --seed 777 --boards 100  # ... plus 100 de grile verificate
```
Rezultatele: `backend/results/learn/game_of_life/` (`report.md`, `report.json` cu toate cifrele și istoricul antrenării, `cnn.pt` = ponderile rețelei).

## 7. Demonstrația: `cellab predict`
Rețeaua salvată (`cnn.pt`) primește o grilă **nouă**, generată din seed-ul ales (oricare, diferit de cel al setului de date), și prezice singură generațiile următoare, din **propriile predicții**. Alături se afișează simulatorul; o celulă greșită ar apărea ca `X`.

| Opțiune | Implicit | Ce face |
|---|---|---|
| `--seed` | ales aleator și afișat | grila de pornire |
| `--rows`, `--cols` | 12, 30 | dimensiunea grilei afișate |
| `--density` | 0,35 | proporția de celule vii |
| `--generations` | 50 | câte generații prezice rețeaua |
| `--show` | 3 | câte generații se afișează (plus ultima); celelalte sunt verificate, iar numărul lor de celule greșite apare pe linia `... generațiile 4-49: verificate, dar neafișate` |
| `--boards` | 1 | în plus, verifică atâtea grile noi, de 10–120 × 10–120 și densitate 5–90% |

Exemplu (`--seed 777 --boards 50`): toate cele 50 de generații ale grilei afișate sunt identice cu simulatorul; la cele 50 de grile suplimentare, **0 celule greșite din 10 840 050**.

## Fișiere
- `backend/src/cellab/dataset.py`: construirea, salvarea și încărcarea setului de date;
- `backend/src/cellab/learn.py`: modelele, antrenarea, metricile, testele de generalizare, raportul;
- `backend/datasets/game_of_life.npz`: setul de date folosit (cerut la predare: „the sets used for training”);
- `backend/tests/test_dataset.py`, `test_learn.py`: perechile sunt corecte, seed-ul reproduce setul, experimentul scurt atinge 512 / 512.

Sistemul final nu apelează niciun asistent AI: rețeaua e antrenată local, cu PyTorch.
