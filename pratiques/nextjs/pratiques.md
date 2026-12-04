---
stack: nextjs
sources:
  - https://nextjs.org/docs/app/getting-started
  - https://nextjs.org/docs/app/building-your-application/rendering/composition-patterns
  - https://nextjs.org/docs/app/api-reference/config/eslint
  - https://nextjs.org/blog/next-16
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Gestionnaire de paquets : `npm` (`npm ci`, lockfile commité)
- Linter : `eslint` (`presets/eslint.config.mjs.template`) ; formateur : `prettier`
- Vérification des types : `tsc --noEmit` (`presets/tsconfig.json.template`)
- Tests : `npm test` ; build : `npm run build`

## Pratiques
- [jugement] Ne jamais importer de modules serveur, de clients de base de données ni de secrets hors `NEXT_PUBLIC_*` dans les bundles client.
- [jugement] Valider les entrées et l'authentification dans les endpoints et actions serveur ; ne jamais faire confiance aux identifiants ou aux rôles envoyés par le client.
- [jugement] `next/image` et `next/link` pour les images et la navigation interne, plutôt que des `<img>` ou `<a>` bruts.
- [outil] TypeScript `strict: true` et pas de `any` : `strict` (presets/tsconfig.json.template) et `@typescript-eslint/no-explicit-any` (presets/eslint.config.mjs.template).
- [jugement] `npm ci` pour des installations reproductibles ; ne pas modifier `package-lock.json` à la main.
