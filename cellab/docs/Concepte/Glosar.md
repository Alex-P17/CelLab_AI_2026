---
tags: [cellab, glosar]
---
# Glosar

**Automat celular**: o lume din celule așezate pe o grilă. Fiecare celulă are o stare, care se schimbă de la o generație la alta după reguli ce depind de celula însăși și de vecinii ei.

**Automat general**: o familie de automate care se calculează la fel și diferă doar prin date (stări, vecini, reguli). La noi: *reguli locale* și *tabel 1D*. Vezi [[Clasificarea automatelor]].

**Celulă**: un element al grilei; la noi, un număr într-o matrice NumPy ([[grid.py]]).

**Stare**: valoarea unei celule; indicele ei în lista `states` (0 = prima stare).

**Generație**: starea întregii grile la un moment dat. Generația 0 e starea inițială.

**Vecinătate**: celulele care contează pentru o celulă. **Moore** = 8, **von Neumann** = 4. Vezi [[Vecinatati si margini]].

**Margine (boundary)**: ce e în afara grilei. **wrap** = marginea opusă (tor), **fixed** = prima stare.

**Tor**: forma unei gogoși. Pe o grilă `wrap`, ieși prin dreapta și intri prin stânga.

**Discret**: cu valori separate, numărabile (0/1, OFF/FIRING/DYING). Opusul: **continuu** (orice număr real). Automatele `rule`, `table` și `agents` sunt discrete; câmpurile numerice (`field`) pot fi continue (Diffusion).

**Determinist**: aceeași stare duce **mereu** la aceeași stare următoare (Game of Life, Rule 30, Sandpile, Langton's Ant).

**Stocastic**: regulile conțin întâmplare (de exemplu, „un copac ia foc cu probabilitatea q”): `"probability"` la reguli și acțiuni, mișcările „la întâmplare” ale agenților. Cu același seed, rezultatul e același.

**Agent**: o entitate care se mută pe grilă și are atribute proprii (direcție, energie, viteză). Vezi [[agents.py]].

**Câmp numeric**: o grilă în care fiecare celulă conține un număr, iar valoarea nouă se calculează cu o formulă. Vezi [[formula.py]].

**Formulă**: o expresie ca `(x + N + S + E + W) / 5`, scrisă în JSON și verificată la încărcare. Vezi [[formula.py]].

**Seed**: numărul de pornire al generatorului de numere aleatoare. Același seed produce aceeași grilă aleatoare.

**Actualizare sincronă**: toate celulele se schimbă simultan, pe baza generației curente. Vezi [[Actualizare sincrona]].

**Rule 30 / Rule 184**: automate 1D numite după tabelul lor citit în binar (00011110 = 30). Vezi [[Clasificarea automatelor]].

**Experiment**: o rulare a unui automat, cu parametri (stare inițială, număr de generații…). Vezi [[experiment.py]].

**Validare**: verificarea datelor înainte de folosire. Vezi [[Validare]].

**JSON**: format text pentru date structurate.

**NumPy**: bibliotecă Python pentru calcul rapid cu matrici.

**Pydantic**: bibliotecă Python pentru definirea și validarea datelor.

**uv**: unealtă care instalează Python, creează mediul virtual și instalează pachetele cu versiuni exacte.

**venv (mediu virtual)**: folderul `.venv` cu un Python și pachete doar pentru acest proiect.
