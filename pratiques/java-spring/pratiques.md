---
stack: java-spring
sources:
  - https://docs.spring.io/spring-boot/reference/using/structuring-your-code.html
  - https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html
  - https://github.com/diffplug/spotless/tree/main/plugin-maven
  - https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html
  - https://docs.gradle.org/current/userguide/gradle_wrapper.html
  - https://checkstyle.org/index.html
  - https://docs.spring.io/spring-boot/reference/features/external-config.html
derniere_verification: 2026-11-28
---
## Choix par défaut (projet neuf)
- Build : Maven Wrapper (`./mvnw`), jamais une installation globale ; commiter les fichiers du wrapper
- Formateur : Spotless avec google-java-format (`./mvnw spotless:apply`) ; lint : Checkstyle (`./mvnw checkstyle:check`)
- Tests : JUnit Jupiter via `spring-boot-starter-test` (`./mvnw test`)

## Pratiques
- [jugement] Classe `@SpringBootApplication` dans le paquet racine, au-dessus de tout le reste ; jamais dans le paquet par défaut.
- [jugement] Regrouper le code par fonctionnalité (`customer/`, `order/`), comme dans l'organisation type officielle.
- [jugement] Injection par constructeur (un constructeur unique n'a pas besoin de `@Autowired`).
- [jugement] Configuration typée avec des records `@ConfigurationProperties` plutôt que des `@Value` éparpillés.
- [outil] `./mvnw verify` lance le build et les contrôles de qualité liés à `verify` (Spotless `check`, Checkstyle avec `presets/checkstyle.xml.template`) ; l'équivalent Gradle est `./gradlew check`.
- [outil] Formater avec `./mvnw spotless:apply` (ou `./gradlew spotlessApply`), sans reformater à la main.
- [jugement] Tests : privilégier les tranches de test (`@WebMvcTest`, `@JsonTest`) à `@SpringBootTest` ; ne pas combiner plusieurs tranches.
- [jugement] Remplacer des beans dans les tests avec `@MockitoBean` ou `@MockitoSpyBean` ; utiliser Testcontainers pour l'infrastructure réelle.
- [jugement] Un test `@Transactional` avec `RANDOM_PORT` ou `DEFINED_PORT` n'annule pas le travail fait côté serveur.
- [jugement] Pas de secrets dans `application*.properties` ; les variables d'environnement ont des inconvénients pour les secrets : préférer des secrets montés (`spring.config.import=optional:configtree:/run/secrets/`) ou un gestionnaire de secrets.
