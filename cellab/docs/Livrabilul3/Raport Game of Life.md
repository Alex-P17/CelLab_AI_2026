---
tags: [cellab, livrabil3, raport]
---
> [!info] Raport generat automat de `uv run cellab learn game_of_life` (copie din `backend/results/learn/game_of_life/report.md`). Explicațiile: [[Livrabilul 3 - Reteaua neuronala]].

# Rețeaua neuronală pe game_of_life

Sarcina: din generația t, prezice generația t + 1. `cell` = celule corecte, `changed` = corecte dintre cele care își schimbă starea, `board` = grile corecte în întregime.

## Rezultate (seturile `test_*` nu au fost văzute la antrenare)

| Set | Ce verifică | Model | cell | changed | board |
|---|---|---|---|---|---|
| `train` | antrenare: 200 de grile 32×32, densitate 10-60% | copy | 65.23% | 0.00% | 0.00% |
| `train` | antrenare: 200 de grile 32×32, densitate 10-60% | mlp | 100.00% | 100.00% | 100.00% |
| `train` | antrenare: 200 de grile 32×32, densitate 10-60% | cnn | 100.00% | 100.00% | 100.00% |
| `test_same` | aceeași distribuție ca la antrenare | copy | 66.64% | 0.00% | 0.00% |
| `test_same` | aceeași distribuție ca la antrenare | mlp | 71.52% | 61.14% | 0.00% |
| `test_same` | aceeași distribuție ca la antrenare | cnn | 100.00% | 100.00% | 100.00% |
| `test_sparse` | densitate 3-8% (sub intervalul de antrenare) | copy | 94.17% | 0.00% | 0.00% |
| `test_sparse` | densitate 3-8% (sub intervalul de antrenare) | mlp | 98.86% | 87.14% | 8.33% |
| `test_sparse` | densitate 3-8% (sub intervalul de antrenare) | cnn | 100.00% | 100.00% | 100.00% |
| `test_dense` | densitate 70-90% (peste intervalul de antrenare) | copy | 20.53% | 0.00% | 0.00% |
| `test_dense` | densitate 70-90% (peste intervalul de antrenare) | mlp | 97.70% | 98.75% | 0.00% |
| `test_dense` | densitate 70-90% (peste intervalul de antrenare) | cnn | 100.00% | 100.00% | 100.00% |
| `test_large` | grile 128×128 (16 ori mai mari) | copy | 64.95% | 0.00% | 0.00% |
| `test_large` | grile 128×128 (16 ori mai mari) | cnn | 100.00% | 100.00% | 100.00% |
| `test_evolved` | configurații mature: grile aleatoare evoluate 30-80 de generații | copy | 90.56% | 0.00% | 0.33% |
| `test_evolved` | configurații mature: grile aleatoare evoluate 30-80 de generații | mlp | 88.30% | 50.46% | 0.00% |
| `test_evolved` | configurații mature: grile aleatoare evoluate 30-80 de generații | cnn | 100.00% | 100.00% | 100.00% |

## Toate vecinătățile posibile
CNN-ul dă starea corectă pentru **512 din 512** vecinătăți 3×3 (din 512 posibile).

## Simulare lungă cu propriile predicții
20 grile noi 64×64, 100 generații: **20 din 20** identice cu simulatorul la fiecare pas.

## Cât de sigur învață CNN-ul (inițializări diferite)

| seed | val_loss | test_same board | secunde |
|---|---|---|---|
| 0 | 0.001063 | 100.00% | 4.8 |
| 1 | 0.001109 | 100.00% | 3.6 |
| 2 (ales) | 0.000010 | 100.00% | 3.9 |
| 3 | 0.000029 | 100.00% | 4.0 |
| 4 | 0.001125 | 100.00% | 3.6 |

## Curba de învățare: CNN antrenat pe o singură grilă

`văzute` = câte vecinătăți diferite conținea grila de antrenare; `corecte` = pentru câte dintre toate vecinătățile posibile răspunde corect.

| grilă | seed | vecinătăți văzute | vecinătăți corecte | test_same cell | board |
|---|---|---|---|---|---|
| 4×4 | 0 | 16 | 372 / 512 | 74.77% | 0.00% |
| 4×4 | 1 | 16 | 376 / 512 | 74.79% | 0.00% |
| 4×4 | 2 | 16 | 197 / 512 | 52.74% | 0.00% |
| 6×6 | 0 | 34 | 366 / 512 | 54.62% | 0.00% |
| 6×6 | 1 | 36 | 398 / 512 | 54.55% | 0.00% |
| 6×6 | 2 | 35 | 354 / 512 | 75.21% | 0.00% |
| 8×8 | 0 | 59 | 460 / 512 | 57.40% | 0.00% |
| 8×8 | 1 | 61 | 442 / 512 | 58.27% | 0.00% |
| 8×8 | 2 | 61 | 460 / 512 | 91.58% | 0.00% |
| 12×12 | 0 | 125 | 475 / 512 | 84.44% | 0.00% |
| 12×12 | 1 | 124 | 512 / 512 | 100.00% | 100.00% |
| 12×12 | 2 | 130 | 512 / 512 | 100.00% | 100.00% |
| 16×16 | 0 | 197 | 484 / 512 | 85.71% | 0.00% |
| 16×16 | 1 | 194 | 512 / 512 | 100.00% | 100.00% |
| 16×16 | 2 | 205 | 512 / 512 | 100.00% | 100.00% |
| 32×32 | 0 | 416 | 512 / 512 | 100.00% | 100.00% |
| 32×32 | 1 | 413 | 512 / 512 | 100.00% | 100.00% |
| 32×32 | 2 | 441 | 512 / 512 | 100.00% | 100.00% |

Parametri: CNN 610, MLP 5246976.
