# 7. Installer et utiliser le kit

## Installer le plugin

**Depuis GitHub** (toi, ta famille, un collègue). Dans Claude Code :

```text
/plugin marketplace add nathan-trioleyre/superdev-kit
/plugin install superdev-kit@superdev-kit
```

Si le dépôt est privé, chaque personne doit y avoir accès sur GitHub. Les mises à jour arrivent par le gestionnaire de plugins ; redémarre la session après une installation pour charger les skills.

**En local** (pour enrichir la bibliothèque de pratiques) : ajoute le dossier du dépôt comme marketplace.

```text
/plugin marketplace add E:\Projects\superdev-kit
/plugin install superdev-kit@superdev-kit
```

Après une modification, `/plugin marketplace update superdev-kit` recharge le plugin. Pour que `/superdev-kit:actualiser-pratiques` et `/superdev-kit:apprendre` écrivent dans la bibliothèque, ouvre ta session **dans le dépôt du kit** : un plugin installé est une copie en lecture seule.

## Les skills

Ils s'appellent `/superdev-kit:<nom>`.

| Skill | Quand |
|---|---|
| `configurer-projet` | en arrivant sur un projet, neuf ou existant |
| `audit-pratiques` | pour remettre d'aplomb un projet ancien ou hétérogène |
| `actualiser-pratiques` | pour rafraîchir une fiche, en créer une ou en intégrer une |
| `apprendre` | pour remonter dans le kit une leçon apprise sur un projet |
| `commit` | pour un commit propre selon les conventions du projet |
| `passation` | pour noter l'état du travail avant `/clear` |

## Démarrer un projet

1. Ouvre Claude Code dans le projet et lance `/superdev-kit:configurer-projet`. Réponds à l'interview (quatre questions au plus), relis l'aperçu, accepte ou corrige.
2. Redémarre la session pour charger les hooks, puis vérifie avec `/hooks`.
3. Si le code est ancien, lance `/superdev-kit:audit-pratiques` et lis le rapport.
4. Pour les changements, suis le cycle du chapitre 5.

## Retirer l'ancien kit d'un projet déjà configuré

L'ancienne version du kit (le moteur `apply.py`) a laissé des fichiers dans les projets. Le moteur reste dans l'historique git du dépôt (commit `773634c`, le dernier avant la refonte). Pour retirer proprement ses fichiers, récupère-le dans un dossier à part, puis lance son désinstalleur à blanc depuis le projet à nettoyer (adapte les chemins) :

```powershell
git -C E:\Projects\superdev-kit worktree add E:\Projects\superdev-kit-ancien 773634c
python E:\Projects\superdev-kit-ancien\skills\claude-devkit\scripts\apply.py uninstall --project . --dry-run
```

Relis ce qu'il propose de retirer, relance sans `--dry-run`, puis supprime le dossier avec `git worktree remove`. Il ne retire que les fichiers non modifiés ; pour le reste, ou si tu préfères tout faire à la main :

| À retirer | Remarque |
|---|---|
| `.claude/kit.json` | l'état de l'ancien moteur |
| `.claude/hooks/` | `run-hook.sh`, `guard.py`, `format.py`, `session-check.py`, `verify-stop.py` |
| les entrées de `hooks` de `.claude/settings.json` qui appellent `run-hook.sh` | garde tes autres règles et hooks |
| `.claude/agents/code-reviewer.md` | remplacé par `/code-review` et Superpowers |
| `.claude/skills/review`, `commit`, `handoff` | remplacés par les skills du plugin |
| `.claude/codemap.md` et `.claude/logs/` | produits par l'ancien moteur |

Garde `CLAUDE.md` et `.claude/context/` : relance ensuite `/superdev-kit:configurer-projet` pour les comparer au nouveau modèle. Les liens de l'ancien kit dans `~/.claude/skills/` (`claude-devkit`, `claude-devkit-learn`, `claude-devkit-refresh`) se suppriment sans toucher au dépôt ; sous Windows, ce sont des jonctions :

```powershell
cmd /c rmdir "$env:USERPROFILE\.claude\skills\claude-devkit"
```

## Contribuer à la bibliothèque

Dans le dépôt du kit : `python -m unittest discover -s tests -v` lance les tests du vérificateur, et `python outils/verifier.py` contrôle les fiches, les skills et les manifestes. Chaque fiche porte ses sources et sa date de vérification ; rien n'entre sans source.

## Sources

- https://code.claude.com/docs/en/plugins
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/settings
