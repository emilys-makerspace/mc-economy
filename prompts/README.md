# Economy phase prompts

Stage A groups the core economy phases. Stage B groups corporations and markets. [Shared planning](planning/) and [optional integrations](integrations/README.md) have their own folders.

The table shows implementation status for each phase. Open a phase for its package list, then open a package for its own status, scope and evidence. **Implemented** records delivery of the agreed scope. A10 has qualified partial acceptance, including a pending manual external-client check. [A10 handoff](../.codex/phases/A10/A10-09.md)

| Phase | Required upstream work | Status |
| --- | --- | --- |
| [A1 Foundation](stage-a/A1-foundation/README.md) | Design checkpoint | Implemented |
| [A2 currencies fx](stage-a/A2-currencies-fx/README.md) | A1 | Implemented |
| [A3 accounts identity](stage-a/A3-accounts-identity/README.md) | A1; A2 currency contracts before integration | Implemented |
| [A4 ledger transactions](stage-a/A4-ledger-transactions/README.md) | A1–A3 | Implemented |
| [A5 payments commerce](stage-a/A5-payments-commerce/README.md) | A4 | Implemented |
| [A6 banks, credit and debt](stage-a/A6-credit-debt/README.md) | Verified A1–A5; execute A6 prerequisites in order | Implemented |
| [A7 village banking](stage-a/A7-village-banking/README.md) | Accepted A6; A1 recovery and A5 custody | Implemented |
| [A8 economic simulation](stage-a/A8-economic-simulation/README.md) | A2, A6; A1 clock and A4 accounting | Implemented |
| [A9 basic item valuation](stage-a/A9-item-valuation/README.md) | A2 currency/FX; preceding A8 handoff | Implemented |
| [A10 core integration](stage-a/A10-core-integration/README.md) | A1–A9 | Implemented |
| [B0 player corporations](stage-b/B0-corporations/README.md) | Accepted Stage A banking; before corporate B2/B4 use | Implemented |
| [B1 market registries](stage-b/B1-market-registries/README.md) | A1, A2 | Implemented |
| [B2 brokerage custody](stage-b/B2-brokerage-custody/README.md) | A4, B1 | Approved |
| [B3 prices liquidity](stage-b/B3-prices-liquidity/README.md) | A8, B1; B2 participant custody contracts as needed | Approved |
| [B4 orders settlement](stage-b/B4-orders-settlement/README.md) | B2, B3; approved Stage A core | Approved |
| [B5 international arbitrage](stage-b/B5-international-arbitrage/README.md) | B4 | Approved |
| [B6 margin risk](stage-b/B6-margin-risk/README.md) | A6, B4 | Approved |
| [B7 shorts lending](stage-b/B7-shorts-lending/README.md) | B6 | Approved |
| [B8 advanced markets](stage-b/B8-advanced-markets/README.md) | B5–B7 | Approved |
| [B9 release hardening](stage-b/B9-release-hardening/README.md) | B1–B8 | Approved |
| [Optional integration modules](integrations/README.md) | Core integration APIs and module design decisions | Draft |

## Prompt status

| Status | Meaning |
| --- | --- |
| Draft | Written for review. Approval is pending. |
| Approved | Approved for the stated scope. Execution has yet to start. |
| In progress | Explicitly selected and execution has begun. Record partial delivery or blockers beneath the status. |
| Implemented | The agreed scope was delivered. Link its handoff and identify any limits on verification or acceptance. |

Update the status in the prompt file as soon as it changes. Keep the phase overview, queue and this index consistent with it. A phase with both delivered and outstanding work is in progress. Mark a split parent as an overview and link the children that carry out its work. [Maintenance workflow](../.codex/WORKFLOW.md#prompt-status)

## Scope and evidence

- All 72 Stage B packages were approved on November 17, 2026. B0 and B1 have delivered their 12 packages. B2 through B9 await execution. Select one exact ID after its prerequisites are met. [Stage B package index](planning/B-PACKAGES.md)
- The optional integration implementation plan is **Draft**. Its approved feature requirements are recorded separately. [Integration plans](integrations/README.md)
- The phase sequence uses A7 for village banking, A8 for economic simulation, A9 for item valuation and A10 for core integration. Release checkpoints are A1–A4 for the prototype, A1–A10 for Economy Core Alpha, B1–B4 for Stock Market Alpha, B1–B7 for Beta and B1–B9 for the full release. [Project state and acceptance evidence](../.codex/PROJECT.md)

## Planning references

[Foundation design checkpoint](planning/00-design-foundation.md) · [Historical feature inventory](planning/01-current-feature-inventory.md) · [Feature ownership](planning/02-feature-phase-map.md) · [Foundation decisions](planning/03-decision-register.md) · [Prompt template](planning/04-prompt-template.md) · [Project verification policy](../.codex/VERIFICATION.md)

Keep IDs stable and link their prerequisites. Temporary working drafts can live in ignored `scratch/`. Tax/government, MineColonies-specific features and warfare remain separate future modules.
