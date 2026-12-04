# 1. Principes : contexte et harnais

Ce guide explique comment préparer un projet pour travailler avec Claude Code, puis comment faire évoluer cette préparation. Il s'appuie sur la documentation officielle d'Anthropic ; chaque chapitre cite ses sources.

## Deux mots à connaître

| Mot | Sens | Exemples |
|---|---|---|
| **Contexte** (*context engineering*) | Tout ce que Claude lit pour travailler : le bon contexte au bon moment | `CLAUDE.md`, règles, mémoire, skills, fichiers du projet |
| **Harnais** (*harness engineering*) | Tout ce qui entoure le modèle pour l'outiller et le contraindre | permissions, hooks, sous-agents, sandbox, MCP |

Ces termes ne sont pas des normes : Anthropic parle surtout de *context engineering*. La pratique d'ensemble (travailler avec des agents de façon rigoureuse et outillée) est parfois appelée *agentic engineering*, par opposition au « vibe coding », qui consiste à demander sans cadre.

## Principe 1 : ce qui est lu n'est pas ce qui est appliqué

| Lu par le modèle (aucune garantie) | Appliqué par la machine (garanti) |
|---|---|
| prompts, `CLAUDE.md`, skills, mémoire | hooks, règles `deny`, sandbox, réglages gérés |

Une consigne de `CLAUDE.md` peut être oubliée. Une règle qui doit tenir **sans exception** va dans un hook ou une règle `deny`. Signal d'alarme donné par Anthropic : si tu ajoutes « IMPORTANT » ou des majuscules à une ligne, c'est que cette ligne devrait devenir un hook.

## Principe 2 : commencer simple

Anthropic recommande de chercher la solution la plus simple et de n'ajouter de la complexité que lorsqu'elle améliore le résultat de façon démontrée. Pour un projet : un `CLAUDE.md` court, une commande « vérifier », quelques règles `deny`. Le reste s'ajoute quand une erreur réelle le justifie (chapitre 6).

## Principe 3 : le contexte est une ressource finie

Chaque ligne chargée à chaque session a un coût et dilue les autres. Le but est le plus petit ensemble d'informations utiles, pas le plus complet. Ce qui n'est utile que parfois se charge à la demande : règles ciblées par chemin, skills, sous-agents.

## Principe 4 : donner à Claude un contrôle vrai ou faux

Sans moyen de vérifier son travail, Claude peut dire « terminé » à tort. Une commande qui répond réussite ou échec (tests, types, lint) lui permet de boucler seul. Demande des preuves (la sortie d'une commande), pas seulement « tout passe ».

## Principe 5 : planifier avant de coder, et garder l'humain aux points de contrôle

Les équipes d'Anthropic décrivent le même schéma : planifier d'abord (parfois en pseudo-code), laisser les tests guider le code, relire avant d'affiner. Le chapitre 5 l'applique avec le plugin Superpowers.

## Les quatre leviers

La page « best practices » de Claude Code distingue quatre situations, chacune avec son remède :

| Situation | Remède | Dans ce kit |
|---|---|---|
| Claude a construit la mauvaise chose ou ignore un fait | lui dire ce qu'il ne voit pas | `CLAUDE.md`, `.claude/context/projet.md` |
| Claude dit « terminé » à tort | lui donner un contrôle vrai/faux | commande « vérifier », hook `Stop` |
| Quelque chose ne doit jamais (ou toujours) arriver | l'imposer | règles `deny`, hooks |
| Le résultat est juste mais trop lent ou trop cher | changer un réglage par défaut | effort, modèle des sous-agents |

## Ce que disent les études (et leurs limites)

- **Fichiers de contexte** : une étude sur quatre agents de code (arXiv 2602.11988) trouve que les fichiers générés par un modèle baissent légèrement le taux de réussite et que ceux écrits par un humain l'augmentent légèrement, sans effet significatif dans les deux cas ; le coût (étapes, tokens) monte toujours. Conclusion pratique : n'écris que ce que le code ne dit pas déjà.
- **Productivité** : un essai randomisé de METR (2025, 16 développeurs expérimentés, 246 tâches réelles) mesure 19 % de temps en plus avec l'IA, alors que les développeurs se croyaient 20 % plus rapides. L'impression de productivité ne remplace pas une mesure. L'étude porte sur les outils du début 2025.
- **Prudence** : ce sont de petits échantillons et des préprints pour la plupart. Les modèles évoluent plus vite que les études.

## Sources

- https://code.claude.com/docs/en/best-practices
- https://www.anthropic.com/engineering/building-effective-agents
- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- https://claude.com/resources/articles/how-anthropic-teams-use-claude-code
- https://arxiv.org/abs/2602.11988
- https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/
