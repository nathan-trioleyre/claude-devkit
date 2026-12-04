---
theme: tests
sources:
  - https://martinfowler.com/bliki/TestPyramid.html
  - https://martinfowler.com/articles/practical-test-pyramid.html
  - https://martinfowler.com/articles/2021-test-shapes.html
  - https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html
derniere_verification: 2026-12-04
---
Pratiques de test valables pour toutes les stacks. Les détails d'outillage (pytest, Vitest, JUnit…) sont dans la fiche de chaque stack.

## Pratiques
- [jugement] Équilibrer les tests par granularité (la pyramide des tests) : beaucoup de tests unitaires rapides, moins de tests d'intégration, très peu de tests de bout en bout.
- [jugement] Les tests de bout en bout sont plus lents, plus fragiles et plus coûteux à maintenir que les tests unitaires ou d'intégration : les réserver aux parcours critiques.
- [jugement] Des tests rapides, fiables et spécifiques : un échec doit désigner la cause.
- [jugement] La forme de la suite (pyramide, nid d'abeilles…) compte moins que la rapidité et le déterminisme de ses tests.
- [jugement] Écrire chaque test au plus bas niveau possible : si un test de haut niveau détecte une erreur sans qu'aucun test de niveau inférieur n'échoue, ajouter un test de niveau inférieur.
- [jugement] Tester le comportement observable par l'interface publique, pas les détails d'implémentation ni les méthodes privées.
- [jugement] Structurer chaque test en trois temps : préparer, agir, vérifier.
- [jugement] Couvrir chaque point d'intégration (base de données, système de fichiers, API externe) par des tests d'intégration ciblés, et remplacer les services externes lents ou instables par des doublures dans les autres tests.
- [jugement] Pour un service tiers, vérifier le contrat échangé (tests de contrat) plutôt que d'appeler le vrai service dans chaque test.
