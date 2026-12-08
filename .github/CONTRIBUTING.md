# Contributing to Economy

Economy targets Minecraft 1.21.1, NeoForge 21.1.252 and Java 21. Use the checked-in Gradle wrapper with Java 21. Run `./gradlew runClient` for a development client or `./gradlew runServer` for a dedicated server. Use a disposable world when trying changes to storage, recovery or balances.

Follow the [source style guide](../.codex/FORMATTING.md). Keep a pull request focused on one change. Describe what a player, server operator or integration author will observe, and mention any effect on existing worlds or saved data.

For a change under `src/`, select a named test class when it exercises the changed behavior. Include the command and result in the pull request. For documentation or tooling changes, describe how you checked the affected links or commands. The [verification guide](../.codex/VERIFICATION.md) covers runnable package delivery.

## Opening an issue

For a bug report, describe what happened, list the steps to reproduce it, and explain what you expected. Include your Java, Economy and NeoForge versions and any other installed mods. Add relevant context and screenshots when they help show the problem. Follow the [security policy](SECURITY.md) to report a vulnerability privately.

For a feature request, explain who encounters the problem, how your proposed solution would help, and which alternatives you considered. Include any examples, mockups or references that clarify the request.

## Commit messages

Prefer a one-line commit message with a semantic prefix and an imperative summary, such as `docs: clarify server setup`. When a footer is needed, leave a blank line after the subject and add the footer, such as `Closes #123`.

PR merge commits may include a multiline body. For a squash merge, write a fresh semantic subject that summarizes the combined change. Remove any auto-generated list of individual commit messages. Add a body or footer when it provides useful context.

## Pull request requirements

GPG-sign each commit with `git commit -S`. Review begins once every commit in the PR is GPG-signed. For first-time setup, follow GitHub’s guides in order:

1. [Generate a GPG key if you need one](https://docs.github.com/en/authentication/managing-commit-signature-verification/generating-a-new-gpg-key).
2. [Add your public GPG key to your GitHub account](https://docs.github.com/en/authentication/managing-commit-signature-verification/adding-a-gpg-key-to-your-github-account).
3. [Configure Git to use your signing key](https://docs.github.com/en/authentication/managing-commit-signature-verification/telling-git-about-your-signing-key).

Use the [PR template](pull_request_template.md) to describe the change, identify its type and list the specific edits. When applicable, link related issues, attach screenshots and give reviewers numbered steps with the expected result. Complete the author checklist after reviewing your changes for style, obvious errors, test and documentation needs, and new warnings or console errors.

All configured checks must pass before merge. These include code quality, vulnerability scanning, CI/CD and code coverage.

### AI assistance

AI-assisted contributions are more than welcome, whether you used AI for one part of your PR or for the whole change. In the PR’s **AI assistance** section, attach the prompts you used as individual `.txt` files. ZIP archives are not accepted. If you did not use AI, enter `None`.
