# Execute one package

Apply the project-wide [verification policy](VERIFICATION.md) to every module and sub-task. Carry its limits into newly written prompts, templates, module instructions and delegated assignments; do not copy automatic full-suite gates from historical packages.

1. Resolve the user-selected ID; do not load unrelated prompts. Confirm prerequisites using the current project index and actual implementation evidence. Keep design work separate from explicit execution. Mark the selected prompt In progress when execution begins.
2. Establish interfaces and the smallest useful acceptance check using [verification scope](VERIFICATION.md). Use review or existing evidence when sufficient; sub-task completion does not require a test run. When tests add confidence for a specific concern, normally select one to three named classes in at most one invocation. Reuse existing fixtures and unchanged evidence. A prompt's list of test categories is not a requirement to create or run each category. Split oversized upcoming packages at independently verifiable boundaries with explicit dependencies. Execute dependent packages in sequence, one at a time.
3. Delegate substantial independent work under the [project roles](../AGENTS.md#delegation). Spawn at most two subagents per task with the active parent model and explicit ownership, allowed checks and expected results. The parent owns shared interfaces and integration. Designate one owner for sequential Gradle and game checks.
4. Finish scoped checks and stop. Ordinary runnable packages use `build -x test` plus the client task checks. Run the full suite only for an explicit user request or a stated concrete need that narrower checks cannot address; sub-task, phase and release boundaries are not automatic triggers. Do not rerun previous packages' acceptance scenarios without an affected behavior or demonstrated failure. Update the delivered prompt, its queue and the phase status alongside the handoff. Write a short `.codex/phases/<phase-id>/<prompt-id>.md` handoff (aim for one screen): outcome, changed contracts, blockers, and next-package needs. Link to current subsystem architecture and `.codex/phases/<phase-id>/verification/<prompt-id>.md` for evidence. Preserve historical notes and use the root changelog for user-facing releases.
5. Default to one chat per phase; restart at a completed package boundary if the chat becomes cumbersome. Give the next chat the selected prompt ID and current handoff.

## Prompt status

Maintain one standalone status paragraph immediately below the title of each phase overview and package prompt. Use the same labels in queues and the [phase index](../prompts/README.md). A status describes delivery of the scope named in that document. Plan approval records agreement on scope. Execution begins when the user selects the package by ID.

| Event | Status to write in the file | What to record |
| --- | --- | --- |
| A phase or package is drafted | `**Status: Draft**` | Scope under review and pending decisions. Approval of individual requirements alone leaves a draft package at this stage. |
| The user approves the plan | `**Status: Approved**` | Approval date and decision reference. Leave the package here while it awaits execution. |
| Execution starts | `**Status: In progress**` | Selected scope and any outstanding work or blocker. Keep this status through partial delivery. |
| The agreed scope is delivered | `**Status: Implemented**` | Link the handoff and verification evidence. State manual checks, acceptance limits and deliberately deferred items separately. |

Apply the transition in the same change that records the event. Update the package file and its queue row together. When the phase status changes, update its README, phase status displays and the master phase index too. Roll up a phase as In progress once execution starts and until every in-scope package has delivered its agreed outcome. For split packages, label the parent as an overview and link the selectable children. Keep historical approvals dated and identify reference documents by purpose. Before handoff, compare the prompt header with its queue entry and check the evidence link.

## Model and usage

The default orchestrator uses Sol 6.2 at medium effort. See the [role and task assignments](../AGENTS.md#delegation) for specialist settings. An existing chat may retain its model. Match each spawned agent to its active parent model and report unavailable settings before substituting one.

Use **A1-05-01** as the pilot on its next explicit invocation. In its evidence, record elapsed time, rough discovery/implementation/checks/debugging/documentation time (mark overlaps and unknowns), agents used, and actual usage from the dashboard when available. Prior user-reported elapsed times were 9:07, 17:40, 23:01 and 53:24 for A1-01–04; those packages differ in scope and their usage is unknown. Compare comparable work before increasing delegation. Never estimate credits from elapsed minutes alone.

## Standalone integration modules

All third-party compatibility is outside A10 and belongs to [separately installed integration modules](../prompts/integrations/README.md). Core Economy must not bundle or load module adapters, registrations, assets or third-party dependencies. Keep modules independently selectable; extension-specific code/data activates only with its applicable module/requirements, without a mandatory all-extension bundle. A small shared module is allowed only when installed adapters need it and must not become a core dependency.

Use [explicit dependency targets](../prompts/integrations/DEPENDENCIES.md), without modpack naming, moving versions or silent upstream-latest substitution. Separate [extension](../prompts/integrations/EXTENSIONS.md), [item-value](../prompts/integrations/ITEM_VALUES.md) and [wallet](../prompts/integrations/WALLET.md) requirements are retained. Pinned API, storage authority/recovery, module packaging and development-runtime feasibility remain unimplemented/unverified. Module packages inherit the same scoped verification policy; core A10 acceptance and 20-player workload do not require them.
