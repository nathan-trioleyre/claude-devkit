---
theme: securite
sources:
  - https://owasp.org/Top10/2021/A01_2021-Broken_Access_Control/
  - https://owasp.org/Top10/2021/A03_2021-Injection/
  - https://owasp.org/Top10/2021/A06_2021-Vulnerable_and_Outdated_Components/
  - https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html
  - https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
  - https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
  - https://github.com/gitleaks/gitleaks
derniere_verification: 2026-12-04
---
Pratiques de sécurité applicative valables pour toutes les stacks, tirées de l'OWASP Top 10 (édition 2021) et des fiches pratiques de l'OWASP.

## Pratiques
- [jugement] Séparer les données des commandes : requêtes paramétrées (ou ORM) pour le SQL, jamais de requête, de commande système ou de filtre construit par concaténation avec une entrée utilisateur (A03:2021 Injection).
- [jugement] Une procédure stockée qui construit du SQL dynamique reste vulnérable : paramétrer ce SQL dynamique avec des variables liées.
- [jugement] N'échapper les caractères spéciaux d'une requête dynamique qu'en dernier recours : c'est fragile et l'OWASP le déconseille ; limiter aussi le volume renvoyé (`LIMIT`) pour réduire l'exposition en cas d'injection.
- [jugement] Valider côté serveur toutes les données fournies par l'utilisateur (type, longueur, format) ; la validation côté client n'est qu'un confort.
- [jugement] Contrôle d'accès refusé par défaut, sauf pour les ressources publiques, et vérifié côté serveur à chaque requête ; ne jamais se fier à un identifiant ou à un rôle envoyé par le client (A01:2021).
- [jugement] Le modèle de contrôle d'accès impose la propriété des enregistrements : un utilisateur ne lit ni ne modifie que les siens.
- [jugement] Limiter le débit des API et des contrôleurs pour réduire l'impact des outils automatisés, et journaliser les échecs de contrôle d'accès avec une alerte si nécessaire.
- [jugement] Stocker les mots de passe avec Argon2id (au minimum m=19456 soit 19 Mio, t=2, p=1), à défaut scrypt, puis PBKDF2 si la conformité FIPS-140 l'exige ; bcrypt seulement pour un système existant.
- [jugement] Un éventuel poivre (pepper) se range dans un coffre de secrets ou un HSM, et se remplace en cas de compromission.
- [jugement] Secrets (clés, jetons, mots de passe) lus depuis l'environnement ou un gestionnaire de secrets, jamais écrits dans le code ni dans des fichiers de configuration commités.
- [jugement] Moindre privilège pour les secrets : chaque service n'accède qu'à ceux dont il a besoin ; les renouveler régulièrement et les révoquer dès qu'ils ont fuité.
- [outil] Détecter les secrets commités avec `gitleaks` en pre-commit et en intégration continue.
- [outil] Scanner les dépendances à chaque livraison (`pip-audit`, `npm audit`, `composer audit`, `govulncheck ./...`) et mettre à jour les composants vulnérables (A06:2021).
