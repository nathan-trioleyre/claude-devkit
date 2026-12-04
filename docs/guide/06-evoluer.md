# 6. Faire évoluer le harnais

Un harnais parfait écrit d'avance n'existe pas. Anthropic recommande de partir d'une base minimale et d'ajouter une instruction ou une brique quand un échec observé le justifie. Ce chapitre donne la méthode.

## La boucle

1. **Observer une erreur réelle** : Claude refait la même faute, annonce « terminé » à tort, ou demande dix fois la même permission.
2. **Choisir la bonne brique** avec le tableau du chapitre 3 (fait, règle ciblée, skill, hook, `deny`…).
3. **Ajouter la plus petite chose** qui corrige l'erreur.
4. **Vérifier** : refaire la situation et constater que l'erreur a disparu.
5. **Nettoyer** : retirer ce qui ne sert plus.

## Symptôme, remède

| Symptôme | Remède |
|---|---|
| Claude refait la même erreur | une ligne dans `CLAUDE.md` ; si elle est ignorée malgré tout, un hook |
| Il ignore une ligne même en majuscules | la ligne est trop noyée ou doit être un hook ou une règle `deny` |
| Il dit « terminé » alors que ça casse | une commande « vérifier » dans `CLAUDE.md`, puis un hook `Stop` si elle est rapide |
| Il recopie le mauvais modèle du code existant | une règle `.claude/rules/` ciblée par `paths:` (voir `/audit-pratiques`) |
| Trop de demandes de permission | des `allow` précis ; `/fewer-permission-prompts` en propose à partir de tes sessions |
| Le contexte se remplit | `/clear` entre les tâches, un sous-agent pour le travail bruyant, `/compact` avec un sujet |
| Le résultat est bon mais cher | `/effort` plus bas, un modèle léger pour les sous-agents de lecture |
| La même leçon revient dans plusieurs projets | `/claude-devkit:apprendre` pour la remonter dans le kit |

## Où noter une leçon

Dans `## Leçons` du `CLAUDE.md`, au format `- [AAAA-MM-JJ] Règle — Cause`. La cause compte : sans elle, on ne sait plus quand la règle devient inutile.

## L'entretien

- **Relire `CLAUDE.md` régulièrement** et couper : `/doctor prompt-audit` repère les instructions périmées ou contradictoires.
- **Supprimer les règles ciblées** de `.claude/rules/` une fois le code remis à niveau.
- **Rafraîchir les fiches de pratiques** (`/claude-devkit:actualiser-pratiques`) : un audit signale une fiche de plus de 90 jours.
- **Garder la liste des `allow` courte** et relire `/permissions` de temps en temps.
- **Regarder le coût** : chaque ligne chargée à chaque session se paie à chaque session.

## Les pièges classiques

| Piège | Pourquoi c'est un piège |
|---|---|
| Écrire d'avance toutes les règles possibles | elles coûtent à chaque session et la plupart ne servent jamais |
| Copier les pratiques génériques du langage dans `CLAUDE.md` | Claude les connaît, le linter les impose |
| Multiplier agents, skills et hooks « au cas où » | chaque brique a un coût de contexte et d'entretien |
| Régler une règle critique par une consigne | seule la machine garantit |

## Sources

- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- https://www.anthropic.com/engineering/building-effective-agents
- https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- https://code.claude.com/docs/en/best-practices
- https://code.claude.com/docs/en/memory
