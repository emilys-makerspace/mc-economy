# Contributing to Economy

Economy targets Minecraft 1.21.1, NeoForge 21.1.252 and Java 21. Use the checked-in Gradle wrapper with Java 21. Run `./gradlew runClient` for a development client or `./gradlew runServer` for a dedicated server. Use a disposable world when trying changes to storage, recovery or balances.

Follow the [source style guide](../.codex/FORMATTING.md). Keep a pull request focused on one change. Describe what a player, server operator or integration author will observe, and mention any effect on existing worlds or saved data.

For a change under `src/`, select a named test class when it exercises the changed behavior. Include the command and result in the pull request. For documentation or tooling changes, describe how you checked the affected links or commands. The [verification guide](../.codex/VERIFICATION.md) covers runnable package delivery.

Use the issue templates for bugs and feature requests. Follow the [security policy](SECURITY.md) to report a vulnerability privately.

Write commit messages on one line with a semantic prefix and an imperative summary, for example `docs: clarify server setup` or `fix(banking): preserve the original receipt`.
