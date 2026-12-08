# Source formatting

Use Java 21 to run the Gradle wrapper. Apply the configured source formatting with
`./gradlew spotlessApply` and verify it with `./gradlew spotlessCheck`. Gradle’s
`check` task also checks formatting.

- For Java under `src/`, follow [Google Java Style](https://google.github.io/styleguide/javaguide.html).
  Spotless runs the pinned google-java-format formatter over main, test and probe
  sources. It uses two-space indentation and a 100-column target.
- For JSON under `src/`, Spotless uses Gson with two-space indentation and adds a
  final newline. Preserve member order and values when formatting.

For other file types, follow [.editorconfig](../.editorconfig) and the surrounding
file’s conventions. The [Gradle configuration](../build.gradle) defines the formatter
versions and file patterns.
