---
name: configurer-projet
description: Configure Claude Code pour le projet courant, neuf ou existant, quelle que soit sa stack : lit le code, interviewe l'utilisateur, écrit un CLAUDE.md court et le contexte métier, pose les permissions et les hooks de base, propose le linter de la stack. À lancer en arrivant sur un projet, ou pour refaire sa configuration.
disable-model-invocation: true
argument-hint: "[chemin du projet]"
---

# /configurer-projet : préparer Claude Code pour ce projet

Tu configures le projet courant, ou celui dont le chemin est donné dans `$ARGUMENTS`. Le résultat doit être court, exact et utile à chaque session.

## Règles

- Rien n'est écrit sans un aperçu et l'accord de l'utilisateur.
- Ne rien inventer : un sujet sans réponse reste vide. Aucun secret dans les fichiers écrits ni dans les réponses de l'interview.
- Jamais d'écrasement : un fichier déjà présent se fusionne (étape 5).
- Les hooks et permissions vont dans le `.claude/settings.json` **du projet** (versionné). Aucun hook ne référence `${CLAUDE_PLUGIN_ROOT}` ni un script du plugin : le projet doit fonctionner chez quelqu'un qui n'a pas le plugin.
- Le `CLAUDE.md` généré reste sous 60 lignes. Il ne contient ni pratiques génériques (Claude les connaît, le linter les impose, `/audit-pratiques` les vérifie) ni description d'architecture que le code montre.
- Ne présente jamais une règle `deny` ou un hook comme une frontière de sécurité : un `sh -c` ou un chemin absolu les contourne.

## Étape 1 : lire le projet (lecture seule)

1. Lire la racine, les manifestes (`pyproject.toml`, `package.json`, `*.csproj`, `go.mod`, `Cargo.toml`, `composer.json`, `pom.xml`…), la CI (`.github/workflows`, `.gitlab-ci.yml`), le README et le `Makefile` s'il existe.
2. Lister **toutes** les stacks (un monorepo en a plusieurs) et leur version majeure, lue dans le manifeste.
3. Noter les **vraies commandes** : installer, lancer, tester, linter, formater, construire, et la commande unique « vérifier » (lint, types, tests). Elles priment sur toute valeur par défaut.
4. Inventorier l'existant : `CLAUDE.md`, `.claude/` (settings, hooks, agents, règles), linter et formateur configurés, `.editorconfig`, hooks git, gestionnaire de paquets (lockfile).
5. Pour chaque stack, lire la fiche `${CLAUDE_SKILL_DIR}/../../pratiques/<stack>/pratiques.md`. Elle ne sert ici qu'à deux choses : la section « Choix par défaut (projet neuf) », si le projet est vide ou n'a pas encore d'outillage, et le preset de linter. Ne recopie pas ses pratiques dans `CLAUDE.md`. Une stack sans fiche : le dire, continuer avec les commandes lues dans le projet, et proposer `/audit-pratiques` à la fin.

## Étape 2 : interview

Au plus **4 questions**, une à la fois. Chacune est pré-remplie avec ce que tu as lu ; l'utilisateur confirme, corrige ou saute. Ne pose aucune question dont le code donne la réponse.

Sujets possibles : le but du projet et ses utilisateurs ; les règles métier à ne jamais enfreindre ; les contraintes (données sensibles, intégrations, déploiement) ; le vocabulaire que Claude pourrait mal comprendre. Une bibliothèque n'a pas de question de déploiement ; un domaine réglementé (santé, finance, données personnelles) appelle une question de conformité.

## Étape 3 : préparer et écrire (après aperçu et accord)

Montre d'abord la liste des fichiers avec leur contenu, puis écris-les seulement après accord.

1. **`CLAUDE.md`**, à partir de `${CLAUDE_SKILL_DIR}/modeles/CLAUDE.md.template` : le nom et la description du projet, la ligne `@.claude/context/projet.md`, les commandes réelles, les pièges observés, les règles non négociables, les décisions invisibles dans le code. Retire les commentaires du modèle et les sections vides sauf `## Leçons`.
2. **`.claude/context/projet.md`** : le contexte métier de l'interview (but, utilisateurs, vocabulaire, règles, contraintes), environ 40 lignes au plus.
3. **`.claude/settings.json`**, à partir de `${CLAUDE_SKILL_DIR}/modeles/settings.json` :
   - garder les règles `deny` sur les secrets, les poussées forcées et `reset --hard` ;
   - ajouter dans `allow` les commandes précises du projet (`Bash(uv run pytest*)`), jamais `Bash(*)` ni une commande qui exécute du code arbitraire (`python *`, `bash *`, `npx *`, `curl *`), ni de suppression ;
   - ajouter les hooks ci-dessous.
4. **Projet vide** : appliquer la section « Choix par défaut » de la fiche de la stack (gestionnaire de paquets, linter, formateur, tests) et le dire à l'utilisateur.

### Hooks proposés

Chaque hook doit fonctionner dans les environnements de l'équipe (Linux, macOS, WSL, Git Bash, Windows natif). On vise zéro script quand une commande simple suffit ; dès qu'un hook utilise une logique conditionnelle ou doit tourner à la fois sous Windows natif et POSIX, place un petit script portable dans `.claude/hooks/` écrit dans le runtime déjà présent sur le projet (`python`, `node`, etc.) qui lit `CLAUDE_PROJECT_DIR` depuis l'environnement du processus (sans dépendre du shell). Relancer `/configurer-projet` propose sa mise à jour.

Un hook s'exécute dans le répertoire courant, qui change si Claude entre dans un sous-dossier : chaque commande doit partir de `CLAUDE_PROJECT_DIR` :
- **Environnement POSIX (Linux, macOS, WSL, Git Bash)** : syntaxe POSIX avec `cd "$CLAUDE_PROJECT_DIR" && ...` (exemples ci-dessous).
- **Windows natif (`cmd.exe` / PowerShell) ou équipe mixte Windows + POSIX** : éviter les constructions POSIX (`{ ...; }`, `test -f`, `|| true`, `$VAR`). Utiliser un script `.claude/hooks/` dans le runtime du projet (`node .claude/hooks/...` ou `python .claude/hooks/...`) ou, pour une commande simple mono-plateforme, `cd /d "%CLAUDE_PROJECT_DIR%" && ...` (`cmd.exe`) / `Set-Location $env:CLAUDE_PROJECT_DIR; ...` (PowerShell).

- **Formatage**, `PostToolUse` avec le matcher `Edit|Write` : uniquement la commande de formatage du projet (`uv run ruff format .`, `npx prettier --write .`…). Si le formateur est lent sur tout le projet (par exemple `dotnet format`), ne pose pas ce hook : le formatage reste dans la commande « vérifier ».
  ```json
  "PostToolUse": [{"matcher": "Edit|Write", "hooks": [{"type": "command", "command": "cd \"$CLAUDE_PROJECT_DIR\" && uv run ruff format .", "timeout": 30}]}]
  ```
- **Vérification en fin de tour**, `Stop` : **proposé, désactivé par défaut**. Un échec renvoie Claude au travail, ce qui coûte des tokens : à n'activer que si la commande est rapide. Claude Code cesse de bloquer après huit refus consécutifs. Le détail de l'échec part sur stderr, que Claude reçoit ; la ligne écrite sur stdout évite qu'un échec dont le message contient « No such file » soit pris pour un script introuvable et ne bloque plus.
  ```json
  "Stop": [{"hooks": [{"type": "command", "command": "cd \"$CLAUDE_PROJECT_DIR\" && { <vérifier> 1>&2 || { echo 'Vérification échouée : voir le détail ci-dessus.'; exit 2; }; }", "timeout": 120}]}]
  ```
- **Note de passation**, `SessionStart` : optionnel, pour les utilisateurs de `/passation`. La commande signale la note seulement si elle existe :
  ```json
  "SessionStart": [{"hooks": [{"type": "command", "command": "test -f \"$CLAUDE_PROJECT_DIR/.claude/passation.md\" && echo 'Note de passation disponible : .claude/passation.md' || true"}]}]
  ```

## Étape 4 : linter, formateur et options

1. Si le projet n'a **aucun** linter ni formateur : proposer le preset de la stack, `${CLAUDE_SKILL_DIR}/../../pratiques/<stack>/presets/`. On le copie sans le suffixe `.template` (`ruff.toml.template` donne `ruff.toml`) à l'emplacement habituel, après l'avoir adapté aux dossiers et à la version du projet. Lister ensuite les paquets à installer avec la commande du gestionnaire (`uv add --dev ruff mypy`) et attendre l'accord avant d'installer.
2. Un outil équivalent déjà configuré (black au lieu de ruff, par exemple) n'est pas remplacé : le noter dans `## Décisions` du `CLAUDE.md`, et ne proposer le preset que si rien n'est configuré.
3. **Options**, chacune avec accord :
   - `.editorconfig` si absent : copier `${CLAUDE_SKILL_DIR}/modeles/.editorconfig` ;
   - hook git pre-commit (contrôles rapides et `gitleaks` s'il est installé), seulement s'il n'existe aucun gestionnaire de hooks git (`.husky/`, `.pre-commit-config.yaml`, `lefthook.yml`, `.githooks/`), si `git config core.hooksPath` n'est pas déjà défini et si `.git/hooks/` ne contient aucun hook réel (autre qu'un fichier `*.sample`) : copier `${CLAUDE_SKILL_DIR}/modeles/pre-commit` dans `.githooks/pre-commit`, le rendre exécutable (`chmod +x` et `git update-index --chmod=+x .githooks/pre-commit` pour que le bit exécutable soit conservé depuis Windows), puis lancer `git config core.hooksPath .githooks`.

## Étape 5 : projet qui a déjà une configuration

Un fichier existant n'est jamais écrasé.

- **`CLAUDE.md`** : comparer section par section avec le modèle (seulement dans le modèle, seulement chez l'utilisateur, différent). Poser les questions de conflit une à la fois, puis proposer une fusion qui conserve le contenu existant. Supprimer du contenu seulement si l'utilisateur le demande.
- **`.claude/settings.json`** : fusion additive des listes `allow`, `deny` et `hooks`. Sauvegarder l'ancien fichier en `settings.json.bak` avant de modifier, et ne retirer aucune règle existante.
- **`.claude/context/projet.md`** : même méthode que `CLAUDE.md`.

## Étape 6 : conclure

1. Résumer ce qui a été créé ou modifié (prêt à commiter), et les sections encore vides.
2. Rappeler de **redémarrer la session** pour charger les hooks, et de vérifier avec `/hooks`.
3. Proposer `/audit-pratiques` si le code est ancien ou hétérogène, ou si une stack n'a pas de fiche.
4. Rappeler que les règles `deny` et les hooks sont un filet, pas une frontière de sécurité : pour une vraie isolation, travailler dans WSL2 ou un conteneur de développement (la sandbox de Claude Code ne fonctionne pas sous Windows natif).
