---
stack: php
sources:
  - https://getcomposer.org/doc/03-cli.md
  - https://laravel.com/docs/pint
  - https://github.com/PHP-CS-Fixer/PHP-CS-Fixer/blob/master/doc/usage.rst
  - https://phpstan.org/config-reference
  - https://docs.phpunit.de/en/12.0/textui.html
  - https://www.php.net/manual/en/language.types.declarations.php
  - https://www.php-fig.org/per/coding-style/
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Dépendances : Composer (`composer install`, jamais de versions modifiées à la main)
- Formateur : Laravel Pint avec le preset `per` (`presets/pint.json.template`) ; analyse statique : PHPStan niveau 6 (`presets/phpstan.neon.dist.template`)
- Tests : PHPUnit (`vendor/bin/phpunit`)

## Pratiques
- [jugement] Commiter `composer.json` et `composer.lock` ; installer avec `composer install` (reproductible) et changer les versions avec `composer require` ou `update`, jamais à la main.
- [jugement] Lancer `composer validate --strict` avant de commiter un changement de manifeste et `composer audit` avant les publications.
- [jugement] Commencer chaque fichier par `declare(strict_types=1);` juste après `<?php` (la directive s'applique par fichier, aux appels qu'il émet).
- [outil] Suivre PER Coding Style (successeur de PSR-12) : indentation de 4 espaces, `declare` avant le namespace ; Pint ou PHP-CS-Fixer l'applique (preset `per`, presets/pint.json.template).
- [jugement] Autoloading PSR-4 depuis `composer.json` ; pas de `require` ni `include` de classes.
- [outil] PHPStan au niveau configuré dans `phpstan.neon*`, à relever progressivement, sans mettre en baseline les nouvelles erreurs : `level: 6` (presets/phpstan.neon.dist.template).
- [outil] N'analyser que le code écrit (`src`, `tests`), pas `vendor/` : clé `paths` de PHPStan (presets/phpstan.neon.dist.template).
- [jugement] Tests dans `tests/`, lancés avec `vendor/bin/phpunit` (ou Pest si le projet l'utilise) ; `--filter <nom>` pour un seul test.
- [jugement] Ne jamais commiter `.env` ni de secrets ; lire la configuration depuis l'environnement.
