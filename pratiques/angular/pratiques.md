---
stack: angular
sources:
  - https://angular.dev/style-guide
  - https://angular.dev/tools/cli
  - https://angular.dev/best-practices
  - https://angular.dev/guide/zoneless
  - https://angular.dev/guide/testing/migrating-to-vitest
  - https://github.com/angular-eslint/angular-eslint/blob/main/docs/CONFIGURING_ESLINT.md
  - https://angular.dev/guide/testing
  - https://angular.dev/guide/testing/karma
  - https://angular.dev/reference/versions
  - https://github.com/angular/angular/blob/main/CHANGELOG.md
  - https://angular.dev/guide/di/creating-and-using-services
  - https://angular.dev/guide/di/lazy-loading-services
  - https://angular.dev/guide/templates/control-flow
  - https://angular.dev/api/router/withExperimentalPlatformNavigation
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Gestionnaire de paquets : `npm` (`npm ci`, lockfile commité)
- Linter : `angular-eslint` (`npm run lint`, `presets/eslint.config.mjs.template`) ; formateur : `prettier` (`npm run format`)
- Tests : `npm test -- --no-watch` (une seule exécution)

## Pratiques
- [jugement] Suivre le guide de style Angular et générer le code avec `ng generate` pour que les noms de fichiers et la structure restent standard.
- [jugement] Pas de logique dans les templates : l'état dérivé va dans `computed`, des getters ou des pipes.
- [jugement] Se désabonner automatiquement (`async` pipe ou mécanisme du framework) ; jamais de `subscribe` manuel qui fuit.
- [outil] Pas de `any` : règle `@typescript-eslint/no-explicit-any` (presets/eslint.config.mjs.template).
- [jugement] Garder TypeScript `strict` et les templates stricts activés.
- [jugement] Ne pas modifier `package-lock.json` à la main.
- [jugement] Tester le comportement des composants à travers le DOM, pas leurs membres privés.
- [jugement] Mettre à jour avec `ng update`, une version majeure à la fois, plutôt qu'en éditant à la main les versions `@angular/*`.
