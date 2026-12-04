---
stack: vue
sources:
  - https://vuejs.org/guide/scaling-up/tooling.html
  - https://vuejs.org/guide/essentials/reactivity-fundamentals.html
  - https://eslint.vuejs.org/user-guide/
  - https://vite.dev/guide/
  - https://vite.dev/guide/env-and-mode
  - https://vitest.dev/guide/
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Gestionnaire de paquets : `npm` (`npm ci`, lockfile commité) ; création : `npm create vue@latest`
- Linter : `eslint` avec `eslint-plugin-vue` (`presets/eslint.config.mjs.template`) ; formateur : `prettier`
- Vérification des types : `vue-tsc` ; tests : `vitest`

## Pratiques
- [jugement] Construire avec Vite et des composants monofichiers en `<script setup lang="ts">`.
- [jugement] `ref()` comme API réactive principale ; `reactive()` ne contient que des objets et perd sa réactivité s'il est remplacé ou déstructuré.
- [jugement] Vérifier les types avec `vue-tsc` (une enveloppe de `tsc` qui comprend les composants monofichiers ; documenté en `vue-tsc --noEmit`, les scripts de create-vue utilisent `vue-tsc --build`).
- [outil] ESLint sur la configuration `flat/recommended` d'`eslint-plugin-vue` ; avec TypeScript, régler `parserOptions.parser` (et non `parser`) sur le parseur TS (presets/eslint.config.mjs.template).
- [outil] Noms de composants à plusieurs mots, `key` unique sur chaque `v-for`, jamais de `v-if` sur le même élément qu'un `v-for` : règles `vue/multi-word-component-names`, `vue/require-v-for-key` et `vue/no-use-v-if-with-v-for` (flat/recommended, presets/eslint.config.mjs.template).
- [jugement] Déclarer les props et les emits avec des types (`defineProps`, `defineEmits`) ; ne pas muter les props.
- [jugement] Seules les variables préfixées `VITE_` atteignent le client (`import.meta.env`) et sont figées au build : jamais de secrets dedans.
- [jugement] Tester avec Vitest (`vitest run` exécute une fois) : il lit `vite.config.*`, donc plugins et configuration Vite sont repris.
- [jugement] `npm ci` pour des installations reproductibles ; ne pas modifier `package-lock.json` à la main.
