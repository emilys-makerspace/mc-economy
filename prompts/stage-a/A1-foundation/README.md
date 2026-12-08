# A1 — Foundation

**Status: Implemented**

All 7 selectable A1 packages were implemented in their recorded scopes. [A1-05-03 handoff](../../../.codex/phases/A1/A1-05-03.md) The one-time reset is complete.

| Package | Prerequisite | Status |
| --- | --- | --- |
| [A1-01](A1-01-scaffold-lifecycle.md) | Design checkpoint | Implemented |
| [A1-02](A1-02-identifiers-storage-migrations.md) | A1-01 | Implemented |
| [A1-03](A1-03-durable-journal-commits.md) | A1-02 | Implemented |
| [A1-04](A1-04-recovery-backup-clock.md) | A1-02, A1-03 | Implemented |
| [A1-05-01](A1-05-01-scheduling-configuration.md) | A1-04 | Implemented |
| [A1-05-02](A1-05-02-diagnostics.md) | A1-05-01 | Implemented |
| [A1-05-03](A1-05-03-foundation-acceptance.md) | A1-05-02 | Implemented |

[A1 execution contract](CONTRACT.md) · [Approved A1-05 requirements](A1-05-requirements.md)

A1 supplies a loadable, durable foundation and test fixtures. Currencies and FX are A2; accounts A3; postings and balances A4; physical payments/commerce A5; simulation A8; markets Stage B.
