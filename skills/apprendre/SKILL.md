---
name: apprendre
description: Remonte dans le kit les leçons durables apprises sur un projet (section « Leçons » du CLAUDE.md, corrections répétées) : fiche de pratiques, modèle de CLAUDE.md ou guide. À lancer quand une leçon servirait à d'autres projets, pas seulement à celui-ci.
disable-model-invocation: true
---

# /apprendre : faire profiter le kit de ce que ce projet a appris

Un projet accumule des leçons : des erreurs que Claude a répétées, des pièges découverts. Certaines ne valent que pour ce projet et y restent. D'autres valent pour tous les projets de la même stack : elles méritent d'entrer dans le kit.

## Règle d'écriture dans le kit

La session est dans le dépôt du kit si le dossier courant contient `.claude-plugin/plugin.json` avec `"name": "claude-devkit"`. Si oui, écrire dans le kit (une fiche de `pratiques/`, le modèle de `skills/configurer-projet/modeles/` ou le guide de `docs/guide/`), puis montrer le diff et laisser l'utilisateur relire et commiter. Sinon, écrire `docs/fiche-pratiques-<stack>.md` dans le projet (ou `docs/lecons-pour-le-kit.md` pour une leçon qui n'est pas une fiche), sans rien écrire dans le dossier du plugin, et dire d'ouvrir le dépôt du kit et de lancer `/actualiser-pratiques <chemin du fichier>` pour l'intégrer.

Pour une leçon qui ne relève pas d'une fiche, le texte proposé va dans `docs/lecons-pour-le-kit.md` du projet tant que la session n'est pas dans le dépôt du kit ; `/actualiser-pratiques docs/lecons-pour-le-kit.md` l'intègre ensuite depuis le dépôt du kit.

## Étape 1 : rassembler les leçons

Lire la section `## Leçons` du `CLAUDE.md` du projet (format `- [AAAA-MM-JJ] Règle — Cause`), et les corrections répétées que l'utilisateur cite.

## Étape 2 : trier

Pour chaque leçon, se demander : **servirait-elle dans un autre projet de la même stack ?** Si non, elle reste dans ce projet. Si oui, proposer sa destination avec le **texte exact** à écrire :

| Destination | Quand |
|---|---|
| `pratiques/<stack>/pratiques.md` (ou une fiche `general/`) | une pratique de la stack, étiquetée `[outil]` ou `[jugement]` |
| `skills/configurer-projet/modeles/CLAUDE.md.template` | le modèle de `CLAUDE.md` doit changer |
| `docs/guide/` | une pratique de travail avec Claude |

Une pratique sans source officielle n'entre pas dans une fiche : proposer `/actualiser-pratiques` pour la sourcer d'abord.

## Étape 3 : écrire

Après accord, appliquer la règle d'écriture, lancer `python outils/verifier.py` pour une fiche, et laisser l'utilisateur relire et commiter.
