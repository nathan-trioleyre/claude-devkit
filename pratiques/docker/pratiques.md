---
stack: docker
sources:
  - https://docs.docker.com/build/building/best-practices/
  - https://docs.docker.com/compose/compose-file/
  - https://github.com/hadolint/hadolint
  - https://docs.docker.com/build/building/secrets/
  - https://docs.docker.com/build/cache/optimize/
  - https://docs.docker.com/compose/how-tos/use-secrets/
  - https://docs.docker.com/reference/cli/docker/compose/config/
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Lint des Dockerfile : `hadolint` (`presets/.hadolint.yaml.template`)
- Validation de Compose : `docker compose config --quiet`
- Build : `docker build .` ; développement : `docker compose up --build`

## Pratiques
- [jugement] Builds multi-étapes pour garder l'image finale petite et sans chaîne de compilation.
- [jugement] Épingler les images de base à un tag de version précis ou à un digest (les tags sont mutables) et tenir les épingles à jour (par exemple avec Dependabot) pour ne pas rater de correctif de sécurité.
- [jugement] Maintenir un `.dockerignore` (motifs façon `.gitignore`) pour garder hors du contexte les fichiers inutiles au build.
- [outil] Conteneur non root : `USER` explicite, avec UID/GID explicites et sans `sudo`, quand le service n'a pas besoin de privilèges ; règle `DL3002` (presets/.hadolint.yaml.template).
- [jugement] Ordonner les couches de la moins changeante à la plus changeante : copier les manifestes et le lockfile, installer les dépendances, puis copier le code source.
- [jugement] Jamais de secrets via `ENV` ou `ARG` (ils persistent dans les couches de l'image) ; utiliser les montages de secrets au build (`RUN --mount=type=secret`) et les `secrets` de Compose plutôt que des variables d'environnement en clair.
- [outil] Valider les changements Compose avec `docker compose config --quiet` avant de commiter (il valide seulement et n'affiche rien).
- [outil] Linter les Dockerfile avec `hadolint Dockerfile` ; toute violation fait échouer le code de sortie sauf si `--failure-threshold` est relevé (presets/.hadolint.yaml.template).
