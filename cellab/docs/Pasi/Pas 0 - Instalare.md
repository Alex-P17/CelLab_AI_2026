---
tags: [cellab, pas]
---
# Pas 0: Instalare

| Unealtă | Rol |
|---|---|
| **Git** | versiuni, GitHub |
| **uv** | instalează Python, creează mediul virtual, instalează pachetele |
| **VS Code** + extensiile *Python* și *Ruff* | editor |

```bash
cd cellab/backend
uv python install 3.13     # o singură dată
uv sync                    # creează .venv, instalează pachetele din uv.lock
uv run pytest              # 74 passed
```

## De ce uv
Face cât trei unelte: instalează Python, creează mediul virtual (`.venv`) și instalează pachetele. Fișierul **`uv.lock`** fixează versiunea exactă a fiecărui pachet, deci toată echipa (și profesoara) rulează cu aceleași versiuni.

Unde se instalează fiecare:
- **uv**: pentru utilizatorul curent, fără drepturi de administrator;
- **Python 3.13**: tot în folderul utilizatorului, fără să afecteze alt Python existent;
- **pachetele proiectului**: doar în `backend/.venv`.

## De ce un mediu virtual
`.venv` conține un Python și pachete **doar pentru acest proiect**:
- nu intră în conflict cu alte proiecte;
- nu depinde de pachete instalate întâmplător pe calculator;
- se reface ușor: ștergi `.venv` și rulezi `uv sync`.

`.venv` nu se pune pe GitHub (e în `.gitignore`), fiecare îl creează local.

## De ce Python 3.13
Toată echipa trebuie să fie pe aceeași versiune. [[pyproject.toml]] cere `>=3.12,<3.14`.

## VS Code
`Ctrl+Shift+P` → *Python: Select Interpreter* → `backend/.venv`. Altfel, editorul subliniază cu roșu importurile, deși programul funcționează.

Următorul: [[Pas 1 - Formatul automatului]]
