---
name: actualiser-pratiques
description: Met à jour, crée ou intègre une fiche de pratiques du kit en relisant les sources officielles de la stack (nouvelle version, outil déprécié, commande modifiée, nouvelle recommandation). À lancer quand une fiche est ancienne, pour une stack sans fiche, ou pour intégrer une fiche écrite dans un autre projet.
disable-model-invocation: true
argument-hint: "[stack | all | chemin d'une fiche ou de docs/lecons-pour-le-kit.md]"
---

# /actualiser-pratiques : garder la bibliothèque de pratiques à jour

La bibliothèque est dans `pratiques/` : une fiche par stack (`pratiques/<stack>/pratiques.md`), des fiches de version (`versions/<majeure>.md`) et des fiches générales (`pratiques/general/`). Une fiche est une **recherche payée une fois** et réutilisée par tous les projets : elle doit être sourcée et exacte.

## Règles

- Jamais de fiche sans source ni sans l'accord de l'utilisateur. Ne garder que les constats confirmés par une source officielle ; sans confirmation fiable, ne rien changer.
- Ne rien écrire dans le dossier du plugin installé : voir la règle d'écriture ci-dessous.

### Règle d'écriture dans le kit

La session est dans le dépôt du kit si le dossier courant contient `.claude-plugin/plugin.json` avec `"name": "claude-devkit"`. Si oui, écrire dans le kit (une fiche de `pratiques/`, le modèle de `skills/configurer-projet/modeles/` ou le guide de `docs/guide/`), puis montrer le diff et laisser l'utilisateur relire et commiter. Sinon, écrire `docs/fiche-pratiques-<stack>.md` dans le projet (ou `docs/lecons-pour-le-kit.md` pour une leçon qui n'est pas une fiche), sans rien écrire dans le dossier du plugin, et dire d'ouvrir le dépôt du kit et de lancer `/actualiser-pratiques <chemin du fichier>` pour l'intégrer.

## Étape 1 : choisir la cible

`$ARGUMENTS` peut être un nom de stack, `all`, ou le chemin d'une fiche venue d'un autre projet. S'il est vide, lister les fiches avec leur `derniere_verification` et demander laquelle traiter. Avec `all`, traiter d'abord les fiches de plus de 90 jours, puis demander pour les autres.

## Étape 2 : relire les sources

Pour chaque fiche ciblée :

1. Lire la fiche, ses fichiers `versions/*.md` et ses presets : dans le dépôt du kit, ils sont dans `pratiques/` ; ailleurs, dans `${CLAUDE_SKILL_DIR}/../../pratiques/`, en lecture seule.
2. Ouvrir chaque URL de `sources` et faire au moins une recherche ciblée sur les nouveautés : nouvelle version majeure, outil déprécié ou remplacé, commande ou option modifiée, nouvelle recommandation officielle.
3. Comparer avec la fiche.

**Fiche venue d'un autre projet** (`docs/fiche-pratiques-<stack>.md`) : rouvrir ses sources pour vérifier chaque affirmation, contrôler le format, puis fusionner avec la fiche existante de la stack, ou créer la fiche si elle n'existe pas.

**Leçons venues d'un autre projet** (`docs/lecons-pour-le-kit.md`, écrit par `/apprendre`) : pour chaque leçon, vérifier ses sources, proposer sa destination (fiche de pratiques, modèle de `CLAUDE.md` ou guide) et l'écrire dans le kit après accord.

**Stack sans fiche** : chercher dans la documentation officielle, puis écrire la fiche au format ci-dessous.

## Étape 3 : proposer, jamais imposer

Présenter les changements ligne par ligne : **ajouté, modifié ou supprimé**, la raison en une phrase, et la source (URL). S'il n'y a rien à changer, le dire : la seule mise à jour est alors la date de vérification. L'utilisateur peut n'accepter qu'une partie.

## Étape 4 : écrire

Après accord, appliquer la règle d'écriture, mettre `derniere_verification` à la date du jour, ajouter les nouvelles sources, puis, dans le dépôt du kit, lancer `python outils/verifier.py` et corriger ce qu'il signale.

## Format d'une fiche

```markdown
---
stack: angular
sources:
  - https://angular.dev/style-guide
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Gestionnaire de paquets : `npm` (`npm ci`)

## Pratiques
- [outil] Pas de `any` : règle `@typescript-eslint/no-explicit-any` (presets/eslint.config.mjs.template).
- [jugement] Pas de logique dans les templates : état dérivé dans `computed` ou des pipes.
```

- **Choix par défaut** : 3 à 5 puces, les décisions d'outillage pour un projet vide.
- **Pratiques** : 20 puces au plus, concrètes et vérifiables. `[outil]` quand un linter peut la vérifier (citer la règle et le preset), `[jugement]` quand il faut lire le code.
- `versions/<majeure>.md` : frontmatter `stack`, `version`, `sources`, `derniere_verification`, sans section « Choix par défaut », 8 puces au plus, seulement ce qui change pour cette version.
- `pratiques/general/<thème>.md` : frontmatter `theme` au lieu de `stack`, sans section « Choix par défaut ».
- Les presets d'outils vivent dans `pratiques/<stack>/presets/` avec le suffixe `.template`.
