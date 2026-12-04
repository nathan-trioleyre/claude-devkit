---
stack: react-vite
sources:
  - https://vite.dev/guide/
  - https://vite.dev/guide/env-and-mode
  - https://vitest.dev/guide/
  - https://react.dev/learn/you-might-not-need-an-effect
  - https://react.dev/reference/eslint-plugin-react-hooks
  - https://typescript-eslint.io/getting-started/
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Gestionnaire de paquets : `npm` (`npm ci`, lockfile commité)
- Linter : `eslint` avec `eslint-plugin-react-hooks` (`presets/eslint.config.mjs.template`) ; formateur : `prettier`
- Vérification des types : `tsc -b` ; tests : `vitest` (`npm test`)
- Build : Vite (`npm run dev`, `npm run build`)

## Pratiques
- [jugement] Structurer avec Vite (`dev`, `build`, `preview`) ; `vite.config.*` et `tsconfig*.json` restent l'unique source des réglages de build et de types.
- [jugement] Seules les variables préfixées `VITE_` atteignent le bundle client et sont figées au build : jamais de secrets dedans.
- [outil] TypeScript `strict: true` et pas de `any` (préférer `unknown` puis restreindre) : `@typescript-eslint/no-explicit-any` (presets/eslint.config.mjs.template), avec `tsc -b` pour les types.
- [jugement] Calculer les valeurs dérivées pendant le rendu ; ne pas recopier des props ou un état dans un état et un Effect.
- [jugement] Traiter les événements utilisateur dans des gestionnaires d'événements ; réserver les Effects à la synchronisation avec des systèmes externes et nettoyer les requêtes (drapeau d'annulation ou `AbortController`).
- [jugement] Réinitialiser l'état d'un sous-arbre en changeant sa `key`, pas avec des Effects.
- [outil] Garder `eslint-plugin-react-hooks` activé et corriger ses avertissements au lieu de les désactiver (presets/eslint.config.mjs.template).
- [jugement] Tester avec Vitest (`vitest run` exécute une fois, `vitest` surveille) : il lit `vite.config.*`, donc alias et plugins sont repris.
- [jugement] `npm ci` pour des installations reproductibles ; ne pas modifier `package-lock.json` à la main.
