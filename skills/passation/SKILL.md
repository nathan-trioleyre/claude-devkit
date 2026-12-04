---
name: passation
description: Écrit une courte note de passation dans .claude/passation.md avant /clear, /compact ou la fin d'une session, pour reprendre le travail proprement plus tard. À utiliser quand l'utilisateur tape /passation ou veut faire une pause.
disable-model-invocation: true
argument-hint: "[objectif ou prochaine étape facultatifs]"
---

# /passation : sauvegarder l'état de la session dans .claude/passation.md

1. Lancer `git status -sb` et `git branch --show-current`.
2. **Écraser** `.claude/passation.md` (créer `.claude/` si besoin) avec 40 lignes au plus :
   - `## Objectif` : à quoi sert ce travail (intégrer `$ARGUMENTS` s'il est donné) ;
   - `## Fait` : ce qui est terminé ;
   - `## En cours` : la tâche actuelle et son état exact ;
   - `## Prochaines étapes` : actions ordonnées et concrètes ;
   - `## Pièges` : blocages, vérifications en échec, contournements, décisions à retenir ;
   - `## Branche` : le nom de la branche et l'état des changements non commités.
3. Le fichier ne se commite jamais. Vérifier qu'il est ignoré par git (`git check-ignore .claude/passation.md`) ; sinon, avec l'accord de l'utilisateur, ajouter la ligne `.claude/passation.md` à `.git/info/exclude`.
4. Afficher la note et dire à l'utilisateur qu'il peut faire `/clear` sans risque. Si un piège est durable, suggérer `/claude-devkit:apprendre`.
5. Au démarrage de la session suivante, le hook `SessionStart` proposé par `/claude-devkit:configurer-projet` signale la note, s'il a été posé.
