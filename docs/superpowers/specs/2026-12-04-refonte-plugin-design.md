# Conception : refonte de claude-devkit en plugin français, avec audit des bonnes pratiques et guide

> **Renommage (2026-12-04)** : le projet s'appelle désormais `superdev-kit` (plugin, marketplace, dossier, préfixe `/superdev-kit:`). Dans ce document, lire `claude-devkit` comme `superdev-kit`, sauf pour les noms de l'ancien moteur.

Date : 2026-12-04
Statut : validé par Nathan

## Intention et pourquoi

claude-devkit devait permettre, en arrivant sur n'importe quel projet (Python, C#, Next.js, Angular…), de tout préparer pour Claude Code en une commande. En deux jours (64 commits), il est devenu un moteur d'environ 4 000 lignes de Python (`kitlib/`, `apply.py`), 12 profils de stack, un `guard.py` de 645 lignes qui réanalyse le shell, et des commandes `sync` / `doctor` / `uninstall` / hashes de hooks. Nathan ne sait plus ce qui est utile et quand utiliser quelle brique.

La documentation officielle d'Anthropic et ses articles d'ingénierie disent l'inverse de ce que le kit est devenu :
- commencer simple, n'ajouter une brique que quand un échec observé la justifie ;
- CLAUDE.md court : n'y mettre que ce que Claude ne trouverait pas en lisant le code ;
- ce qui est lu par le modèle (CLAUDE.md, skills) n'est jamais garanti ; ce qui doit toujours arriver va dans un hook, une règle `deny` ou la sandbox ;
- donner à Claude un contrôle qui répond vrai/faux (tests, `verify`) ;
- un plugin est la forme prévue pour « partager son setup et l'installer dans plusieurs projets ».

La refonte vise trois choses :
1. **Configurer** un projet pour Claude Code vite et proprement, quelle que soit la stack.
2. **Remettre d'aplomb** un projet qui suit de mauvaises pratiques, en le comparant aux bonnes pratiques officielles de sa stack et aux principes généraux (SOLID, transactions atomiques, sécurité…). La recherche de ces pratiques coûte cher ; elle est faite une fois et stockée dans le kit pour servir à tous les projets de la même stack.
3. **Apprendre** : un guide en français qui explique comment monter et faire évoluer le contexte et le harnais d'un projet, à partir de ce qu'Anthropic recommande.

Le kit passe entièrement en français.

## Objectifs

- Un plugin Claude Code `claude-devkit`, installable depuis une marketplace GitHub, en français.
- `/configurer-projet` : lit le projet, interviewe, écrit un CLAUDE.md court et le contexte métier, pose les permissions et hooks de base, propose le preset de linter de la stack.
- `/audit-pratiques` : compare le projet à la bibliothèque de pratiques de sa stack (et de sa version majeure) et aux pratiques générales, produit un rapport d'écarts priorisé, et range chaque correction au bon endroit (config du linter, règle ciblée, ou rien).
- Une **bibliothèque de pratiques partagée** dans le dépôt du kit, sourcée et datée, avec un skill pour la rafraîchir et l'enrichir.
- Un **guide** en français dans `docs/guide/`.
- Une réduction massive du code : il ne reste que des skills (Markdown), des fichiers de référence, des presets et un ou deux petits scripts de hook.

## Non-objectifs

- Pas de moteur de détection de stack ni de gabarits : Claude lit le projet (`package.json`, `*.csproj`, `pyproject.toml`, CI) et écrit lui-même.
- Pas de `sync`, `doctor`, `uninstall`, hashes de hooks ni `install.py` : les mises à jour passent par le gestionnaire de plugins.
- Pas de réimplémentation de Superpowers : brainstorming, plans, TDD, exécution par sous-agents, relecture et vérification restent à Superpowers. Le kit n'a plus de skill `/review` ni d'agent `code-reviewer` (doublons de Superpowers et du `/code-review` intégré).
- Pas de migration automatique des projets déjà configurés par l'ancien kit (dont InOCR) : le guide indique quoi retirer à la main.
- Pas d'analyseur de shell maison : `guard.py` disparaît.

## Anti-objectifs (échec même si « ça marche »)

- Un CLAUDE.md généré qui dépasse ~60 lignes ou recopie des pratiques génériques que Claude connaît déjà ou que le linter impose.
- Des pratiques chargées à chaque session alors que le projet les respecte déjà.
- Une fiche de pratiques non sourcée ou inventée ; une fiche enregistrée sans l'accord de Nathan.
- Un kit qui redevient un moteur : si une étape demande plus qu'un petit script, c'est que Claude doit la faire en lisant, pas du code.
- Présenter les règles `deny` ou les hooks comme une frontière de sécurité.

## Contraintes

- Fonctionne sous Windows, ainsi que macOS et Linux.
- Format plugin officiel : `.claude-plugin/plugin.json` et `.claude-plugin/marketplace.json` à la racine du dépôt, skills dans `skills/<nom>/SKILL.md`, appel `/claude-devkit:<skill>`.
- Un plugin installé est une copie en lecture seule remplacée à chaque mise à jour : on ne peut écrire dans la bibliothèque que depuis le dépôt du kit (chez Nathan, plugin chargé depuis son dossier local).
- Restent en anglais uniquement les noms imposés par Claude Code (`SKILL.md`, `settings.json`, clés JSON et YAML, noms d'événements de hook) et le contenu des presets d'outils (`ruff.toml`, `eslint.config.mjs`…).
- Les SKILL.md restent sous 500 lignes ; la description de chaque skill met le cas d'usage en premier (tronquée à 1 536 caractères).
- La refonte part du commit `773634c` (les modifications non commitées de l'ancien moteur ont été abandonnées : elles touchaient des fichiers supprimés par la refonte).

## Approches envisagées

1. **Plugin minimal, recherche partagée (retenue).** Le kit devient un plugin : des skills en Markdown, une bibliothèque de pratiques sourcée, des presets de linter, un guide. Claude lit le projet au lieu d'un moteur. On garde la seule chose chère et identique d'un projet à l'autre : la recherche des bonnes pratiques. Divise le code par dix et colle aux recommandations d'Anthropic.
2. **Élaguer sur place.** Garder `apply.py` et les profils, vider les `practices.md`, réduire `guard.py`. Moins de casse, mais la complexité de distribution (`sync`, `doctor`, hashes) reste. Écartée.
3. **Guide et dossier modèle, sans skill.** Copie manuelle dans chaque projet. Le plus simple, mais perd « j'arrive, j'initialise » et l'audit. Écartée.

Nathan a choisi l'approche 1, en gardant les bonnes pratiques par stack pour l'audit (et non pour le CLAUDE.md).

## Conception

### Structure du dépôt

```text
claude-devkit/
├── .claude-plugin/
│   ├── plugin.json            nom, version, description (fr)
│   └── marketplace.json       marketplace d'un seul plugin : ce dépôt
├── skills/
│   ├── configurer-projet/     SKILL.md + modeles/ (squelette CLAUDE.md, settings de base, scripts de hook)
│   ├── audit-pratiques/       SKILL.md
│   ├── actualiser-pratiques/  SKILL.md (rafraîchir ou créer une fiche)
│   ├── apprendre/             SKILL.md (remonter une leçon d'un projet vers le kit)
│   ├── commit/                SKILL.md (repris, traduit)
│   └── passation/             SKILL.md (ex-handoff, traduit)
├── pratiques/
│   ├── general/               solid.md, base-de-donnees.md, securite.md, tests.md, api.md…
│   └── <stack>/               pratiques.md, versions/<majeure>.md, presets/ (configs linter/formatter)
├── docs/guide/                le guide (fr)
├── README.md                  installation et usage (fr)
└── CLAUDE.md                  règles du dépôt (fr)
```

Disparaissent : `install.py`, `skills/claude-devkit/scripts/` (`apply.py`, `kitlib/`), tous les scripts de `base/hooks/` (dont `guard.py`), `base/agents/`, `base/skills/review/`, `org/`, `profiles/*/profile.json`, `profiles/_TEMPLATE/profile.json`, `tests/` actuels, `VERSION` (remplacé par la version de `plugin.json`).

Migrent :
- presets de stack → `pratiques/<stack>/presets/` ;
- `practices.md` et `versions/` → `pratiques/<stack>/` (les 12 stacks sont gardées) ;
- la section « Choix par défaut » de chaque fiche est tirée des `commands` et `tooling` du `profile.json` actuel, puis relue par Nathan ;
- `base/presets/.editorconfig.template` et `pre-commit.template` (avec gitleaks) → `skills/configurer-projet/modeles/`, proposés en option ;
- `base/settings.base.json` → base du `settings.json` modèle, réduit aux `deny` compacts et sans hooks de scripts ;
- `.github/workflows/tests.yml` → remplacé par une CI qui lance `claude plugin validate .` (ou équivalent) et la petite vérification des fiches, si le constructeur l'écrit.

Une fiche par stack ; un projet multi-stack (Docker + Python, Angular + C#) charge plusieurs fiches.

### Fiche de pratiques (`pratiques/<stack>/pratiques.md`)

```markdown
---
stack: angular
sources:
  - https://angular.dev/style-guide
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Gestionnaire de paquets : npm (`npm ci`) …

## Pratiques
- [outil] Pas de `any` : `@typescript-eslint/no-explicit-any` (preset eslint).
- [jugement] Logique hors des templates : état dérivé dans `computed` ou des pipes.
```

- **Choix par défaut** : 3 à 5 lignes, les décisions d'outillage de Nathan pour un projet vide (le code ne peut pas encore les montrer).
- **Pratiques** : une par ligne, concrète et vérifiable, ~20 lignes maximum ; chaque ligne est étiquetée `[outil]` (un linter peut la vérifier ; on cite la règle et le preset) ou `[jugement]` (il faut lire le code).
- `versions/<majeure>.md` : uniquement ce qui change pour cette version majeure, ~8 lignes.
- `pratiques/general/*.md` : même format, sans section « Choix par défaut ». Le skill d'audit choisit les fichiers pertinents selon le projet (une appli sans base de données ne lit pas `base-de-donnees.md`).
- Une fiche dont `derniere_verification` dépasse 90 jours est signalée comme ancienne par l'audit, qui propose `/actualiser-pratiques`.

### `/configurer-projet`

Appel manuel uniquement (`disable-model-invocation: true`). Étapes :
1. **Lire le projet** : manifestes, CI, README, structure ; noter les vraies commandes (test, lint, build, verify), les versions de stack, et l'existant (`CLAUDE.md`, `.claude/`, linter, hooks).
2. **Interview** : au plus 4 questions, une à la fois, pré-remplies depuis le code : but et utilisateurs, règles métier à ne jamais enfreindre, contraintes (données sensibles, déploiement), vocabulaire trompeur. Ne rien inventer ; pas de secret dans les réponses.
3. **Écrire** (après aperçu et accord) :
   - `CLAUDE.md` court (cible < 60 lignes) : commandes, pièges, règles non négociables, décisions non visibles dans le code, `@.claude/context/projet.md`. Pas de pratiques génériques, pas de description d'architecture que le code montre.
   - `.claude/context/projet.md` : le contexte métier de l'interview.
   - `.claude/settings.json` : règles `deny` sur les secrets, listées une à une pour laisser `.env.example` lisible (`.env`, `.env.local`, `.env.*.local`, `.env.production`, clés, `secrets/**`…), `allow` limité aux commandes du projet, hooks de base (voir plus bas).
   - Pour un projet vide : applique la section « Choix par défaut » de la fiche de la stack.
4. **Linter** : si le projet n'en a pas, proposer le preset `pratiques/<stack>/presets/` et l'installation des dépendances (avec accord).
5. **Existant** : un fichier déjà présent n'est jamais écrasé ; Claude montre l'écart section par section et fusionne avec accord.
6. **Fin** : résumé de ce qui a été créé ; proposer `/audit-pratiques` si le code est ancien ou hétérogène ; rappeler de redémarrer la session pour charger les hooks.

### Hooks et permissions posés dans le projet

Les hooks et permissions vivent dans le `.claude/settings.json` **du projet** (commité), pas dans le plugin, pour que le projet fonctionne aussi chez quelqu'un qui n'a pas le plugin et que chaque projet ait ses propres commandes. Aucun hook ne référence `${CLAUDE_PLUGIN_ROOT}`.

- `PostToolUse` sur `Edit|Write` : lancer la commande de formatage du projet, écrite par Claude dans le hook à partir de ce qu'il a lu (`uv run ruff format .`, `npx prettier --write .`…). Pas de script : c'est une simple commande. Si le formateur est lent sur tout le projet (ex. `dotnet format`), Claude ne pose pas ce hook et laisse le formatage à `verify`.
- `Stop` optionnel (proposé, désactivé par défaut) : la commande `verify` du projet, sous la forme `<verify> 1>&2 || exit 2` ; un échec renvoie Claude au travail.
- `SessionStart` : seulement si `/passation` a laissé une note, la signaler.
- S'il faut malgré tout un script (lecture du JSON d'entrée), il est **copié dans le projet** (`.claude/hooks/`) et appartient au projet comme une config de linter ; relancer `/configurer-projet` propose sa mise à jour. On vise zéro script.
- Plus de `guard.py` : la protection repose sur les règles `deny`, le mode auto de Claude Code, et l'isolation décrite dans le guide (WSL2 ou dev container pour isoler vraiment ; la sandbox ne fonctionne pas sous Windows natif).

### `/audit-pratiques`

Appel manuel ou par Claude quand on lui demande d'auditer les pratiques (pas de `disable-model-invocation` : il ne fait qu'écrire un rapport et propose le reste).
1. Identifier la ou les stacks et leur version majeure ; charger `pratiques/<stack>/pratiques.md`, `versions/<majeure>.md` et les fichiers `general/` pertinents. Si une stack n'a pas de fiche : faire la recherche dans les docs officielles pour ce projet seulement, et proposer de l'enregistrer (chez Nathan) ou de la lui envoyer (chez quelqu'un d'autre).
2. Comparer le code à chaque pratique, avec des preuves (`fichier:ligne`, nombre d'occurrences).
3. Produire un rapport `docs/audit-pratiques-AAAA-MM-JJ.md` dans le projet : écarts classés par gravité et effort, chacun avec sa source.
4. Ranger chaque pratique :
   - `[outil]` en écart → proposer d'activer la règle dans la config du linter ;
   - `[jugement]` que le code contredit → l'écrire dans `.claude/rules/<stack>.md` avec un `paths:` ciblé, pour que Claude ne recopie pas le mauvais modèle ; la règle reste jusqu'à la remise à niveau ;
   - pratique déjà respectée → rien.
5. Proposer d'enchaîner sur un plan de correction avec Superpowers (`writing-plans`).

### `/actualiser-pratiques`

Reprend le `/claude-devkit-refresh` actuel, en français et sans `apply.py` : relire les sources officielles d'une fiche (ou d'une stack sans fiche), proposer les changements ligne par ligne avec leur source, enregistrer après accord, mettre `derniere_verification` à jour.

**Écriture dans le kit** (vaut aussi pour `/apprendre`) : un plugin installé est copié dans un cache, quel que soit son mode d'installation ; le skill n'écrit donc dans `pratiques/` que si **la session est ouverte dans le dépôt du kit lui-même** (le dossier courant contient `.claude-plugin/plugin.json` avec `"name": "claude-devkit"`). Il laisse alors Nathan relire et commiter. Partout ailleurs, il n'écrit rien dans le kit : il enregistre la fiche dans le projet (`docs/fiche-pratiques-<stack>.md`) et indique qu'il suffit d'ouvrir le dépôt du kit et de lancer `/actualiser-pratiques` avec ce fichier pour l'intégrer.

### `/apprendre`

Reprend `/claude-devkit-learn` : à partir des leçons d'un projet (section « Leçons » du CLAUDE.md, corrections répétées), proposer de les remonter dans le kit au bon endroit : une fiche de pratiques, le modèle de CLAUDE.md, ou le guide.

### `/commit` et `/passation`

Repris tels quels sur le fond, traduits. `/passation` écrit `.claude/passation.md` (ignoré par git).

### Le guide (`docs/guide/`)

En français, court, avec de petits tableaux ; chaque chapitre cite ses sources officielles.
1. **Principes** : contexte et harnais ; ce qui est lu (CLAUDE.md, skills) contre ce qui est appliqué (hooks, `deny`, sandbox) ; commencer simple.
2. **Le contexte** : CLAUDE.md (quoi mettre, quoi laisser, le test « Claude le trouverait-il ? »), `.claude/rules/` ciblées, `@imports`, mémoire automatique, `CLAUDE.local.md`.
3. **Le harnais** : tableau « quand utiliser quoi » (CLAUDE.md, skill, sous-agent, hook, règle `deny`, MCP, plugin), avec des exemples.
4. **La sécurité** : permissions et modes (dont auto), règles `deny` et leurs limites, secrets, MCP, sandbox, WSL2 et dev container sous Windows.
5. **Travailler avec Superpowers** : brainstorming, plan, TDD, exécution, relecture, vérification ; quand utiliser chaque étape ; plan mode, `/clear`, sessions parallèles et worktrees.
6. **Faire évoluer le harnais** : ajouter une règle ou un hook à partir d'une erreur observée, `/doctor prompt-audit`, `/apprendre`.
7. **Installer et utiliser le kit** : installation depuis la marketplace, mode développement, les skills du kit.

### Distribution

- **Remote** : `/plugin marketplace add <dépôt GitHub>` puis `/plugin install claude-devkit@<marketplace>` ; mises à jour par le gestionnaire de plugins.
- **Local** : le dossier du dépôt est ajouté comme marketplace locale (`/plugin marketplace add E:\Projects\claude-devkit`) ; après une modification, `/plugin marketplace update claude-devkit` recharge le plugin. Pour enrichir la bibliothèque, on ouvre une session dans le dépôt du kit, puis on relit et on commite.
- La version de `plugin.json` est incrémentée à chaque publication.

## Choix faits par Claude (à vérifier par Nathan)

- Noms des skills en français : `configurer-projet`, `audit-pratiques`, `actualiser-pratiques`, `apprendre`, `commit`, `passation`.
- Couche `org/` supprimée (rien dedans aujourd'hui ; à réintroduire si besoin).
- Rapport d'audit écrit dans `docs/` du projet audité.
- Commits du dépôt : Conventional Commits, type en anglais (`feat`, `fix`…), description en français.
- Hook de formatage sans script, par une commande écrite dans le projet ; aucun hook du projet ne dépend du plugin.
- Test « suis-je dans le dépôt du kit ? » : le dossier courant de la session contient `.claude-plugin/plugin.json` nommé `claude-devkit` (un plugin installé est toujours copié dans un cache, donc son propre dossier ne le dit pas).
- Règles `deny` sur les secrets listées une à une (`Read(**/.env)`, `Read(**/.env.local)`…) : une règle `allow` ne peut pas créer d'exception à un `deny`, donc `Read(./.env*)` bloquerait aussi `.env.example`.
- Plugin et marketplace nommés `claude-devkit`, dépôt `github.com/nathan-trioleyre/claude-devkit` (celui du README actuel).
- `CLAUDE.md` du dépôt réécrit en français, court : commandes de validation, format d'une fiche, règle « jamais de fiche sans source ni accord ».

## Laissé au constructeur

- Le contenu exact du squelette de CLAUDE.md et du `settings.json` de base, dans les limites ci-dessus.
- Le langage et la forme des petits scripts de hook (formatage, `Stop`, `SessionStart`), tant qu'ils marchent sous Windows, macOS et Linux.
- La conversion des 12 profils existants vers le nouveau format de fiche (étiquettes `[outil]` / `[jugement]`, section « Choix par défaut ») et l'écriture des fichiers `general/`.
- Une éventuelle petite vérification automatique des fiches (frontmatter, longueur, sources) et des manifestes du plugin.
- L'ordre de rédaction du guide.
