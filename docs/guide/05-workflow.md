# 5. Travailler avec Superpowers : du plan à la livraison

Superpowers est un plugin tiers (il n'est pas d'Anthropic) que tu installes à part. Il fournit des skills qui encadrent un développement mené par Claude : réfléchir, planifier, tester d'abord, exécuter, relire, vérifier. Ce kit ne les refait pas : il prépare le projet, Superpowers conduit le travail.

## Le cycle

```
idée  →  brainstorming  →  conception validée
      →  writing-plans  →  plan d'exécution
      →  exécution (TDD)  →  relecture  →  vérification  →  finition
```

| Étape | Skill Superpowers | À quoi ça sert |
|---|---|---|
| Comprendre ce qu'on veut | `brainstorming` | poser les bonnes questions, comparer des approches, écrire une conception à valider |
| Découper | `writing-plans` | un plan de tâches précis, avec les tests attendus |
| Isoler le travail | `using-git-worktrees` | une copie de travail séparée pour ne pas mélanger les tâches |
| Exécuter | `executing-plans` ou `subagent-driven-development` | dans la session, ou un sous-agent par tâche avec relecture |
| Tester d'abord | `test-driven-development` | un test qui échoue, puis le code minimal qui le fait passer |
| Déboguer | `systematic-debugging` | chercher la cause avant de corriger |
| Relire | `requesting-code-review`, `receiving-code-review` | un regard neuf, puis traiter les retours avec rigueur |
| Conclure | `verification-before-completion`, `finishing-a-development-branch` | ne rien annoncer sans avoir lancé les vérifications ; choisir comment intégrer |

Quand l'utiliser : tout changement qui touche plus de trois fichiers ou dont le périmètre n'est pas clair. Pour une correction d'une ligne, demande-la directement.

## Pourquoi ce cycle

Les équipes d'Anthropic décrivent les mêmes habitudes : planifier d'abord (parfois en pseudo-code), laisser les tests guider le code, relire avant d'affiner, traiter Claude comme un partenaire de réflexion plutôt qu'un simple générateur de code. L'article sur les agents de longue durée y ajoute : une seule fonctionnalité à la fois, un journal de progression et des commits propres à chaque étape, des tests de bout en bout comme le ferait un utilisateur.

## Les outils de Claude Code qui s'y ajoutent

| Outil | Usage |
|---|---|
| Mode plan (`Shift+Tab`, ou `claude --permission-mode plan`) | Claude lit et propose, sans rien modifier avant ton accord |
| Sous-agents de recherche | « utilise un sous-agent pour enquêter sur… » garde les lectures hors de ta conversation |
| `/clear` | repartir d'un contexte propre entre deux tâches sans rapport |
| `/rewind` (ou `Esc` deux fois) | revenir en arrière sur le code et la conversation |
| `claude --worktree <nom>` | une copie de travail par tâche, pour les sessions parallèles |
| `claude --continue`, `--resume` | reprendre une session |
| `/passation` (ce kit) | écrire l'état du travail avant `/clear` |

## Les habitudes qui paient

- **Donne un contrôle vrai/faux.** Les skills de Superpowers s'appuient sur les tests ; la commande « vérifier » du `CLAUDE.md` fait la même chose pour tout le projet.
- **Demande des preuves**, pas des affirmations : « montre la sortie de la commande ».
- **Après deux corrections ratées**, fais `/clear` et écris un meilleur prompt plutôt qu'une troisième correction.
- **Fais relire par un regard neuf** : un sous-agent ou une session qui n'a pas écrit le code ; précise « ignore le style », sinon un relecteur trouve toujours quelque chose.
- **Un seul sujet par session.** Les sessions parallèles passent par des worktrees.
- **Garde l'humain aux points de contrôle** : validation de la conception, du plan, de la relecture finale. Pour des données sensibles, la relecture humaine de la sécurité n'est pas négociable.

## Sources

- https://claude.com/resources/articles/how-anthropic-teams-use-claude-code
- https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- https://code.claude.com/docs/en/common-workflows
- https://code.claude.com/docs/en/best-practices
