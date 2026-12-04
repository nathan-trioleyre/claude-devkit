---
stack: rust
sources:
  - https://doc.rust-lang.org/cargo/
  - https://doc.rust-lang.org/clippy/
  - https://rust-lang.github.io/rustfmt/
  - https://doc.rust-lang.org/clippy/usage.html
  - https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html
  - https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html
  - https://doc.rust-lang.org/book/ch11-03-test-organization.html
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Gestionnaire de paquets : `cargo` (`cargo add`, `Cargo.lock` commité en cas de doute)
- Formateur : `cargo fmt` (`presets/rustfmt.toml.template`) ; lint : `cargo clippy` (`presets/clippy.toml.template`)
- Tests : `cargo test --workspace`

## Pratiques
- [outil] Avant de conclure, lancer fmt, clippy et les tests sur tout le workspace (`--workspace`) en échouant sur les warnings (Cargo 1.97+ : `build.warnings = "deny"` ; avant : `-D warnings`, qui invalide les caches de build).
- [jugement] Commiter `Cargo.lock` en cas de doute (builds déterministes) ; utiliser `cargo add` plutôt qu'éditer les versions à la main.
- [jugement] Retourner `Result` par défaut et propager avec `?` ; `.unwrap()` et `.expect()` sont acceptables dans les tests et prototypes, sinon seulement pour des erreurs prouvées impossibles (l'expliquer dans le message de `expect`).
- [jugement] Garder les blocs `unsafe` petits, les envelopper dans une abstraction sûre et documenter chacun par un commentaire `// SAFETY:`.
- [jugement] Préférer l'emprunt (`&T`, `&str`, `&[T]`) à la prise de possession ou au clone, sauf si la possession est nécessaire.
- [jugement] Tests unitaires dans `#[cfg(test)] mod tests` à côté du code, tests d'intégration sous `tests/`.
