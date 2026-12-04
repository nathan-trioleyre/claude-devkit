# claude-devkit

Plugin Claude Code (`/claude-devkit:<skill>`) : configuration de projet, audit des bonnes pratiques, guide. Voir [README.md](README.md). Conception : `docs/superpowers/specs/2026-12-04-refonte-plugin-design.md`.

## Commandes
- Tests du vérificateur : `python -m unittest discover -s tests -v`
- Cohérence du dépôt (fiches, skills, manifestes, modèle de settings) : `python outils/verifier.py` (code 0 attendu avant chaque commit)

## Règles
- Tout est en français. Restent en anglais : `SKILL.md`, `settings.json`, les clés JSON et YAML, les noms d'événements de hook, le contenu des presets d'outils.
- Une fiche de pratiques (`pratiques/<stack>/pratiques.md`) a un frontmatter (`stack`, `sources`, `derniere_verification`), une section « Choix par défaut (projet neuf) » de 3 à 5 puces et une section « Pratiques » de 20 puces au plus, chacune étiquetée `[outil]` ou `[jugement]`. Détails dans la conception.
- Jamais de fiche sans source officielle ni sans l'accord de Nathan ; `derniere_verification` ne change qu'après une vraie relecture des sources.
- `SKILL.md` : moins de 500 lignes, cas d'usage au début de la description.
- Les hooks posés dans un projet ne dépendent jamais du plugin.
- Chaque publication incrémente `version` dans `.claude-plugin/plugin.json`.

## Git
- Commits `type(scope): description en français` (types en anglais : `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`), un changement logique par commit.
- Directement sur `main` (dépôt personnel), sans pousser sauf demande.
