---
name: commit
description: Indexe, vérifie et crée un commit propre selon les conventions git du projet (Conventional Commits par défaut). À utiliser quand l'utilisateur tape /commit ou demande de commiter des changements.
disable-model-invocation: true
argument-hint: "[indication ou message facultatif]"
---

# /commit : des commits propres, vérifiés et conformes aux conventions

## Étape 1 : examiner l'état et les conventions

1. Lancer `git status -sb`, `git diff --stat` et `git log -n 10 --oneline`.
2. Lire `CLAUDE.md` (et `CLAUDE.local.md` s'il existe) pour les règles git du projet : format des messages, langue, types et portées autorisés, politique de branches.
3. Si le projet ne définit aucune convention, suivre **Conventional Commits 1.0.0** (`https://www.conventionalcommits.org/fr/v1.0.0/`) :
   - en-tête `<type>[portée facultative][!]: <description>`, à l'impératif, 72 caractères au plus, sans point final ;
   - types : `feat` (nouvelle fonctionnalité), `fix` (correction), `build`, `chore`, `ci`, `docs`, `perf`, `refactor`, `revert`, `style`, `test` ;
   - changement incompatible : `!` avant les deux-points (`feat(api)!: supprimer la v1`) ou pied de page `BREAKING CHANGE: <explication>` ;
   - corps facultatif après une ligne vide (expliquer le *pourquoi*, pas le *quoi*) ; pieds de page facultatifs (`Refs: #123`).

## Étape 2 : sécurité et périmètre

- **Ne jamais indexer de secrets ni d'artefacts locaux** : `.env*` (sauf `.env.example`, `.env.template`, `.env.sample`), `*.pem`, `*.key`, `credentials*`, `*.bak`, `.claude/passation.md`.
- **Regarder les fichiers non suivis** : indexer ceux qui appartiennent au changement, signaler les autres.
- **Un changement logique par commit** : si l'arbre de travail mêle des changements sans rapport, les répartir en plusieurs commits.
- **Contrôles ciblés, pas la vérification complète** : lancer les tests des fichiers modifiés (la commande de test ciblé du `CLAUDE.md`, s'il y en a une) et le linter sur ces fichiers seulement. Ignorer pour de simples modifications de documentation ou de commentaires. La commande « vérifier » complète se lance avant de pousser ou d'ouvrir une demande de fusion.

## Étape 3 : indexer et commiter

1. Proposer les fichiers à indexer et le message du commit (en tenant compte de `$ARGUMENTS` s'il est donné).
2. Indexer explicitement (`git add <chemins>`), puis lancer `git commit -m "<message>"`.
3. Ne jamais lancer `git push` sans demande explicite de l'utilisateur.
4. Ne jamais amender ni réécrire un commit déjà poussé : faire un nouveau commit.
