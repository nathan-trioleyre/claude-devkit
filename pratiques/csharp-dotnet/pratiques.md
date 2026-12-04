---
stack: csharp-dotnet
sources:
  - https://learn.microsoft.com/en-us/dotnet/core/tools/
  - https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions
  - https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/configuration-files
  - https://learn.microsoft.com/en-us/aspnet/core/
  - https://learn.microsoft.com/en-us/aspnet/core/security/app-secrets
  - https://learn.microsoft.com/en-us/dotnet/core/extensions/logging
  - https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format
  - https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-sln
  - https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references
  - https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection/guidelines
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Paquets : NuGet (`dotnet restore`)
- Formateur : `dotnet format` (`dotnet format --verify-no-changes` en vérification) ; analyseurs Roslyn (`presets/Directory.Build.props.template`, `presets/.globalconfig.template`)
- Build et tests : `dotnet build`, `dotnet test`

## Pratiques
- [jugement] Suivre les conventions de code C# de Microsoft et le `.editorconfig` du dépôt (`dotnet format` applique EditorConfig ; `--verify-no-changes` échoue si des fichiers changeraient).
- [outil] Types référence nullables activés et warnings corrigés : `<Nullable>enable</Nullable>` (presets/Directory.Build.props.template) et `CS8602` (presets/.globalconfig.template).
- [jugement] N'utiliser l'opérateur `!` (null-forgiving) qu'avec parcimonie.
- [jugement] Ne pas bloquer sur du code asynchrone (pas de `.Result` ni `.Wait()` : des fabriques DI asynchrones bloquantes peuvent provoquer un deadlock) ; utiliser `await`.
- [jugement] Injection par constructeur ; éviter les classes ou membres statiques avec état, l'accès statique aux services et le service locator.
- [jugement] `ILogger<T>` avec des modèles de message, jamais d'interpolation de chaînes (`CA2254` le signale) ; `[LoggerMessage]` (génération de source) est souvent préférable pour les performances.
- [jugement] Secrets : user secrets ou variables d'environnement en développement (les user secrets sont réservés au développement et non chiffrés ; les variables d'environnement sont en clair) ; en production, un coffre contrôlé (Azure Key Vault ou équivalent) ; jamais dans les `appsettings*.json` commités.
- [jugement] `dotnet new sln` crée un `.slnx` depuis le SDK .NET 10 (`.sln` en .NET 9 et avant) ; `dotnet sln migrate` convertit un `.sln`.
