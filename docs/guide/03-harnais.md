# 3. Le harnais : quand utiliser quoi

Claude Code offre plusieurs briques. Les confondre est la première source de bricolage. Ce chapitre dit laquelle choisir.

## Le tableau de décision

| Brique | Pour quoi faire | Garanti ? | Exemple |
|---|---|---|---|
| `CLAUDE.md` | des faits toujours utiles | non | « les tests se lancent avec `uv run pytest` » |
| Règle `.claude/rules/` avec `paths:` | des faits utiles seulement dans certains dossiers | non | « dans `api/`, valider les entrées » |
| **Skill** | une procédure ou une référence chargée à la demande | non | `/commit`, `/audit-pratiques` |
| **Sous-agent** | un travail bruyant dans un contexte isolé, ou un regard neuf | non | explorer le dépôt, relire un diff |
| **Hook** | une action qui doit toujours se produire | oui | formater après chaque modification |
| **Règle `deny`** | une action qui ne doit jamais se produire | oui (voir limites, chapitre 4) | lire `.env` |
| **MCP** | relier un outil ou une source externe | selon le serveur | base de données en lecture seule |
| **Plugin** | emballer et distribuer tout ce qui précède | — | ce kit |

## Les questions à se poser, dans l'ordre

1. **Une règle sans exception ?** Un hook ou une règle `deny`, jamais une ligne de `CLAUDE.md`.
2. **Un fait que Claude ne trouve pas dans le code et dont il a toujours besoin ?** `CLAUDE.md`.
3. **Un fait utile seulement à un endroit ?** Une règle avec `paths:`.
4. **Une procédure que tu recolles sans cesse (une checklist, un processus) ?** Un skill.
5. **Un travail qui noie la conversation (résultats de recherche, journaux) ?** Un sous-agent.
6. **Une intégration avec un outil externe ?** Un serveur MCP, ou simplement une commande en ligne comme `gh` (elle ne coûte rien en contexte).
7. **À partager entre projets ou avec d'autres personnes ?** Un plugin.

## Les skills

Un skill est un dossier avec un `SKILL.md`. Son nom et sa description sont toujours en contexte ; le corps ne se charge que lorsqu'il sert. C'est la « divulgation progressive » : beaucoup de savoir disponible, peu de contexte consommé.

- Garde `SKILL.md` sous 500 lignes et mets le cas d'usage au début de la description (elle est tronquée à 1 536 caractères).
- `disable-model-invocation: true` réserve le skill à l'utilisateur : à utiliser pour les actions qui ont des effets (commit, déploiement).
- Les scripts d'un skill s'exécutent sans être chargés en contexte : c'est la fiabilité du code pour les étapes qui ne doivent pas varier.
- Les anciennes « commandes » (`.claude/commands/`) ont été fusionnées dans les skills : pour du nouveau, écris un skill.

## Les sous-agents

Un sous-agent tourne dans sa propre fenêtre de contexte, avec ses outils et ses permissions. Il ne voit pas l'historique de la conversation : ce qu'il doit savoir va dans le message de délégation.

- À utiliser pour une tâche qui inonderait la conversation, pas pour « économiser du contexte » à tout prix.
- Choisis son `model` et ses `tools` : un modèle léger pour lire et résumer, une liste d'outils réduite à `Read, Grep, Glob` pour un relecteur.
- Ils consomment des tokens : trois en parallèle coûtent trois fois plus.

## Les plugins

Un plugin regroupe skills, agents, hooks et serveurs MCP en une unité installable. Ils fonctionnent aussi seuls : n'en fais un que pour partager ou versionner. Chaque plugin activé ajoute les descriptions de ses skills au contexte de chaque tour, et tourne avec tes droits : relis avant d'installer.

## Pourquoi ce kit ne pose pas de hook venant du plugin

Les hooks et permissions du projet vivent dans le `.claude/settings.json` du projet. Ainsi le projet fonctionne chez quelqu'un qui n'a pas le plugin, et chaque projet a ses propres commandes.

## Sources

- https://code.claude.com/docs/en/best-practices
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/plugins
- https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- https://www.anthropic.com/engineering/writing-tools-for-agents
