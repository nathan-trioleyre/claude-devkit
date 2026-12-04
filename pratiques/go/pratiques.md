---
stack: go
sources:
  - https://go.dev/doc/effective_go
  - https://go.dev/doc/modules/managing-dependencies
  - https://golangci-lint.run/docs/configuration/file/
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Dépendances : modules Go (`go mod download`, `go mod tidy`)
- Formatage et lint : `gofmt` et `goimports`, `golangci-lint run` et `go vet ./...` (`presets/.golangci.yml.template`)
- Tests : `go test ./...`, tests pilotés par table

## Pratiques
- [outil] Formater avec `gofmt`, jamais à la main : formateurs `gofmt` et `goimports` (presets/.golangci.yml.template).
- [outil] Linter avec `golangci-lint run` et `go vet ./...` (presets/.golangci.yml.template).
- [outil] Erreur retournée en dernière valeur et vérifiée immédiatement, jamais jetée avec `_` : `errcheck`, inclus dans `default: standard` (presets/.golangci.yml.template).
- [jugement] Chemin nominal aligné à gauche : retourner tôt plutôt qu'écrire un `else` après un `return`.
- [jugement] Messages d'erreur qui nomment leur origine (`"image: unknown format"`) ; `panic` seulement pour des états impossibles, jamais dans du code de bibliothèque.
- [jugement] Noms de paquets courts, en minuscules, d'un seul mot ; pas de préfixe `Get` sur les accesseurs ; les interfaces à une méthode se terminent par `-er`.
- [jugement] Petites interfaces définies là où elles sont consommées ; les types les implémentent implicitement.
- [jugement] Partager la mémoire en communiquant : canaux, concurrence bornée par un nombre fixe de workers, et toujours savoir quand une goroutine se termine.
- [jugement] `go mod tidy` après un changement d'imports ; commiter `go.mod` et `go.sum`.
- [jugement] Tests pilotés par table dans des fichiers `*_test.go` à côté du code.
- [jugement] Analyser les dépendances avec `govulncheck ./...` avant les publications.
