---
tags: [cellab, fisier]
fisier: backend/pyproject.toml
---
# pyproject.toml

Fișierul standard de configurare al unui proiect Python. **Numele trebuie să fie exact acesta**: uv, pytest și Ruff îl caută după nume.

| Secțiune | Conținut | Rol |
|---|---|---|
| `[project]` | nume, versiune, `requires-python = ">=3.12,<3.14"`, `numpy`, `pydantic` | ce are nevoie aplicația ca să ruleze |
| `[project.scripts]` | `cellab = "cellab.cli:main"` | creează comanda `cellab` (`uv run cellab run glider`) |
| `[dependency-groups] dev` | `pytest`, `ruff` | doar pentru dezvoltare |
| `[dependency-groups] ml` | `torch` | rețeaua neuronală (Livrabilul 3); simulatorul nu are nevoie de ea |
| `[tool.uv] default-groups` | `dev`, `ml` | `uv sync` le instalează pe amândouă, ca toată echipa să poată rula totul |
| `[build-system]` | `hatchling` | instalează `src/cellab` ca pachet, ca să funcționeze `from cellab.spec import …` |
| `[tool.pytest.ini_options]` | `testpaths`, `pythonpath` | `pytest` găsește singur testele și codul |
| `[tool.ruff]` | linii de maxim 100 de caractere | stil unitar în echipă |

## Decizii
- **Un singur fișier de configurare**, în loc de `requirements.txt` + `setup.py` + `pytest.ini` + alte fișiere separate.
- **Doar 2 dependențe pentru simulator**: NumPy (calcul pe grile) și Pydantic (validare). PyTorch e separat, în grupul `ml`, pentru că doar [[Livrabilul 3 - Reteaua neuronala]] îl folosește.
- **Versiunile exacte sunt în `uv.lock`**, generat automat. Nu se editează de mână.

O bibliotecă nouă se adaugă cu `uv add <nume>`, care actualizează singur ambele fișiere.
