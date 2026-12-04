---
theme: api
sources:
  - https://opensource.zalando.com/restful-api-guidelines/
  - https://github.com/microsoft/api-guidelines
  - https://www.rfc-editor.org/rfc/rfc9110.html
  - https://www.rfc-editor.org/rfc/rfc9457.html
derniere_verification: 2026-12-04
---
Pratiques pour concevoir une API HTTP. Elles s'appuient sur les guides d'API de Zalando et de Microsoft et sur les RFC 9110 et 9457.

## Pratiques
- [jugement] Viser le niveau 2 du modèle de maturité REST (ressources, verbes HTTP, codes de statut) ; le niveau 3 (HATEOAS) reste optionnel.
- [jugement] Décrire l'API dans un contrat OpenAPI maintenu avec le code (principe « API first »).
- [jugement] Respecter les propriétés des méthodes HTTP : `GET`, `HEAD` et `OPTIONS` sont sûres (sans effet), `PUT` et `DELETE` sont idempotentes, `POST` ne l'est pas par défaut.
- [jugement] Pour une création non idempotente (paiement, commande), accepter une clé d'idempotence (en-tête `Idempotency-Key`) afin qu'un nouvel envoi après un délai dépassé ne crée pas de doublon.
- [jugement] Renvoyer le bon code de statut (4xx pour une erreur du client, 5xx pour une erreur du serveur), jamais un `200` qui porte une erreur dans son corps.
- [jugement] Erreurs au format `application/problem+json` (RFC 9457), avec les champs `type`, `title`, `status`, `detail` et `instance`.
- [jugement] Paginer toute collection, de préférence par curseur plutôt que par décalage (offset) sur les grandes collections.
- [jugement] Pour une opération longue, répondre `202 Accepted` et fournir un moyen de suivre son avancement.
- [jugement] Ne pas casser la compatibilité : versionner l'API de façon explicite pour tout changement incompatible.
- [jugement] Noms de ressources au pluriel, segments d'URL en minuscules séparés par des tirets, et un seul style de nommage des propriétés JSON appliqué partout (Zalando impose `snake_case`).
