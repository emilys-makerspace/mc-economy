# B0 — Player corporations

**Status: Implemented**

Implemented 2026-11-18. [Package handoffs](EXECUTION.md). Players can create companies, open corporate accounts and use corporate payments/transfers; other mods get a supported extension API. The user chose one owner plus appointed managers, with corporate credit later.

[Scope and package contract](CONTRACT.md) · [Six implemented packages](EXECUTION.md) · [Shared Stage B contract](../../planning/B-SHARED.md) · [Open decisions](../../planning/B-DECISIONS.md)

B0 can ship independently after accepted Stage A banking; B2 corporate brokerage needs B0 first. It does not issue/list player company shares or bundle specific integrations. Implementation requires explicit package selection; planning runs no builds/tests/game/assets/migrations. Preserve worlds/backups and inherit [verification policy](../../../.codex/VERIFICATION.md) for every sub-task.

Approved follow-up: incorporation costs CAD 500 or equivalent, with unlimited corporations per player. Approved C01–C08 now supply funding/FX consent, naming, corporate product eligibility, authority and lifecycle policies; source/ordinary-fee feasibility remains for B0-01.

Approved access: company selector at existing bank kiosks; no separate corporate terminal.

Approved account limit: four bank accounts per corporation, independent of personal accounts and following each bank’s existing currency rules.

[Approved corporation policies](POLICY-REVIEW.md) records C01–C08 approved by the user on 2026-11-13; implementation is recorded in the [package handoffs](EXECUTION.md).

Next package for explicit selection: [B0-01 source and authority checkpoint](B0-01.md). Policy approval does not select or execute it.
