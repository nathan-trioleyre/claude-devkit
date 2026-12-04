---
stack: python
sources:
  - https://docs.astral.sh/uv/
  - https://docs.astral.sh/ruff/
  - https://mypy.readthedocs.io/en/stable/config_file.html
  - https://docs.pytest.org/
  - https://peps.python.org/pep-0008/
  - https://docs.astral.sh/uv/concepts/projects/layout/
  - https://docs.astral.sh/ruff/formatter/
  - https://docs.pytest.org/en/stable/explanation/goodpractices.html
  - https://docs.python.org/3/tutorial/controlflow.html
  - https://docs.python.org/3/howto/logging.html
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Gestionnaire de paquets et environnement virtuel : `uv` (`pyproject.toml` + `uv.lock`, `uv sync`, `uv add`)
- Linter et formateur : `ruff` (`ruff check`, `ruff format`) avec le preset `presets/ruff.toml.template`
- Vérification des types : `mypy` en mode strict (`presets/mypy.ini.template`)
- Tests : `pytest` (`uv run pytest`)

## Pratiques
- [jugement] Ne jamais faire `pip install` dans l'interpréteur global ; ajouter une dépendance avec `uv add` plutôt qu'en éditant les versions à la main, et commiter `uv.lock`.
- [outil] Imports triés : règle `I` de ruff (`ruff check --select I --fix`) (presets/ruff.toml.template).
- [outil] Fonctions publiques typées (PEP 484) : `strict = True` de mypy (presets/mypy.ini.template).
- [outil] Pas d'argument par défaut mutable (utiliser `None` puis créer l'objet dans la fonction) : règle `B006` de ruff (presets/ruff.toml.template).
- [outil] Pas de `except:` nu (utiliser `except Exception:`) : règle `E722` de ruff (presets/ruff.toml.template).
- [jugement] Tests dans `tests/`, un comportement par test, des fixtures plutôt que du code d'initialisation.
- [jugement] `logging` pour les événements à suivre ; `print()` seulement pour la sortie normale d'un CLI.
- [jugement] Ne pas mélanger black, isort ou flake8 avec ruff, sauf si le projet les utilise déjà.
