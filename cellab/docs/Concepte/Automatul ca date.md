---
tags: [cellab, concept, decizie]
---
# Automatul ca date

## Decizia
Un automat **nu se programează**, ci **se descrie** într-un fișier JSON din `backend/automata/`. Codul e general: citește descrierea și o execută.

```json
{
  "kind": "rule",
  "name": "Brian's Brain",
  "states": ["OFF", "FIRING", "DYING"],
  "neighborhood": "moore",
  "boundary": "wrap",
  "rules": [
    { "from": "FIRING", "to": "DYING" },
    { "from": "DYING",  "to": "OFF" },
    { "from": "OFF",    "to": "FIRING", "when": [{ "count": "FIRING", "op": "eq", "value": 2 }] }
  ]
}
```

Nicăieri în cod nu apar „Game of Life” sau „Brian's Brain”.

## De ce
1. **Fără hardcodare.** Un automat nou din aceeași categorie înseamnă un fișier nou, nu cod nou. Testul `test_automat_nou_doar_din_json` rulează Crystal Growth, descris doar ca date.
2. **Așa cere enunțul.** Utilizatorul descrie automatul, iar sistemul îl validează. O descriere în JSON poate fi validată ([[Validare]]), pe când o bucată de cod Python nu.
3. **Un singur loc unde e definit formatul**: [[spec.py]].

## Cum se citește o regulă
```json
{ "from": "OFF", "to": "FIRING", "when": [{ "count": "FIRING", "op": "eq", "value": 2 }] }
```
> „O celulă **OFF** devine **FIRING** dacă numărul vecinilor **FIRING** este **egal cu 2**.”

- `when` poate conține mai multe condiții, care trebuie îndeplinite **toate**;
- o regulă fără `when` se aplică oricărei celule în starea `from` (FIRING → DYING, mereu);
- regulile se verifică **în ordine**, iar **prima** potrivită se aplică;
- dacă nicio regulă nu se potrivește, celula **rămâne** cum era. De aceea Game of Life nu are nevoie de o regulă „supraviețuiește cu 2 sau 3 vecini”.

## Alternative respinse
- **O clasă Python pentru fiecare automat** (`class GameOfLife`). Ar fi exact hardcodarea pe care vrem s-o evităm: fiecare automat nou ar cere cod nou.
- **Reguli ca text liber** (`"ALIVE if neighbors == 3"`). Ar cere un parser încă de acum. Structura JSON se validează direct.
- **Un singur format pentru toate cele 15 exemple.** Ar trebui să descrie în același timp numărare de vecini, tabele, numere și agenți, deci ar deveni un limbaj de programare. Vezi [[Clasificarea automatelor]].
