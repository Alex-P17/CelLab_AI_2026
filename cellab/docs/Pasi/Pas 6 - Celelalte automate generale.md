---
tags: [cellab, pas]
---
# Pas 6: Celelalte automate generale

**Scopul:** toate cele **15 automate din enunț** să funcționeze în sistem, nu doar cele 2–3 cerute minim de L6. Proiectul final cere ca sistemul să răspundă la întrebări „for each known automata”, deci fiecare trebuie să poată fi descris și simulat.

## Ce am făcut
1. **Reguli locale extinse** ([[spec.py]], [[engines.py]]), încă doar JSON:
   - numărare pe un grup de stări (`"count": ["I1", "I2", "I3"]`): Epidemic;
   - comparație cu altă stare (`"value": "A"`): Voter;
   - `probability` și `per_neighbor`: Forest Fire și Epidemic stocastice;
   - stările pot avea simboluri proprii (`"symbols": "AB"`), ca grilele să arate ca în enunț.
2. **Limbaj de formule** sigur ([[formula.py]]): `(x + N + S + E + W) / 5`.
3. **Câmpuri numerice** (`"kind": "field"`): Sandpile, Diffusion.
4. **Agenți** (`"kind": "agents"`, [[agents.py]]): Langton's Ant, Traffic cu viteze, Predator–Prey, Schelling, Falling Sand, Ecosystem, cu un vocabular de 7 acțiuni.
5. **[[world.py]]**: un singur loc care știe cum arată lumea fiecărui automat (text, afișare, salvare), ca experimentul, salvarea și terminalul să nu se schimbe pentru fiecare automat general.
6. **Numere aleatoare reproductibile**: simularea ține un singur generator, pornit din `seed`, iar starea lui se salvează. O simulare stocastică reluată după salvare continuă identic (`test_reluare_identica_pentru_orice_automat`).
7. 10 automate noi și 16 experimente noi, toate din enunț ([[Automate JSON]], [[Experimente JSON]]); testele au crescut de la 74 la 200 ([[Teste]]).

## Decizii
- **Totul rămâne date.** Am refuzat varianta „câte o clasă Python pentru fiecare automat”: un automat nou ar fi cerut cod, iar Livrabilul 4 (descriere în limbaj natural) trebuie să producă un *JSON*, nu cod.
- **Formule, dar fără `eval`.** Formulele vin de la utilizator; sunt verificate nod cu nod și nu pot rula cod arbitrar.
- **Contor „după N pași” = stări** (I1 → I2 → I3 → R), nu un mecanism nou.
- **Agenții percep lumea de la începutul generației, dar acționează pe rând.** Doi agenți nu ajung în aceeași celulă, iar traficul cu viteze e echivalent cu modelul clasic (un test îl compară cu Rule 184).
- **Nicio valoare care se schimbă singură** (ex. vârsta incrementată automat): o lume care nu se mai schimbă trebuie să poată fi recunoscută ca stabilă, pentru întrebările din enunț.

## Fișiere
[[formula.py]] · [[agents.py]] · [[world.py]] · [[spec.py]] · [[engines.py]] · `tests/test_formula.py`, `test_fields.py`, `test_agents.py` ([[Teste]])

Anterior: [[Pas 5 - Linia de comanda si testele]]
