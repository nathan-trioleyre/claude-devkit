# claude-devkit

Un plugin Claude Code qui prépare n'importe quel projet pour travailler avec Claude (Python, C#, Angular, TypeScript, Next.js, Docker, Rust, Java/Spring, Go, PHP, React/Vite, Vue, et toute autre stack), qui mesure l'écart d'un projet aux bonnes pratiques officielles de sa stack, et qui explique la méthode dans un guide en français.

## Ce qu'il fait

| Skill | Rôle |
|---|---|
| `/claude-devkit:configurer-projet` | lit le projet, pose quatre questions au plus, écrit un `CLAUDE.md` court et le contexte métier, pose les permissions et hooks de base, propose le linter de la stack |
| `/claude-devkit:audit-pratiques` | compare le projet à la bibliothèque de pratiques (stack, version, principes généraux) et écrit un rapport d'écarts priorisé, avec preuves |
| `/claude-devkit:actualiser-pratiques` | relit les sources officielles pour rafraîchir ou créer une fiche de pratiques |
| `/claude-devkit:apprendre` | remonte dans le kit une leçon durable apprise sur un projet |
| `/claude-devkit:commit` | un commit propre, vérifié, selon les conventions du projet |
| `/claude-devkit:passation` | une note d'état avant `/clear` ou la fin d'une session |

La **bibliothèque de pratiques** (`pratiques/`) garde les recherches faites une fois : une fiche par stack, des fiches par version majeure et des fiches générales (SOLID, base de données, sécurité, tests, API), toutes sourcées et datées. Plusieurs projets de la même stack s'en servent sans refaire la recherche.

Le kit ne remplace pas Superpowers : brainstorming, plans, TDD, exécution et relecture restent à ce plugin (voir le chapitre 5 du guide).

## Installer

Depuis GitHub, dans Claude Code :

```text
/plugin marketplace add nathan-trioleyre/claude-devkit
/plugin install claude-devkit@claude-devkit
```

En local, pour enrichir la bibliothèque : `/plugin marketplace add E:\Projects\claude-devkit`, puis la même commande d'installation. Ouvre alors ta session dans le dépôt du kit, car un plugin installé est une copie en lecture seule.

Ensuite, dans n'importe quel projet : `/claude-devkit:configurer-projet`.

## Le guide

Le dossier [docs/guide/](docs/guide/) explique comment préparer et faire évoluer un projet pour Claude Code, à partir de la documentation d'Anthropic :

1. [Principes](docs/guide/01-principes.md)
2. [Le contexte](docs/guide/02-contexte.md)
3. [Le harnais](docs/guide/03-harnais.md)
4. [La sécurité](docs/guide/04-securite.md)
5. [Travailler avec Superpowers](docs/guide/05-workflow.md)
6. [Faire évoluer le harnais](docs/guide/06-evoluer.md)
7. [Installer et utiliser le kit](docs/guide/07-installer.md)

## Enrichir la bibliothèque

Ouvre une session dans ce dépôt et lance `/claude-devkit:actualiser-pratiques <stack>` (ou le chemin d'une fiche écrite dans un autre projet). Aucune fiche n'entre sans source officielle ni sans ton accord. Avant de commiter : `python outils/verifier.py`.

## Conception

La conception et le plan de la refonte sont dans `docs/superpowers/` (specs et plans).
