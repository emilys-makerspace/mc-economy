# B1 — Market registries — package queue

**Status: Implemented**

Prepared 2026-11-13. The packages were [approved on 2026-11-17](../../planning/B-PACKAGES.md) and require explicit selection by ID. B1-01 through B1-06 have completed their recorded scopes. The [phase handoff](../../../docs/markets/catalog-coverage.md) records the accepted private release, pricing coverage and downstream limits. [Contract](CONTRACT.md) · [Shared rules](../../planning/B-SHARED.md) · [Decisions](../../planning/B-DECISIONS.md).

| Package | Outcome | Prerequisite / decision gate | Status | Delivery evidence |
| --- | --- | --- | --- | --- |
| [B1-01](B1-01.md) | Entity, source and compatibility checkpoint | Accepted A1/A2 and current Stage A state; BD01 known-source inventory | Implemented | [Completed in source/document scope](../../../.codex/phases/B1/B1-01.md) |
| [B1-02](B1-02.md) | Exchange rules and instrument relationships | B1-01; approved BD02/T01–T07 policies with sourced calendar coverage and approved relationship/unit policy | Implemented | [Completed within sourced coverage](../../../.codex/phases/B1/B1-02.md) |
| [B1-03](B1-03.md) | Original catalog preservation and seed provenance | B1-01; BD01 row/source/license review for supplied material | Implemented | [Prepared within documented seed coverage](../../../.codex/phases/B1/B1-03.md) |
| [B1-04](B1-04.md) | Reviewed 800-listing release and activation | B1-02 and B1-03; BD01 approved row-level manifest/replacements/licenses | Implemented | [Completed for the owner’s private catalog. All 800 listings published and verified after restart in disposable SQLite](../../../.codex/phases/B1/B1-04.md) |
| [B1-05](B1-05.md) | Bounded registry queries and diagnostics | B1-04; B1-01 frozen query and publication contract | Implemented | [Completed. Published registry reads and audited diagnostics](../../../.codex/phases/B1/B1-05.md) |
| [B1-06](B1-06.md) | Registry acceptance and downstream handoff | B1-05 and recorded B1-01–04 outcomes | Implemented | [Completed for the private release](../../../.codex/phases/B1/B1-06.md) |

Finish and hand off each selected package before a dependent starts. Prerequisites mean accepted contracts/evidence in their recorded scope, not automatic reruns. Drafting requires no Gradle/tests/game. Apply the shared verification policy to every sub-task.
