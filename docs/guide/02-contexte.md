# 2. Le contexte

Le contexte, c'est ce que Claude sait de ton projet au début de chaque session. Il se construit avec `CLAUDE.md`, des règles ciblées, la mémoire et les skills.

## CLAUDE.md : quoi mettre, quoi laisser

Avant d'écrire une ligne, deux questions : Claude pourrait-il le trouver en lisant le code ? Irait-il vraiment chercher ? Si les deux réponses sont oui, la ligne est inutile.

| À mettre | À laisser |
|---|---|
| les commandes de test, de types, de lint, et la commande « vérifier » | ce que le code ou la configuration montrent déjà |
| les endroits du code qui trompent | les descriptions d'architecture que le code révèle |
| les décisions qu'on ne voit pas dans le code | les pratiques générales du langage (le linter les impose) |
| les corrections que tu répètes | les consignes en majuscules : une règle qui compte va dans un hook |

Garde le fichier court : la documentation vise moins de 200 lignes, ce kit moins de 60. Quelques commandes utiles :

| Commande | Usage |
|---|---|
| `/init` | génère un fichier de départ |
| `/context` | vérifie ce qui est réellement chargé |
| `/doctor` | suggère des coupes ; `/doctor prompt-audit` signale les instructions périmées ou contradictoires |

## Où vivent les fichiers

| Portée | Emplacement | Partagé ? |
|---|---|---|
| Organisation | politique gérée (dossier système) | oui, imposé |
| Utilisateur | `~/.claude/CLAUDE.md` | non, tous tes projets |
| Projet | `./CLAUDE.md` ou `./.claude/CLAUDE.md` | oui, versionné |
| Local | `./CLAUDE.local.md`, ignoré par git | non, ce projet seulement |

Les fichiers sont **concaténés**, pas remplacés. Ceux des dossiers parents se chargent au lancement ; ceux des sous-dossiers, quand Claude touche ce dossier. Les commentaires HTML de bloc sont retirés avant l'injection : tu peux t'en servir pour des notes qui ne coûtent rien. Un dépôt qui a un `AGENTS.md` et pas de `CLAUDE.md` est lu aussi ; un `CLAUDE.md` contenant `@AGENTS.md` partage un seul fichier.

## Importer et découper

- **`@chemin/du/fichier`** dans `CLAUDE.md` importe un fichier (chemin relatif au fichier qui importe, quatre niveaux au plus). C'est pratique pour organiser, mais un import **ne réduit pas** le coût : le contenu est chargé quand même. Ce kit l'utilise pour `@.claude/context/projet.md`.
- **`.claude/rules/*.md`** : des règles chargées dès le lancement, ou seulement quand Claude lit un fichier qui correspond au motif `paths:` du frontmatter. C'est ce qu'écrit `/audit-pratiques` quand le code contredit une bonne pratique :
  ```markdown
  ---
  paths:
    - "src/api/**/*.ts"
  ---
  - Valider les entrées de chaque endpoint avant toute logique.
  ```

## La mémoire automatique

Claude peut noter lui-même ce qu'il apprend (tes préférences, tes corrections, le contexte qu'il ne déduit pas du code).

| | `CLAUDE.md` | Mémoire automatique |
|---|---|---|
| Écrite par | toi | Claude |
| Contenu | règles, conventions, architecture | préférences, corrections, contexte |
| Emplacement | dans le projet | `~/.claude/projects/<projet>/memory/` |
| Chargement | en entier à chaque session | les 200 premières lignes ou 25 Ko de `MEMORY.md` |

Elle est partagée entre les worktrees d'un même dépôt, n'est pas chargée dans les sous-agents, et `/memory` permet de la consulter ou de la désactiver.

## Aucune garantie

`CLAUDE.md` et la mémoire ne sont pas une configuration imposée. Pour qu'une règle soit appliquée à coup sûr, passe au chapitre 3 (hooks et règles `deny`).

## Sources

- https://code.claude.com/docs/en/memory
- https://code.claude.com/docs/en/best-practices
- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
