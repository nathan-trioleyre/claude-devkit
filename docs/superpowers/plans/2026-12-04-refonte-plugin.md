# Refonte de claude-devkit en plugin français : plan d'implémentation

> **Renommage (2026-12-04)** : le projet s'appelle désormais `superdev-kit` (plugin, marketplace, dossier, préfixe `/superdev-kit:`). Dans ce document, lire `claude-devkit` comme `superdev-kit`, sauf pour les noms de l'ancien moteur.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Objectif :** remplacer le moteur Python de claude-devkit par un plugin Claude Code en français : six skills en Markdown, une bibliothèque de bonnes pratiques sourcée, des presets de linter et un guide.

**Architecture :** le dépôt devient une marketplace d'un seul plugin (`.claude-plugin/`). Les skills décrivent à Claude ce qu'il doit lire et écrire ; il n'y a plus de moteur. Le seul code restant est un vérificateur de cohérence (`outils/verifier.py`, Python standard) lancé en CI et avant chaque commit.

**Stack :** Markdown, JSON, Python ≥ 3.9 (bibliothèque standard uniquement, pour le vérificateur et ses tests), `unittest`, GitHub Actions.

**Spec :** `docs/superpowers/specs/2026-12-04-refonte-plugin-design.md` (à lire en entier avant toute tâche).

## Contraintes globales

- Tout le contenu est en français. Restent en anglais : `SKILL.md`, `settings.json`, les clés JSON et YAML, les noms d'événements de hook, le contenu des presets d'outils (`ruff.toml`, `eslint.config.mjs`…), et le type des commits (`feat`, `fix`, `docs`, `refactor`, `chore`, `ci`, `test`).
- Commits : `type(scope): description en français`, se terminant par la ligne `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Directement sur `main`, sans push.
- Fonctionne sous Windows, macOS et Linux. Aucun hook posé dans un projet ne dépend du plugin ni d'un script, sauf s'il est copié dans le projet.
- `SKILL.md` : moins de 500 lignes, `---` en ligne 1, `name` égal au nom du dossier, `description` non vide et de 1 536 caractères au plus, cas d'usage en premier.
- CLAUDE.md généré par `/configurer-projet` : cible de moins de 60 lignes, sans pratiques génériques ni description d'architecture que le code montre.
- Fiche de stack : section « Choix par défaut (projet neuf) » de 3 à 5 lignes, section « Pratiques » de 20 lignes au plus, chaque ligne étiquetée `[outil]` ou `[jugement]`. Fichier de version : 8 lignes de pratiques au plus.
- Aucune fiche n'est non sourcée ni inventée : chaque affirmation vient d'une URL listée dans `sources`.
- Les règles `deny` et les hooks ne sont jamais présentés comme une frontière de sécurité.
- Python du vérificateur : bibliothèque standard uniquement, compatible 3.9.

## Points de vigilance

1. **Projet qui a déjà un CLAUDE.md, un `.claude/settings.json` ou un linter** : `/configurer-projet` n'écrase rien. Il montre l'écart section par section et fusionne seulement avec accord. Couvert par la consigne de la tâche 4 et le scénario B de la tâche 9.
2. **Projet multi-stack** (Docker + Python, Angular + C#) : `/audit-pratiques` charge plusieurs fiches et écrit une règle ciblée par stack, avec des `paths:` qui ne se chevauchent pas. Couvert par la consigne de la tâche 5 et le scénario C de la tâche 9.
3. **Session ouverte hors du dépôt du kit** : `/actualiser-pratiques` et `/apprendre` n'écrivent jamais dans le cache du plugin. Couvert par la consigne de la tâche 6 et le scénario D de la tâche 9.
4. **Hooks sous Windows** : les commandes posées dans `settings.json` passent par un shell POSIX (Git Bash). `<verify> 1>&2 || exit 2` doit donc rester une syntaxe POSIX, et le hook de formatage ne doit utiliser que la commande du projet. Couvert par les tests du modèle de settings (tâche 1) et le scénario A de la tâche 9.
5. **`.env.example` doit rester lisible** alors que `.env` est interdit en lecture. Le test `test_settings_modele_laisse_env_example_lisible` de la tâche 1 le vérifie.

## Structure des fichiers

```text
.claude-plugin/plugin.json            manifeste du plugin
.claude-plugin/marketplace.json       marketplace d'un seul plugin (source "./")
outils/verifier.py                    vérificateur : fiches, skills, manifestes, modèle de settings
tests/test_verifier.py                tests unittest du vérificateur
.github/workflows/verifier.yml        CI : tests + vérificateur
skills/configurer-projet/SKILL.md
skills/configurer-projet/modeles/CLAUDE.md          squelette (sections et consignes)
skills/configurer-projet/modeles/settings.json      permissions de base, sans hooks
skills/configurer-projet/modeles/.editorconfig      repris de base/presets/.editorconfig.template
skills/configurer-projet/modeles/pre-commit         repris de base/presets/pre-commit.template
skills/audit-pratiques/SKILL.md
skills/actualiser-pratiques/SKILL.md
skills/apprendre/SKILL.md
skills/commit/SKILL.md
skills/passation/SKILL.md
pratiques/<stack>/pratiques.md        12 stacks : angular csharp-dotnet docker go java-spring nextjs php python react-vite rust typescript vue
pratiques/<stack>/versions/<n>.md     angular/11,21,22 ; nextjs/12,15,16
pratiques/<stack>/presets/            presets repris de profiles/<stack>/presets/
pratiques/general/{solid,base-de-donnees,securite,tests,api}.md
docs/guide/{01-principes,02-contexte,03-harnais,04-securite,05-workflow,06-evoluer,07-installer}.md
README.md, CLAUDE.md                  réécrits en français
```

Sont supprimés (tâche 8) : `install.py`, `VERSION`, `base/`, `org/`, `profiles/`, `skills/claude-devkit/`, `skills/claude-devkit-learn/`, `skills/claude-devkit-refresh/`, `tests/test_apply.py`, `tests/test_business.py`, `tests/test_hooks.py`, `tests/test_install.py`, `tests/test_tooling.py`, `.github/workflows/tests.yml`.

---

### Task 1 : manifestes du plugin et vérificateur

**Fichiers :**
- Créer : `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `outils/verifier.py`, `tests/test_verifier.py`, `.github/workflows/verifier.yml`, `skills/configurer-projet/modeles/settings.json`

**Interfaces :**
- Produit, dans `outils/verifier.py` (toutes les fonctions renvoient une liste de messages d'erreur en français, vide si tout va bien) :
  - `lire_frontmatter(texte: str) -> tuple[dict[str, object], str]` : sous-ensemble YAML (`cle: valeur`, et listes en `  - item`). Renvoie `({}, texte)` s'il n'y a pas de frontmatter.
  - `verifier_fiche_stack(chemin: Path) -> list[str]` pour `pratiques/<stack>/pratiques.md`
  - `verifier_fiche_version(chemin: Path) -> list[str]` pour `pratiques/<stack>/versions/<n>.md`
  - `verifier_fiche_generale(chemin: Path) -> list[str]` pour `pratiques/general/*.md`
  - `verifier_skill(dossier: Path) -> list[str]`
  - `verifier_manifestes(racine: Path) -> list[str]`
  - `verifier_settings_modele(chemin: Path) -> list[str]`
  - `verifier_depot(racine: Path) -> list[str]`, qui parcourt tout ce qui existe et agrège
  - `main(argv: list[str] | None = None) -> int`, qui affiche les erreurs et renvoie 0 ou 1. Appel : `python outils/verifier.py [racine]`, avec `.` par défaut.

Règles à vérifier :
- **Fiche de stack** : frontmatter avec `stack` égal au nom du dossier parent, `sources` sous forme de liste non vide d'URL `https://`, et `derniere_verification` au format `AAAA-MM-JJ` valide. Une section `## Choix par défaut (projet neuf)` de 3 à 5 puces. Une section `## Pratiques` de 1 à 20 puces, chacune commençant par `- [outil] ` ou `- [jugement] `. Une puce `[outil]` contient au moins un passage entre backticks (la règle du linter).
- **Fiche de version** : frontmatter avec `stack`, `version` (égal au nom du fichier sans `.md`), `sources` et `derniere_verification`. Une section `## Pratiques` de 1 à 8 puces étiquetées. Pas de section « Choix par défaut ».
- **Fiche générale** : frontmatter avec `theme` (égal au nom du fichier sans `.md`), `sources` et `derniere_verification`. Une section `## Pratiques` de 1 à 20 puces étiquetées. Pas de section « Choix par défaut ».
- **Skill** : `SKILL.md` présent, `---` en ligne 1, `name` égal au nom du dossier, `description` non vide et de 1 536 caractères au plus, moins de 500 lignes.
- **Manifestes** : `plugin.json` contient `name` `claude-devkit`, une `version` semver `X.Y.Z` et une `description` non vide. `marketplace.json` contient `name` `claude-devkit`, un `owner.name` non vide et exactement un plugin `{name: "claude-devkit", source: "./"}`.
- **Modèle de settings** : JSON valide, sans clé `hooks`. `permissions.deny` contient au moins `Read(**/.env)`, `Read(**/.env.local)`, `Read(**/.env.*.local)`, `Read(**/secrets/**)`, `Read(**/*.pem)`, `Read(**/*.key)`, `Bash(git push --force*)`, `Bash(git reset --hard*)`. Aucune règle `deny` ne bloque `.env.example` : on teste `fnmatch` de chaque motif `Read(...)` contre `.env.example` et `config/.env.example`, et on refuse aussi `Read(**/.env*)` ou `Read(./.env*)`.

- [ ] **Étape 1 : écrire les tests qui échouent** dans `tests/test_verifier.py` (`unittest`, fichiers temporaires avec `tempfile.TemporaryDirectory`). Une classe par fonction. Tests attendus :
  - `test_frontmatter_liste_et_scalaires` : `lire_frontmatter("---\nstack: go\nsources:\n  - https://go.dev\n---\ncorps")` renvoie `({"stack": "go", "sources": ["https://go.dev"]}, "corps")`.
  - `test_fiche_stack_valide_sans_erreur`, `test_fiche_stack_stack_different_du_dossier`, `test_fiche_stack_source_non_https`, `test_fiche_stack_date_invalide` (`2026-13-01`), `test_fiche_stack_choix_trop_longs` (6 puces), `test_fiche_stack_21_pratiques`, `test_fiche_stack_puce_sans_etiquette`, `test_fiche_stack_outil_sans_regle_citee`.
  - `test_fiche_version_9_pratiques_refusee`, `test_fiche_version_avec_choix_refusee`, `test_fiche_version_version_differente_du_fichier`.
  - `test_fiche_generale_theme_different_du_fichier`.
  - `test_skill_sans_frontmatter_ligne_1`, `test_skill_nom_different_du_dossier`, `test_skill_description_trop_longue` (1 537 caractères), `test_skill_500_lignes_refuse`.
  - `test_manifestes_valides`, `test_manifestes_version_non_semver`, `test_marketplace_source_differente`.
  - `test_settings_modele_valide`, `test_settings_modele_avec_hooks_refuse`, `test_settings_modele_deny_manquant` (sans `Read(**/.env)`), `test_settings_modele_laisse_env_example_lisible` (refusé avec `Read(**/.env*)`).
  - `test_main_renvoie_1_si_erreur` et `test_main_renvoie_0_sur_depot_vide_valide` (un dépôt qui ne contient que des manifestes valides).
- [ ] **Étape 2 : lancer** `python -m unittest discover -s tests -p "test_verifier.py" -v`. Résultat attendu : échec à l'import de `verifier`. Les tests ajoutent `outils/` à `sys.path`.
- [ ] **Étape 3 : implémenter `outils/verifier.py`** selon les interfaces ci-dessus. Les messages d'erreur sont préfixés du chemin relatif (`pratiques/go/pratiques.md : ...`).
- [ ] **Étape 4 : écrire les manifestes et le modèle de settings.**
  - `plugin.json` : `{"name": "claude-devkit", "version": "2.0.0", "description": "Prépare Claude Code pour n'importe quel projet : configuration, audit des bonnes pratiques, guide.", "author": {"name": "Nathan Trioleyre"}, "repository": "https://github.com/nathan-trioleyre/claude-devkit"}`.
  - `marketplace.json` : `{"name": "claude-devkit", "owner": {"name": "Nathan Trioleyre"}, "plugins": [{"name": "claude-devkit", "source": "./", "description": "<même description>"}]}`.
  - `settings.json` : la liste `deny` ci-dessus, plus `Read(**/.env.production)`, `Read(**/.env.prod)`, `Read(**/*.p12)`, `Read(**/*.pfx)`, `Read(**/id_rsa*)`, `Read(**/id_ed25519*)`, `Read(**/credentials.json)`, `Read(**/.aws/credentials)`, `Read(**/.git-credentials)`, `Read(**/*.tfvars)`, `Bash(git push -f*)`, `Bash(sudo *)`. Une liste `allow` limitée aux lectures git (`Bash(git status *)`, `Bash(git diff *)`, `Bash(git log *)`, `Bash(git show *)`). Pas de `hooks`.
- [ ] **Étape 5 : écrire la CI** `.github/workflows/verifier.yml` : sur `push` et `pull_request`, `actions/checkout@v4`, `actions/setup-python@v5` avec Python `3.9`, puis `python -m unittest discover -s tests -p "test_verifier.py" -v` et `python outils/verifier.py`.
- [ ] **Étape 6 : lancer** les tests (tous verts), puis `python outils/verifier.py`. Résultat attendu : code 0. Seuls les manifestes et le modèle sont vérifiés à ce stade.
- [ ] **Étape 7 : commit** `feat(plugin): manifestes, modèle de settings et vérificateur`.

### Task 2 : migration des 12 fiches de stack

**Fichiers :**
- Créer : `pratiques/<stack>/pratiques.md` (12), `pratiques/angular/versions/{11,21,22}.md`, `pratiques/nextjs/versions/{12,15,16}.md`
- Déplacer avec `git mv` : `profiles/<stack>/presets/*` vers `pratiques/<stack>/presets/` (garder les noms `.template`)
- Lire sans modifier : `profiles/<stack>/{practices.md,profile.json,versions/*.md}`

**Interfaces :**
- Consomme : `verifier_fiche_stack` et `verifier_fiche_version` (tâche 1).
- Produit : la bibliothèque `pratiques/<stack>/`, lue par les tâches 4, 5 et 6.

- [ ] **Étape 1 : convertir chaque stack.**
  - `sources` et `derniere_verification` sont repris de `profile.json` (`sources`, `last_verified`). Si `last_verified` est absent, on met `2000-01-01`, pour que l'audit signale la fiche comme ancienne.
  - « Choix par défaut » vient de `commands` (`install`, `test`, `lint`, `format`) et `tooling[].kit` du `profile.json` : gestionnaire de paquets, framework de test, linter, formateur, en une ligne chacun.
  - « Pratiques » : traduire les lignes de `practices.md`. Supprimer celles que la « Choix par défaut » couvre déjà (outillage). Étiqueter `[outil]` quand un preset de la stack contient une règle qui l'impose, en citant la règle et le fichier (ex. `` `B006` (presets/ruff.toml.template) ``). Sinon, étiqueter `[jugement]`.
  - Ne rien ajouter qui ne figure pas dans les sources existantes.
- [ ] **Étape 2 : convertir les fichiers de version** d'Angular et Next.js (frontmatter `stack`, `version`, `sources`, `derniere_verification`). Garder 8 puces au plus.
- [ ] **Étape 3 : `git mv` des presets.**
- [ ] **Étape 4 : lancer** `python outils/verifier.py`. Résultat attendu : code 0.
- [ ] **Étape 5 : commit** `refactor(pratiques): migrer les profils en fiches de pratiques`.

### Task 3 : fiches générales

**Fichiers :**
- Créer : `pratiques/general/{solid,base-de-donnees,securite,tests,api}.md`

**Interfaces :**
- Consomme : `verifier_fiche_generale` (tâche 1).
- Produit : les fiches générales lues par `/audit-pratiques` (tâche 5).

- [ ] **Étape 1 : rechercher les sources** avec WebSearch et WebFetch, en ne retenant que des références reconnues : OWASP Top 10 et OWASP ASVS pour la sécurité, la documentation PostgreSQL sur les transactions et l'isolation pour la base de données, le Google Testing Blog et le Practical Test Pyramid de Martin Fowler pour les tests, les Microsoft REST API Guidelines ou Zalando RESTful API Guidelines pour les API, et pour SOLID les articles de Robert C. Martin (butunclebob.com) ou équivalent.
- [ ] **Étape 2 : écrire chaque fiche**, avec 10 à 20 puces concrètes et vérifiables dans le code. Exemples : base de données, « [jugement] Les écritures liées d'une même opération métier sont dans une seule transaction » ; sécurité, « [jugement] Requêtes paramétrées, jamais de concaténation de SQL ». Les puces `[outil]` ne sont utilisées que si un outil générique le vérifie (ex. `gitleaks`).
- [ ] **Étape 3 : lancer** `python outils/verifier.py`. Résultat attendu : code 0.
- [ ] **Étape 4 : commit** `feat(pratiques): fiches générales sourcées`.

### Task 4 : skill `/configurer-projet` et ses modèles

**Fichiers :**
- Créer : `skills/configurer-projet/SKILL.md`, `skills/configurer-projet/modeles/CLAUDE.md`
- Déplacer avec `git mv` : `base/presets/.editorconfig.template` vers `skills/configurer-projet/modeles/.editorconfig`, et `base/presets/pre-commit.template` vers `skills/configurer-projet/modeles/pre-commit`
- Lire pour reprise : `skills/claude-devkit/SKILL.md` (étapes 1, 1b, 1c et 5 : lecture du projet, audit de l'existant, interview, fusion des `.proposed`)

**Interfaces :**
- Consomme : `pratiques/<stack>/` (tâche 2), `modeles/settings.json` (tâche 1). Chemins référencés dans le skill avec `${CLAUDE_SKILL_DIR}/modeles/...` et `${CLAUDE_SKILL_DIR}/../../pratiques/<stack>/...`.
- Produit : le comportement décrit dans la spec, section « `/configurer-projet` » et « Hooks et permissions posés dans le projet ».

- [ ] **Étape 1 : écrire `modeles/CLAUDE.md`.** C'est un squelette avec les sections `# <Projet>`, `## Commandes`, `## Pièges`, `## Règles non négociables`, `## Décisions`, la ligne `@.claude/context/projet.md` et `## Leçons` (format `- [AAAA-MM-JJ] Règle — Cause`). Chaque section porte un commentaire HTML (supprimé au chargement) qui rappelle le test « Claude le trouverait-il en lisant le code ? ». Moins de 30 lignes.
- [ ] **Étape 2 : écrire `SKILL.md`.** Frontmatter : `name: configurer-projet`, `disable-model-invocation: true`, `argument-hint: "[chemin du projet]"`, et une description qui commence par « Configure Claude Code pour le projet courant : … ». Corps : les 6 étapes de la spec, avec les points suivants :
  - L'interview compte 4 questions au plus, posées une à la fois, pré-remplies.
  - Un aperçu est montré et l'accord demandé avant toute écriture.
  - Un fichier existant n'est jamais écrasé : écart section par section, puis fusion avec accord.
  - Les hooks sont écrits dans `.claude/settings.json`. En `PostToolUse` (matcher `Edit|Write`), une commande de formatage du projet seule. En `Stop`, proposé et désactivé par défaut, `<verify> 1>&2 || exit 2`. Le `SessionStart` qui signale `.claude/passation.md` n'est posé que s'il existe une note. Pas de `${CLAUDE_PLUGIN_ROOT}`.
  - Pour un projet vide, appliquer la « Choix par défaut » de la fiche.
  - Si un linter manque, proposer le preset (copie sans `.template`) et l'installation avec accord.
  - `.editorconfig` et `pre-commit` (avec `git config core.hooksPath .githooks`) sont proposés en option.
  - À la fin, proposer `/audit-pratiques` et rappeler de redémarrer la session.
- [ ] **Étape 3 : lancer** `python outils/verifier.py`. Résultat attendu : code 0.
- [ ] **Étape 4 : relire `SKILL.md`** contre la spec, section par section. Chaque consigne de la spec y figure, et le fichier fait moins de 200 lignes.
- [ ] **Étape 5 : commit** `feat(skills): /configurer-projet`.

### Task 5 : skill `/audit-pratiques`

**Fichiers :**
- Créer : `skills/audit-pratiques/SKILL.md`

**Interfaces :**
- Consomme : `pratiques/` (tâches 2 et 3), et la convention d'écriture dans le kit de la tâche 6. La recherche d'une stack sans fiche suit le même format de fiche.
- Produit : un rapport `docs/audit-pratiques-AAAA-MM-JJ.md` dans le projet audité, et des règles `.claude/rules/<stack>.md` avec `paths:`.

- [ ] **Étape 1 : écrire `SKILL.md`.** Frontmatter : `name: audit-pratiques`, sans `disable-model-invocation`, et une description qui commence par « Audite les pratiques du projet par rapport aux bonnes pratiques officielles de sa stack… ». Corps : les 5 étapes de la spec, avec les points suivants :
  - Identifier toutes les stacks et leur version majeure, puis charger une fiche par stack.
  - Signaler une fiche dont `derniere_verification` a plus de 90 jours.
  - Choisir les fiches générales pertinentes, en disant lesquelles et pourquoi.
  - Pour chaque écart, une preuve `fichier:ligne` et un nombre d'occurrences.
  - Gabarit du rapport : un tableau par gravité (`Critique`, `Important`, `Mineur`), avec les colonnes Pratique, Écart, Preuves, Effort et Source.
  - Rangement des pratiques. `[outil]` en écart : proposer la règle du linter. `[jugement]` contredite : `.claude/rules/<stack>.md` avec des `paths:` qui ne couvrent que les dossiers de cette stack (pas de chevauchement en multi-stack). Pratique respectée : rien.
  - Stack sans fiche : recherche dans les docs officielles, puis fiche écrite selon la règle d'écriture de la tâche 6.
  - Finir en proposant `superpowers:writing-plans`.
- [ ] **Étape 2 : lancer** `python outils/verifier.py`. Résultat attendu : code 0.
- [ ] **Étape 3 : commit** `feat(skills): /audit-pratiques`.

### Task 6 : skills `/actualiser-pratiques` et `/apprendre`

**Fichiers :**
- Créer : `skills/actualiser-pratiques/SKILL.md`, `skills/apprendre/SKILL.md`
- Lire pour reprise : `skills/claude-devkit-refresh/SKILL.md`, `skills/claude-devkit-learn/SKILL.md`

**Interfaces :**
- Produit : la **règle d'écriture dans le kit**, rédigée à l'identique dans les deux skills et citée par la tâche 5. La session est dans le dépôt du kit si le dossier courant contient `.claude-plugin/plugin.json` avec `"name": "claude-devkit"`. Si oui, écrire dans `pratiques/`, puis montrer le diff et laisser Nathan commiter. Sinon, écrire `docs/fiche-pratiques-<stack>.md` dans le projet, sans rien écrire dans le dossier du plugin, et dire d'ouvrir le dépôt du kit et de lancer `/actualiser-pratiques <chemin du fichier>` pour l'intégrer.

- [ ] **Étape 1 : écrire `actualiser-pratiques/SKILL.md`.**
  - Frontmatter : `disable-model-invocation: true`, `argument-hint: "[stack | all | chemin d'une fiche à intégrer]"`.
  - Corps : relire chaque URL de `sources` et faire au moins une recherche ciblée sur les nouveautés.
  - Proposer les changements ligne par ligne (ajouté, modifié ou supprimé, avec la raison et la source).
  - Après accord, écrire, mettre `derniere_verification` à jour, puis lancer `python outils/verifier.py`.
  - Intégrer aussi une fiche venue d'un autre projet, en vérifiant ses sources avant de l'enregistrer.
- [ ] **Étape 2 : écrire `apprendre/SKILL.md`.**
  - Frontmatter : `disable-model-invocation: true`.
  - Corps : lire la section « Leçons » du CLAUDE.md du projet. Pour chaque leçon durable, proposer sa destination (fiche de stack, fiche générale, `modeles/CLAUDE.md` ou guide) avec le texte exact, puis appliquer la règle d'écriture dans le kit.
- [ ] **Étape 3 : lancer** `python outils/verifier.py`. Résultat attendu : code 0.
- [ ] **Étape 4 : commit** `feat(skills): /actualiser-pratiques et /apprendre`.

### Task 7 : skills `/commit` et `/passation`, puis le guide

**Fichiers :**
- Créer : `skills/commit/SKILL.md` (traduction de `base/skills/commit/SKILL.md`), `skills/passation/SKILL.md` (traduction de `base/skills/handoff/SKILL.md`, qui écrit `.claude/passation.md`), `docs/guide/01-principes.md` à `07-installer.md`
- Lire : l'annexe « Notes de recherche » ci-dessous

**Interfaces :**
- Consomme : les noms des skills (tâches 4 à 6) et le contenu du modèle de settings (tâche 1), cités par le guide.

- [ ] **Étape 1 : traduire `/commit` et `/passation`.** Garder le fond, retirer les références à `/review`, `/claude-devkit-learn` et au hook `SessionStart` du kit. `/passation` rappelle que `.claude/passation.md` doit être ignoré par git.
- [ ] **Étape 2 : écrire les 7 chapitres** selon le plan de la spec (section « Le guide »). Chaque chapitre fait 150 lignes au plus, utilise de petits tableaux et se termine par une section `## Sources` qui liste les URL utilisées, toutes tirées de l'annexe. Le chapitre 5 explique quand utiliser chaque skill Superpowers (brainstorming, writing-plans, test-driven-development, subagent-driven-development, executing-plans, requesting-code-review, verification-before-completion, systematic-debugging, using-git-worktrees). Le chapitre 7 couvre l'installation depuis GitHub et en local, et le retrait de l'ancien kit dans un projet déjà configuré : `.claude/kit.json`, `.claude/hooks/`, `.claude/agents/code-reviewer.md`, `.claude/skills/{review,commit,handoff}` et `.claude/codemap.md`.
- [ ] **Étape 3 : lancer** `python outils/verifier.py`. Résultat attendu : code 0.
- [ ] **Étape 4 : commit** `docs(guide): guide en français et skills /commit, /passation`.

### Task 8 : suppression de l'ancien moteur, README et CLAUDE.md

**Fichiers :**
- Supprimer avec `git rm -r` la liste « Sont supprimés » de la section Structure.
- Réécrire : `README.md`, `CLAUDE.md`
- Modifier : `.gitignore` (retirer les entrées propres à l'ancien moteur, ajouter `.mypy_cache/`)

- [ ] **Étape 1 : `git rm -r`** de la liste. Vérifier avec `git status` que `profiles/` ne contient plus rien, puisque les presets ont été déplacés en tâche 2.
- [ ] **Étape 2 : réécrire `README.md`** en français, en moins de 80 lignes : ce que fait le kit, les six skills (tableau), l'installation depuis GitHub (`/plugin marketplace add nathan-trioleyre/claude-devkit` puis `/plugin install claude-devkit@claude-devkit`), l'installation en local, un renvoi vers `docs/guide/`, et comment enrichir la bibliothèque.
- [ ] **Étape 3 : réécrire `CLAUDE.md`** en français, en moins de 30 lignes : les commandes (`python -m unittest discover -s tests -v`, `python outils/verifier.py`), le format d'une fiche (renvoi vers la spec), la règle « jamais de fiche sans source ni accord de Nathan », les commits (`type(scope): description en français`, sur `main`, sans push), et l'incrément de `version` dans `plugin.json` à chaque publication.
- [ ] **Étape 4 : lancer** `python -m unittest discover -s tests -v` et `python outils/verifier.py`. Résultat attendu : tout est vert et le code vaut 0.
- [ ] **Étape 5 : commit** `refactor: supprimer l'ancien moteur et réécrire README et CLAUDE.md`.

### Task 9 : validation de bout en bout (avec Nathan)

Pas de code. Cette tâche se fait dans des sessions Claude Code réelles, parce que les skills ne se testent qu'à l'usage.

- [ ] **Étape 1 : Nathan retire les anciens liens** (ce sont des jonctions, les cibles ne sont pas touchées), dans PowerShell :
  `foreach ($n in 'claude-devkit','claude-devkit-learn','claude-devkit-refresh','claude-kit','claude-kit-learn','claude-kit-refresh') { cmd /c rmdir "$env:USERPROFILE\.claude\skills\$n" }`. Il supprime aussi `~/.claude/claude-devkit.json` s'il existe.
- [ ] **Étape 2 : Nathan installe le plugin en local** : `/plugin marketplace add E:\Projects\claude-devkit`, puis `/plugin install claude-devkit@claude-devkit`, puis il redémarre la session. Contrôle : les six skills apparaissent en tapant `/claude-devkit:`.
- [ ] **Étape 3 : scénarios.** Pour chacun, Nathan lance le skill et coche le résultat attendu.
  - **A. Projet Python vide** (dossier neuf avec `git init`) : `/configurer-projet` applique la « Choix par défaut » Python, écrit un CLAUDE.md de moins de 60 lignes et pose le hook `PostToolUse` avec `uv run ruff format .`. Après redémarrage, une modification de fichier déclenche le formatage sans erreur sous Windows. `Read .env.example` est autorisé et `Read .env` est refusé.
  - **B. Projet existant** (une copie d'InOCR, pas l'original) : `/configurer-projet` n'écrase pas le CLAUDE.md existant, montre l'écart section par section et ne fusionne qu'avec accord.
  - **C. Projet multi-stack** (Angular + C#, ou Docker + Python) : `/audit-pratiques` charge les deux fiches, écrit `docs/audit-pratiques-<date>.md` avec preuves `fichier:ligne`, et les `.claude/rules/*.md` proposées ont des `paths:` disjoints.
  - **D. Stack sans fiche** (ex. un petit projet Flutter), hors du dépôt du kit : `/audit-pratiques` écrit `docs/fiche-pratiques-flutter.md` dans le projet et rien dans le cache du plugin. Ouvert ensuite dans le dépôt du kit, `/actualiser-pratiques <ce fichier>` propose de l'intégrer dans `pratiques/flutter/`.
- [ ] **Étape 4 : corriger** les skills pour chaque scénario en échec. Relancer `python outils/verifier.py`, puis faire un commit par correction (`fix(skills): ...`).
- [ ] **Étape 5 : Nathan pousse** le dépôt quand il le décide.

---

## Annexe : notes de recherche (sources du guide)

Faits vérifiés le 2026-12-04 dans la documentation officielle. À citer avec leur URL.

| Fait | Source |
|---|---|
| Quatre leviers : dire à Claude ce qu'il ne voit pas, lui donner un contrôle vrai/faux, imposer les règles sans exception, changer un réglage par défaut | https://code.claude.com/docs/en/best-practices |
| Lu par le modèle (CLAUDE.md, skills, prompts) = non garanti ; appliqué (hooks, `deny`, sandbox, managed settings) = garanti. Ajouter « IMPORTANT » à une ligne signale qu'elle doit devenir un hook | best-practices |
| CLAUDE.md court ; test « Claude le trouverait-il en lisant le code, et irait-il chercher ? » ; `/init`, `/context`, `/doctor prompt-audit` ; `CLAUDE.local.md` personnel | best-practices |
| Après deux corrections ratées : `/clear` et meilleur prompt ; `/clear` entre tâches sans rapport ; `/rewind` | best-practices |
| Emplacements et ordre de chargement des CLAUDE.md (managed, utilisateur, projet, local) ; concaténés, pas remplacés ; cible < 200 lignes par fichier ; `@import` relatif, 4 niveaux ; `.claude/rules/*.md` avec `paths:` chargées à la lecture d'un fichier correspondant | https://code.claude.com/docs/en/memory |
| Mémoire automatique : `~/.claude/projects/<projet>/memory/`, `MEMORY.md` chargé (200 lignes / 25 Ko), non chargée dans les sous-agents | memory |
| Skills : description toujours en contexte, corps chargé à l'usage ; `disable-model-invocation: true` pour les actions à effet ; < 500 lignes ; description tronquée à 1 536 caractères ; les commandes `.claude/commands/` sont fusionnées dans les skills | https://code.claude.com/docs/en/skills |
| Sous-agents : contexte isolé pour le travail bruyant ou une relecture neuve ; `tools`, `model` ; ne voient pas l'historique | https://code.claude.com/docs/en/sub-agents |
| Plugin = regrouper skills, agents, hooks, MCP pour les partager et les installer dans plusieurs projets ; chaque plugin activé ajoute ses descriptions au contexte | https://code.claude.com/docs/en/plugins |
| Ordre des permissions : deny, puis ask, puis allow ; un allow ne crée pas d'exception à un deny ; une règle couvre la forme d'appel usuelle, pas le programme (`sh -c`, chemin absolu la contournent) ; un `deny` Read bloque aussi Edit/Write | https://code.claude.com/docs/en/permissions |
| `.claude/settings.json` partagé, `settings.local.json` personnel, managed prioritaire ; `defaultMode: auto` ignoré dans les fichiers de projet | https://code.claude.com/docs/en/settings |
| Hooks : événements (`SessionStart`, `PreToolUse`, `PostToolUse`, `Stop`…), code 2 = bloque et renvoie stderr à Claude ; utiliser les permissions plutôt qu'un hook pour un allow/deny strict | https://code.claude.com/docs/en/hooks |
| Sandbox : isolation fichiers et réseau de Bash ; macOS et Linux/WSL2 ; **pas Windows natif** ; ne couvre pas les outils Read/Edit ni les hooks | https://code.claude.com/docs/en/sandboxing |
| Dev container : isolation par conteneur ; ne pas monter `~/.ssh` ni les identifiants cloud ; `--dangerously-skip-permissions` n'empêche pas l'exfiltration de ce qui est dans le conteneur | https://code.claude.com/docs/en/devcontainer |
| MCP : portées local/projet/utilisateur, `.mcp.json` partagé avec approbation ; Anthropic n'audite pas les serveurs MCP | https://code.claude.com/docs/en/mcp et https://code.claude.com/docs/en/security |
| Mode auto : classifieur qui juge chaque action ; une couche parmi d'autres, pas un remplacement de la sandbox ; fatigue des approbations (93 % acceptées) | https://www.anthropic.com/research/claude-code-auto-mode |
| Commencer par la solution la plus simple, n'ajouter de la complexité que si elle améliore le résultat de façon démontrée | https://www.anthropic.com/engineering/building-effective-agents |
| Le contexte est une ressource finie ; viser le plus petit ensemble d'informations utiles ; partir minimal et ajouter à partir des échecs observés | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents |
| Longues tâches : session d'initialisation, fichier de progression et git, une fonctionnalité à la fois, liste de fonctionnalités en JSON, tests de bout en bout | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents |
| Skills : divulgation progressive ; scripts pour la fiabilité déterministe ; auditer les skills tiers avant installation | https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills |
| Équipes Anthropic : planifier avant de coder, TDD, Claude comme partenaire de réflexion, relire avant d'affiner | https://claude.com/resources/articles/how-anthropic-teams-use-claude-code |
| Études : fichiers de contexte générés par LLM légèrement nuisibles, écrits par des humains légèrement utiles, coût toujours en hausse ; METR : 19 % plus lents, perçus 20 % plus rapides | https://arxiv.org/abs/2602.11988 ; https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/ |
