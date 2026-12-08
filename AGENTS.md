# Project instructions

- Pin Minecraft 1.21.1, NeoForge 21.1.252 and Java 21.
- Keep working `runClient` and `runServer` tasks, register the mod's main source set, and include required development runtime dependencies.
- For an ordinary runnable package delivery, run `./gradlew build -x test`, `./gradlew help --task runClient`, and `./gradlew runClient --dry-run` once, plus at most one focused test invocation where useful. Run the full suite only for a concrete need that focused checks cannot address, or an explicit user request; completing a sub-task, phase or release does not automatically require it. See [.codex/VERIFICATION.md](.codex/VERIFICATION.md).
- Keep code readable and assets original or appropriately licensed. Provide an API for separate integration mods; add specific integrations only on request.
- Keep README user-facing. Preserve the root changelog; update it for usable releases and user-facing release changes, not routine internal tasks.
- During private alpha, use the current issued-card catalog. The first public release establishes the compatibility baseline for issued cards.
- The one-time reset is complete. Preserve existing code, worlds and backups.

## Context and execution

- Exclude `ROADMAP.md`, `prompts/`, caches, outputs, logs and worlds from routine discovery. Git tracking does not make prompts active instructions. Use scoped `rg --files` / `rg -l` and targeted reads; avoid repeated reads of unchanged material.
- `ROADMAP.md` is public, human-facing planning material. Do not open, search, summarize or follow links into it unless the user explicitly requests work on the roadmap. Exclude it from broad searches with `-g '!ROADMAP.md'`; a README link does not authorize reading it. Use `.codex/PROJECT.md` and the selected package contracts for implementation scope; roadmap entries never authorize execution.
- For explicit prompt work, resolve only the selected ID and its stated prerequisites/references; do not ingest the rest of the folder. Reading a prompt does not authorize execution. Implement only the explicitly invoked package; verify and hand off before starting its dependents.
- Maintain a current status in each phase and package prompt. On drafting, approval, execution start and delivery, update the prompt itself and synchronize its queue and phase index using the [prompt status workflow](.codex/WORKFLOW.md#prompt-status).
- Use [.codex/PROJECT.md](.codex/PROJECT.md) for current state and subsystem links, and [.codex/WORKFLOW.md](.codex/WORKFLOW.md) for package boundaries, handoffs and timing. Use a fresh chat at phase boundaries or after a completed package if needed.

## Delegation

Use the orchestrator for delegation, dependency ordering, shared contracts and final integration. Routine work stays with the parent. For substantial independent work, spawn at most two subagents per task, both using the active parent’s exact model. Only the parent delegates. Select a named role when its model matches the parent. For a different specialty, assign its responsibilities to a model-inheriting agent. Give each agent explicit file ownership or a read-only question, acceptance criteria and allowed checks. One owner runs Gradle and game tasks sequentially.

| Role | Model | Effort | Responsibility |
| --- | --- | --- | --- |
| orchestrator | gpt-6.2-sol | medium | Delegation and dependency management |
| architect | gpt-6.2-astra | medium | Research and architecture planning |
| developer | gpt-6.2-sol | high | Implementation and debugging |
| test_engineer | gpt-6.2-sol | medium | Test generation |
| reviewer | gpt-6.2-astra | medium | Code and security review |
| technical_writer | gpt-6.1-terra | high | Documentation |
| executor | gpt-6-luna | medium | Linting and test execution |

For task-specific sessions, use Terra high for UI implementation, Terra medium for general documentation, Luna low for linting alone and Luna medium for commit messages. The named technical writer and executor use the efforts in the table. Report unavailable models before substituting one.

## Commit messages

Prefer a one-line commit message with a semantic prefix and an imperative summary, such as `docs: clarify server setup`. When a footer is needed, leave a blank line after the subject and add the footer, such as `Closes #123`.

PR merge commits may include a multiline body. For a squash merge, write a fresh semantic subject that summarizes the combined change. Remove any auto-generated list of individual commit messages. Add a body or footer when it provides useful context.

## Code Review Rules

- Limit Codex code reviews, including security and delegated reviews, to changes under the repository-root `src/` directory. For pull requests, run `git diff <base>...HEAD -- src/` from the repository root and review only that diff. Skip the review if it is empty.
- Report every P0, P1 and P2 finding in scope unless the requester explicitly specifies a different priority threshold.

## Verification scope

- These rules apply project-wide to every current and future module, phase, package and sub-task, including delegated work. Carry them into new prompts, templates, module instructions and worker assignments. Do not reintroduce automatic test runs or full-suite completion gates in those files; older conflicting checklists are superseded.
- Scope tests, coverage and CI checks to the repository-root `src/` directory. Skip them when the change is confined to files outside `src/`, including Python tools, scripts, documentation or configuration.
- For routine source changes, run at most one targeted check if it adds confidence.
- Select named test classes for changed behavior; do not run whole packages or the full suite for each sub-task. Reuse prior evidence for unchanged behavior.
- Run tests sparingly. No test run is required merely to mark a sub-task complete. Before a full-suite run, state the concrete reason and why narrower checks are insufficient.
- Add tests only for meaningful behavior or a concrete regression. Prefer existing real-service/SQLite fixtures; do not add mock-heavy tests, implementation-mirroring assertions or duplicate coverage to satisfy a checklist.
- Run required delivery checks once. If a check fails, fix the issue and rerun only the affected check. Historical package commands and broad prompt checklists do not override this scope.
