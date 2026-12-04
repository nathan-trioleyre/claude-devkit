---
theme: base-de-donnees
sources:
  - https://www.postgresql.org/docs/current/tutorial-transactions.html
  - https://www.postgresql.org/docs/current/transaction-iso.html
  - https://www.postgresql.org/docs/current/explicit-locking.html
  - https://www.postgresql.org/docs/current/ddl-constraints.html
  - https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html
derniere_verification: 2026-12-04
---
Pratiques pour une base relationnelle. Les exemples suivent la documentation de PostgreSQL ; les principes (atomicité, isolation, contraintes) valent aussi pour les autres bases.

## Pratiques
- [jugement] Les écritures liées d'une même opération métier se font dans une seule transaction : tout est validé (`COMMIT`) ou tout est annulé (`ROLLBACK`), sans commit intermédiaire qui laisserait un état à moitié écrit.
- [jugement] Garder les transactions courtes : les verrous sont tenus jusqu'à la fin de la transaction, donc ne pas appeler de service externe ni attendre l'utilisateur à l'intérieur.
- [jugement] Connaître le niveau d'isolation en vigueur : sous PostgreSQL le défaut est `READ COMMITTED`, où chaque commande voit un nouvel instantané, et `READ UNCOMMITTED` s'y comporte comme `READ COMMITTED`.
- [jugement] Un `SELECT` suivi d'un `UPDATE` sans protection agit sur des données possiblement périmées : verrouiller la ligne lue avec `SELECT ... FOR UPDATE`, ou utiliser `REPEATABLE READ` ou `SERIALIZABLE`.
- [jugement] Choisir `SERIALIZABLE` quand des transactions concurrentes doivent se comporter comme si elles s'exécutaient l'une après l'autre ; l'application doit alors prévoir de relancer les transactions qui échouent sur une erreur de sérialisation.
- [jugement] Prévoir aussi la relance après un blocage mutuel (deadlock) : la base annule l'une des transactions impliquées.
- [jugement] Pour limiter les blocages mutuels, verrouiller plusieurs objets toujours dans le même ordre.
- [jugement] Poser les invariants dans le schéma (`NOT NULL`, `UNIQUE`, `CHECK`, `FOREIGN KEY`) plutôt que seulement dans le code applicatif.
- [jugement] Ne pas garantir l'unicité par un `SELECT` puis un `INSERT` : s'appuyer sur une contrainte `UNIQUE` et gérer l'erreur de violation.
- [jugement] Requêtes toujours paramétrées, jamais de SQL construit par concaténation (voir la fiche de sécurité).
