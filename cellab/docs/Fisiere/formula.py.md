---
tags: [cellab, fisier]
fisier: backend/src/cellab/formula.py
---
# formula.py

**Rol:** un **limbaj mic de formule**, folosit de câmpurile numerice (`"formula"`) și de agenți (`"if"`, `"value"`, `"steps"`).

```
(x + N + S + E + W) / 5                                         difuzie
x - 4 * (x >= 4) + (N >= 4) + (S >= 4) + (E >= 4) + (W >= 4)    sandpile
min(speed + 1, 5)                                               trafic
count(A) < 0.4 * occupied()                                     Schelling
```

## Ce se poate scrie
| Construcție | Exemple |
|---|---|
| numere, nume de variabile | `4`, `0.4`, `x`, `energy` |
| aritmetică | `+ - * / // % **` |
| comparații (dau **1 / 0**) | `== != < <= > >=`, înlănțuite: `1 < x < 3` |
| logică | `and`, `or`, `not` |
| alegere | `10 if x > 1 else 20` |
| funcții matematice | `min`, `max`, `abs`, `floor`, `ceil`, `round` |
| funcții date de automat | la agenți: `count(FOX)`, `occupied()`, `gap()`, `on(WHITE)` |

Orice altceva e respins la încărcare, cu mesaj: `formula 'x + y': nume necunoscut 'y' (permise: E, N, ...)`.

## Cum funcționează
1. `ast.parse(text, mode="eval")` transformă textul în arbore (sintaxa expresiilor Python);
2. `Formula._build` parcurge arborele și, pentru fiecare nod **permis**, construiește o funcție mică (`lambda env: ...`). Un nod nepermis (atribut `x.__class__`, listă, `lambda`, șir de caractere, funcție necunoscută) oprește totul cu `FormulaError`;
3. `formula.evaluate({"x": grilă, "N": grilă, ...})` apelează funcțiile. Valorile pot fi **numere** (agenți) sau **matrici NumPy** (câmpuri: toate celulele deodată).

`compile_formula` (cu `lru_cache`) analizează fiecare formulă o singură dată, deși e evaluată de mii de ori.

## Decizii
- **Nu folosim `eval`.** O descriere de automat vine de la utilizator (și, la Livrabilul 4, dintr-un text în limbaj natural). `eval` ar rula orice cod. Aici se poate evalua doar ce e în lista de construcții permise, iar numele sunt verificate la încărcare.
- **Sintaxa Python, nu o sintaxă inventată.** E cunoscută, `ast` o citește corect (precedența operatorilor, paranteze) și nu trebuie scris un parser.
- **Comparațiile dau 1 / 0.** Așa se scrie natural „primește un grăunte pentru fiecare vecin care se prăbușește”: `(N >= 4) + (S >= 4) + ...`. (În NumPy, `True + True` ar da `True`, nu 2; de aceea `as_number` transformă rezultatul în întregi.)
- **Împărțirea la zero nu oprește simularea**: dă infinit, iar `count(A) / occupied() < 0.4` e pur și simplu fals.

Teste: `test_formula.py` ([[Teste]]).
