# B0 package queue

**Status: Implemented**

[B0-01 handoff](../../../.codex/phases/B0/B0-01.md) completed 2026-11-18. [B0-02 founder registration and lifecycle](../../../.codex/phases/B0/B0-02.md) completed 2026-11-18. [B0-03 manager authorization](../../../.codex/phases/B0/B0-03.md) completed 2026-11-18. [B0-04 corporate banking](../../../.codex/phases/B0/B0-04.md) completed 2026-11-18. [B0-05 corporation integration API](../../../.codex/phases/B0/B0-05.md) completed 2026-11-18. [B0-06 player workflows](../../../.codex/phases/B0/B0-06.md) delivered the founder commands and kiosk forms on 2026-11-18. [C01–C08](POLICY-REVIEW.md) govern initial corporate policy. [Phase contract](CONTRACT.md) · [Stage B shared contract](../../planning/B-SHARED.md) · [decision register](../../planning/B-DECISIONS.md)

| Package | Outcome | Prerequisites | Status | Delivery evidence |
| --- | --- | --- | --- | --- |
| [B0-01](B0-01.md) | Corporate source and authority checkpoint | Current accepted Stage A accounts, identity, institutions, overdrafts, API and database-upgrade contracts; BD10 scope answers | Implemented | Source checkpoint complete |
| [B0-02](B0-02.md) | Corporation registration and lifecycle | B0-01; approved BD10 name/funding rules; CAD 500 equivalent and unlimited company count settled | Implemented | Founder service verified in recorded scope |
| [B0-03](B0-03.md) | Manager capabilities and delegated authorization | B0-02; approved BD10 manager capability/scoping rules | Implemented | Verified in founder-service and guarded journal scope |
| [B0-04](B0-04.md) | Corporate banking and atomic payments | B0-03; accepted Stage A banking/FX/posting seams; approved BD10 bank/account/access policies | Implemented | Verified in recorded server and SQLite scope |
| [B0-05](B0-05.md) | Corporation extension facade and integration bindings | B0-04; approved BD10 API registration/capability rules | Implemented | Verified with SQLite, consumer compilation and package build |
| [B0-06](B0-06.md) | Corporate workflows and bounded acceptance | B0-05; accepted corporate rules and native interface plan | Implemented | Delivered with bounded integrated-client verification |

Source/checkpoint packages are bounded source/document work; completion does not automatically run Gradle/tests/game. Implementation and acceptance follow [project verification scope](../../../.codex/VERIFICATION.md), reusing unchanged evidence and with no full-suite completion gate. One owner runs necessary delivery checks sequentially. Each selected package hands off and stops before dependents.
