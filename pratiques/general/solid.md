---
theme: solid
sources:
  - https://en.wikipedia.org/wiki/SOLID
  - https://learn.microsoft.com/en-us/archive/blogs/cdndevs/the-solid-principles-explained-with-motivational-posters
derniere_verification: 2026-12-04
---
Les cinq principes de conception de Robert C. Martin (SOLID). Ils s'appliquent aux classes comme aux modules et aux fonctions, pas seulement à l'orienté objet.

## Pratiques
- [jugement] Responsabilité unique : une classe ou un module n'a qu'une raison de changer ; si une modification métier touche plusieurs sujets dans le même fichier, le découper.
- [jugement] Ouvert/fermé : ajouter un comportement par extension (nouvelle implémentation, stratégie) plutôt qu'en modifiant à chaque cas du code éprouvé ; une chaîne de `if`/`elif` sur un type qui grandit en est le signe.
- [jugement] Substitution de Liskov : une sous-classe ou une implémentation doit pouvoir remplacer sa base sans surprise (pas de précondition renforcée, pas d'exception inattendue, pas de méthode « non supportée ») ; une violation de ce principe est une violation latente du principe ouvert/fermé.
- [jugement] Ségrégation des interfaces : plusieurs petites interfaces ciblées plutôt qu'une grosse ; un client ne dépend pas de méthodes qu'il n'utilise pas.
- [jugement] Inversion des dépendances : la logique métier dépend d'abstractions et non des détails (base de données, HTTP, fichiers) ; injecter les dépendances par le constructeur.
- [jugement] Signaux d'un mauvais design : rigidité (un changement en impose beaucoup d'autres), fragilité (un changement casse un endroit sans rapport), immobilité (code impossible à réutiliser), viscosité (le bon geste est plus dur que le contournement).
