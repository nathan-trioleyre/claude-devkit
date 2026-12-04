---
name: audit-pratiques
description: Audite les pratiques du projet par rapport aux bonnes pratiques officielles de sa stack et aux principes généraux (SOLID, base de données, sécurité, tests, API), puis produit un rapport d'écarts priorisé, avec preuves. À utiliser pour remettre d'aplomb un projet ancien ou hétérogène, ou quand on demande d'auditer les pratiques, la qualité du code ou la dette technique.
---

# /audit-pratiques : mesurer l'écart aux bonnes pratiques

Tu compares le code du projet aux fiches de pratiques du kit, tu rends un rapport priorisé, puis tu aides à ranger chaque correction au bon endroit. **Tu ne corriges rien dans le code pendant l'audit.**

## Principes

- Pas de preuve, pas d'écart : chaque écart cite `fichier:ligne` et un nombre d'occurrences.
- N'invente aucune pratique : seules celles des fiches comptent. Une observation hors fiche va dans « Autres observations », sans gravité.
- Le rapport est écrit sans demander ; toute modification du projet (linter, règles) demande l'accord de l'utilisateur.

## Étape 1 : identifier et charger les fiches

1. Repérer toutes les stacks et leur version majeure dans les manifestes. Pour chaque stack, lire `${CLAUDE_SKILL_DIR}/../../pratiques/<stack>/pratiques.md`, puis la fiche de version de la majeure exacte (`versions/<majeure>.md`) et chaque fiche de version de majeure inférieure dont le texte dit « et après » : elles restent valables pour les versions suivantes (un projet Next.js 16 charge `16.md` et `15.md`, un projet Angular 22 charge `22.md` et `21.md`).
2. Une fiche dont `derniere_verification` a plus de 90 jours est **ancienne** : le signaler et proposer `/actualiser-pratiques`, puis continuer.
3. Choisir parmi `${CLAUDE_SKILL_DIR}/../../pratiques/general/*.md` les fiches pertinentes, en disant lesquelles et pourquoi : `securite` et `tests` toujours ; `solid` pour du code structuré en classes ou modules ; `base-de-donnees` si le projet accède à une base ; `api` s'il expose ou consomme une API HTTP.
4. **Stack sans fiche** : chercher les bonnes pratiques dans la documentation officielle (WebSearch, WebFetch) pour ce projet, écrire une fiche au format du kit (frontmatter `stack`, `sources`, `derniere_verification`, section « Choix par défaut (projet neuf) » de 3 à 5 puces, section « Pratiques » de 20 puces au plus étiquetées `[outil]` ou `[jugement]`, sources officielles uniquement), la montrer, puis l'enregistrer après accord selon la règle ci-dessous.

### Règle d'écriture dans le kit

La session est dans le dépôt du kit si le dossier courant contient `.claude-plugin/plugin.json` avec `"name": "claude-devkit"`. Si oui, écrire dans le kit (une fiche de `pratiques/`, le modèle de `skills/configurer-projet/modeles/` ou le guide de `docs/guide/`), puis montrer le diff et laisser l'utilisateur relire et commiter. Sinon, écrire `docs/fiche-pratiques-<stack>.md` dans le projet (ou `docs/lecons-pour-le-kit.md` pour une leçon qui n'est pas une fiche), sans rien écrire dans le dossier du plugin, et dire d'ouvrir le dépôt du kit et de lancer `/actualiser-pratiques <chemin du fichier>` pour l'intégrer.

## Étape 2 : comparer le code aux pratiques

Pour chaque pratique des fiches chargées :

- **`[outil]`** : regarder si la règle du linter ou du preset est active dans la configuration du projet, puis si le code la respecte. Lancer le linter du projet seulement s'il existe et si sa commande est déjà autorisée ; sinon chercher dans le code.
- **`[jugement]`** : chercher les contre-exemples (Grep), puis lire un échantillon représentatif de fichiers. Ne lis pas tout le dépôt.
- Sur un gros dépôt, déléguer la recherche des occurrences à un sous-agent d'exploration en lecture seule, et dire que l'audit porte sur un échantillon.

Noter pour chaque écart : les preuves (`fichier:ligne`), le nombre d'occurrences, la source (l'URL de la fiche), l'effort de correction (S, M ou L) et la gravité :

| Gravité | Sens |
|---|---|
| Critique | risque de sécurité, de perte de données ou bug probable (SQL construit par concaténation, transaction manquante…) |
| Important | dette qui s'aggrave ou freine la maintenance |
| Mineur | convention ou confort |

## Étape 3 : écrire le rapport

Créer `docs/audit-pratiques-AAAA-MM-JJ.md` dans le projet (créer `docs/` si besoin) :

```markdown
# Audit des pratiques : <projet>, AAAA-MM-JJ

Stacks : <stack> <version>. Fiches utilisées : <liste>. Portée : <tout le dépôt | échantillon de N fichiers>.

## Critique
| Pratique | Écart | Preuves | Effort | Source |
|---|---|---|---|---|

## Important
(même tableau)

## Mineur
(même tableau)

## Pratiques respectées
<liste courte>

## Fiches anciennes ou manquantes
<liste>

## Autres observations
<liste, sans gravité>
```

Présenter ensuite un résumé : le nombre d'écarts par gravité et les trois plus urgents.

## Étape 4 : ranger chaque pratique au bon endroit

Propose, avec accord pour chaque modification :

- **`[outil]` en écart** : activer la règle dans la configuration du linter (preset de `${CLAUDE_SKILL_DIR}/../../pratiques/<stack>/presets/`), ce qui la fait vérifier sans coût par la machine.
- **`[jugement]` que le code contredit** : l'écrire dans `.claude/rules/<stack>.md`, avec un `paths:` ciblé, pour que Claude ne recopie pas le mauvais modèle présent dans le code. La règle reste jusqu'à la remise à niveau, puis se supprime. Une ligne par pratique, avec la bonne forme à suivre :
  ```markdown
  ---
  paths:
    - "src/**/*.py"
  ---
  - Ne pas imiter les arguments par défaut mutables déjà présents : utiliser `None` et créer l'objet dans la fonction.
  ```
- **Pratique déjà respectée** : rien. Claude la voit dans le code.

**Projet multi-stack** : un fichier de règles par stack, avec des `paths:` qui ne se chevauchent pas (par exemple `src/app/**` pour Angular et `api/**` pour C#). Quand deux fiches visent les mêmes fichiers (un framework et `typescript`, par exemple Angular et TypeScript), écris un seul fichier de règles, au nom du framework, qui reprend les deux. Les pratiques `[jugement]` des fiches générales (`securite`, `base-de-donnees`…) vont dans `.claude/rules/general.md`, avec des `paths:` limités aux fichiers concernés.

## Étape 5 : la suite

Proposer d'enchaîner avec `superpowers:writing-plans` pour planifier la correction à partir du rapport, écarts critiques d'abord. Les corrections se font ensuite par petits changements testés, et un éventuel reformatage global dans un commit à part.
