# Writing a server integration

Economy targets Minecraft 1.21.1, NeoForge 21.1.252 and Java 21. Separate integration mods can consume the authenticated server facades below. Use the [API reference](API_REFERENCE.md) for method signatures, failure codes and threading requirements.

## Corporation API version 1

On the server thread after Economy reaches READY, call `CorporationIntegration.register(server, modContainer, "yourmod:directory", declarations)` from the provider mod's own module. Use your mod ID as the namespace. Keep the returned handle for this server session. Calls return completion stages with detached results. Keep the owner thread free while awaiting them. [Minimal Java consumer](../src/test/java/ca/emilybelnavis/mcmods/economy/example/CorporationIntegrationConsumer.java)

1. Choose a stable external key for the company in your mod. For an existing company, ask the connected founder for the integration UUID and company revision shown by `/economy corp list`, then pass both to `requestBinding`. To register a company, declare `CREATE` and call `requestCreate` with the connected founder and their chosen personal funding account. The founder opens `/economy corp gui` and selects **More options → Connected mods** to review the provider, external key, and exact fee before approving. A committed creation receipt shows the company ID. For ten minutes after submission, the same connected player can recover the original receipt under **Check submitted requests** or with the `/economy corp lookup <token>` command provided in chat.
2. Request a separate founder approval with `requestPermissions`. Supply the company ID, current company revision and the current mandate revision for an active grant. Use zero for the first grant or to request access again after revocation. The founder reviews each new grant, and a later change invalidates that review. Name the requested capabilities and corporate accounts. A replacement specifies the whole new scope. The founder can remove access through **Connected mods → Manage access** even while another proposal is pending, or use `/economy corp revoke <provider> <external-key> <company> <company-revision> <mandate-revision>`. Quote an external key containing a colon in the command.
3. Read effective scope through `permissions`. Use `find` for company details and `accounts` for the approved account balances and endpoint revisions. With payment scope, pass the source and target endpoints to `quote`, then submit the reviewed quote to `pay`. Amounts are native minor units. Keep the operation UUID and reviewed terms. On an unknown outcome use `lookup` with that UUID before issuing further payments. The lookup returns status and code.
4. Call `disable()` when unloading and await completion asynchronously to fence earlier worker work. Register a fresh handle for a new session. Binding and mandate records are world-local. Entering wind-down invalidates grants even if wind-down is subsequently cancelled.

Company identifiers remain stable across renames.

## Banking API version 3

`ca.emilybelnavis.mcmods.economy.api.BankingIntegration` declares `VERSION = 3` and exposes `version()`. The active server's ledger service implements it.

Resolve services on the server thread after Economy reaches READY.

```java
var services = Economy.serverServices(server);
if (services == null || services.state() != ServerServices.State.READY) {
    return;
}
BankingIntegration banking = services.ledger();
if (banking.version() != BankingIntegration.VERSION) {
    return;
}
```

Obtain owner grants from authenticated server context through `PartyAuthorization`. Retain the world and player identity supplied by that grant. Completion stages carry asynchronous results, including explained unavailability or failure. Keep server and generation threads responsive while work completes.

| Entry point | Contract |
| --- | --- |
| `prime(grant)` | Read the legacy global configured policy; no currency is inferred. |
| `prime(grant, currency)` | Read an explicit-currency prime policy, unavailable before activation or during incomplete publication. |
| `primeAt(grant, currency, effectiveMillis)` | Read an explicit-currency policy at a past/current trusted instant. |
| `valuation(grant)` | Read the owner's valuation snapshot with denomination, FX, source revisions and availability. |
| `feeQuote(grant, institution, service, principal)` | Obtain a quote with captured policy, amounts, revisions and expiry. |
| `quoteCreditDraw(grant, token, anchor, generation, funding, amount, purchase)` | Capture a quote from current owner, issued-token and physical-service context. |
| `drawCredit(grant, operation, attempt, request, proof)` | Submit a draw using its sealed admission proof and original operation identity. |
| `creditCheckout(grant, request, proof)` | Supply the existing register COMMIT settlement composer for its captured credit-funded purchase. |
| `collateralCapabilities()` | Report current fixed, variable and secured product availability. |

A quote is a captured observation. Settlement rechecks current ownership, expiry, revisions, eligibility and the required physical proof. Preserve original operation identity across uncertain outcomes and use the existing journal's outcome lookup before another submission. Existing custody handling governs physical cash, cards and goods.

Fixed unsecured lending is available under current policies. Variable and secured lending report `UNSUPPORTED_B6_ADAPTER_REQUIRED`. Trading remains unavailable through the banking facade.

[BankingIntegration source](../src/main/java/ca/emilybelnavis/mcmods/economy/api/BankingIntegration.java), [server authorization](../src/main/java/ca/emilybelnavis/mcmods/economy/foundation/PartyAuthorization.java).

## Trusted overdraft and over-limit authority

`debitAccount(grant, operation, attempt, source, destination, amount, authority)` performs an authenticated same-currency BANK transfer. Choose `Overdrafts.DebitKind.NORMAL`, `PRE_AUTHORIZED`, `INTEGRATION_OVERRIDE` or `BANK_CHARGE` in trusted Java code. Never populate this authority from a player packet. Ordinary debits enforce the small unprotected tolerance or approved protection. `PRE_AUTHORIZED` additionally commits the applicable CAD 49.99 equivalent fee when an unprotected debit would exceed tolerance; `PAD_DECLINED_FEE_CHARGED` means the intended payment did not occur, although its decline fee committed. Both exceptional authorities can exceed the allowance. Ownership, open accounts, valid currencies and checked arithmetic still apply.

Credit callers can use `drawCredit(..., proof, true)` or `creditCheckout(..., proof, true)` to override contractual headroom. Freeze `request.request(true)` into the register's `credit_request` binding for flagged checkout. The flag is part of the canonical journal request; an operation retried with a different flag conflicts. Existing overloads retain ordinary behavior and original canonical bytes. Admission, token, network, arrears, total exposure and advance sublimit checks remain. Extra principal is funded by the issuer's own cash; repayments restore only the original contractual reservation.

`AccountFunds.VERSION` is 2. `availableMinorUnits` and `postedMinorUnits()` can be negative; reserved/restricted categories remain nonnegative. Do not treat unavailable funds as zero or add an overdraft allowance to assets. Negative BANK balances reduce net worth; frozen overdraft collections replace that balance with a separate reconciled liability.

Update both endpoints together when upgrading clients and servers that use banking menus.

## Village banking boundaries

Generated branches expose ordinary authenticated kiosk services. Branches and staff provide physical access and guidance. Customer accounts belong to the existing owner/account services. Losing a building, kiosk, desk or employee preserves account identity, balances and obligations.

`BranchService`, generation publication, hardware bootstrap and staffing coordination are internal server adapters. Their physical leases are issued from current server observations. A branch ID, institution key, entity UUID or saved placement identity identifies a record and supplies no financial authority by itself.

## Economic simulation reads (version 1)

On the authenticated server thread, obtain `Economy.serverServices(server).simulation()`, returning `EconomicSimulationIntegration`. Its `snapshot(grant)` returns an immutable cached optional snapshot (sample time, availability/reason, mode, window coverage, baseline days, FX age, activation, first effective time, handover, revisions, currency policies and source/limit manifest). `history(grant, beforeFinancialDay, limit)` asynchronously returns up to 16 immutable saved selected outcomes using an exclusive financial-day cursor. Obtain a fresh ownership grant through `PartyAuthorization.player`; stale sessions, inspection grants and mismatched worlds do not gain ownership reads. These reads neither observe/advance financial time nor authorize money, items or a trade. A missing cache/sample is unavailable rather than zero coverage.

Operators schedule future policies with the commands in the server guide; clients never send policies, prices, bank authority or SQL callbacks. Trader transport accepts only the currently offered action/value with matching menu/session/revision. Backend `tradeStorage` is trusted maintenance, not public monetary admission. Live monetary work uses the separate economic-current gate and captured revocable server proofs.

`TradePriceSource.EmeraldV1` remains the supported legacy captured source, using original emerald quantities, pinned standard quantities and exact effective FX. Operators can activate reference pricing for individual traders. Reading an item reference value leaves the active source unchanged. Original source epochs, quotes, carry and trade history keep their captured interpretation.

### Cursor-bearing simulation history (version 1)

Use `services.simulationHistory().page(grant, Long.MAX_VALUE, limit)` for API-owned immutable historical entries and an explicit next cursor. Limits are 1–16. An empty Optional means denied ownership/session/world; a present page with no entries means an authorized empty history. Follow `nextBeforeDay()` only when present. Day indices are the original zero-based financial windows, not calendar dates. Entries preserve exact selected amounts, numerator/denominator, original hashes, record version and policy/world/window identities. A selected plan can appear before its basket finishes; history is not publication readiness or monetary authority. Existing `simulation()` signatures remain supported.

The [complete authenticated consumer example](../src/test/java/ca/emilybelnavis/mcmods/economy/examples/SimulationHistoryExample.java) shows how to call `page` from an already authenticated action. Pass a server-thread `stillViewing` predicate for the caller's current menu/session/revision, keep the returned display-abandon action, and call it when that view ends. For another page, reacquire a grant through the example with the returned day cursor. The example routes completion through the server executor and refuses stale player instances, service sessions or worlds.

Never block the server thread. Handle synchronous admission rejection as well as failed stages and typed unavailable values. Abandoning display or canceling a consumer future is not a command rollback or provider-publication cancellation. Read the [completion and failure contract](API_REFERENCE.md#authentication-completion-and-cancellation) before writing a consumer.

<a id="item-reference-reads-version1"></a>

## Item reference reads (version 1)

On the authenticated server thread, obtain `Economy.serverServices(server).itemValuation(server)`. Every read requires a fresh current-session ownership grant from `PartyAuthorization.player`. The returned `ItemValuationIntegration` exposes immutable data; it cannot mint money, qualify assets, select a trade-price source or authorize settlement. Callers retain the separate offer, custody, funding, financial-qualification and settlement checks.

A request supplies `Identity(itemId, canonicalComponents, adapterVersion)`, quantity 1–1,000,000, target currency and either `Current` or `Retained(valuationSnapshot, fxPublication)`. Canonical component JSON is bounded to 64 KiB and preserves array order and supported state. `Current` captures a manifest and one effective FX publication. A retained request requires both saved identities and never substitutes today's FX. `currentCached(grant, request)` accepts only Current and returns a completed value only while its storage epoch and next effective-FX time boundary still prove the captured FX is current; otherwise it starts bounded asynchronous work and returns NOT_READY/PENDING. Other storage work conservatively invalidates this witness. Use `evaluate(grant, request)` for a bounded asynchronous admission-time FX capture and evaluation. Reading does not advance economic time.

READY returns reduced exact unit minor cost for provenance plus published unit/quantity `Money`, captured time, manifest effective time, bounded structured explanation and snapshot/configuration/recipe/provider/algorithm/FX identities. Exact values are not fractional spendable balances. Other statuses retain typed reasons and expose no partial money. Explanation truncation does not change numeric completeness. Invalid or unauthenticated requests reject at admission. Lifecycle readiness, session/thread checks and bounded queues can refuse work.

`history(grant, Optional<UUID> beforeSnapshot, limit)` returns at most 16 immutable publication metadata rows. Its cursor is exclusive and resolved from the retained snapshot's durable publication sequence. Keep returned snapshot and FX IDs with any downstream read-only record that needs reproducibility.

Provider contributions are explicit immutable lifecycle data with authenticated provider identity/revision and registry claims. They may supply bases, exact supported component selectors and opt into supported detached derivation/variant data. Conflicting claims reject the entire candidate even if prices match; a server override remains highest value precedence without concealing conflicts. Registration/removal publishes a new immutable snapshot. No arbitrary callback runs on journal/storage workers. Mod items without a registered contribution remain unavailable even when crafting recipes exist.

### Generic provider registration

Call the provider factory from the contributing loaded mod's own code/module on the server thread. The handle authenticates that module's namespace and is scoped to the current session; passing another provider ID does not grant ownership. All claimed item IDs must already exist in the registry. This example assumes the generic `demo` mod registers its own ore, plate and inlaid-plate items, with a supported ordinary plate recipe. It adds no built-in integration.

```java
import ca.emilybelnavis.mcmods.economy.api.ItemValuationIntegration.*;

var services = Economy.serverServices(server);
var provider = services.itemValuationProvider(server);
var data = new Contribution(
    "demo:prices", "1",
    Set.of("demo:ore", "demo:plate", "demo:inlaid_plate"),
    List.of(new Base("demo:ore", EconomyCurrency.CAD, "2", 1)),
    List.of(), // optional ExactSelector(Identity, Base) entries
    Set.of("demo:plate"), // opt into the captured supported recipe graph
    Map.of("demo:inlaid_plate", new MaterialRule(
        List.of(new Material("demo:plate", 1, 1),
                new Material("minecraft:gold_nugget", 1, 1)), null)),
    Set.of("economy:ordinary-recipes/v1", "economy:component-values/v1")
);
provider.register(data).thenAccept(saved -> {
    // Retain saved.id()/revision(); schedule any game access on the server executor.
});
```

`MaterialRule` is supported detached material-sum data, with an optional positive CAD content amount (`null` means none); it is not executable code. Exact selectors retain full canonical component identity and supply an explicit price for that selected supported state. Derivation opt-ins do not enable arbitrary serializers or callbacks. Publish a changed revision by registering a complete replacement contribution. `provider.remove("demo:prices")` publishes removal; original snapshots and values remain retained. Treat asynchronous failures as a rejected candidate, preserve the prior contribution, and do not infer successful registration from merely constructing the data. Explicit server overrides have highest value precedence.

The ordinary adapter opt-in declares plain consumed material semantics for the provider's claimed items. It enables those IDs as inputs to reviewed vanilla serializer classes without invoking item remainder methods. Do not opt in a returned-container or custom-consumption item. Mod equipment/container behavior is not inferred from its Java class: use a supported exact selector for component-bearing mod states. A plain override cannot strip unknown component state; such a state remains unavailable when its exact selector is suppressed by a server override. Re-register providers each server session after foundation readiness; accepted registrations survive resource reloads in that session, while original durable manifests remain readable after restart/removal. A revision cannot be reused with different data while that provider is registered.

## Trader pricing and source changes

Traders use the original emerald quantities, standard quantities and effective FX until an operator activates reference pricing. A price basis identifies the source UUID, revision, FX publication, currency and exact principal in minor units per standard quantity.

For an activated trader, quotes bind the world, market, item, component identity, source epoch, valuation inputs and FX publication. Reference pricing rounds each goods unit using HALF_UP with a one-minor-unit floor, then multiplies by quantity. It has no accumulating carry. Retired fractional balances remain recorded in their original epochs.

Activation uses `economy:reference-unit/v2` to check the rounded spread for equivalent offers under the captured demand and reputation. Older V1 quotes keep their original interpretation. A resource reload can advance the source for an enabled trader. An uncommitted quote must pass the current source and session checks before settlement. A committed operation keeps its original receipt across a source change. Retain the operation ID for recovery.

The server can refresh up to 63 source scopes at once, retire up to 64 carry keys at a boundary, and scan up to 64 bindings and 32 equivalent offers. The quote and fact size limit is 16 KiB. A complete valuation can still yield an unavailable trade if the offer, component match or spread fails these checks. Native custody retains its original component data. The native adapter supports exact component predicates and omits unreviewed offers, including required-component buybacks. Registering an item value leaves trader activation and financial qualification under their respective authorities.

See the [server guide](SERVER_GUIDE.md#opt-in-reference-price-trader-activation) for operator commands.

## Market registry

Resolve the world service on the server thread and pass the connected player making the request. This example reads the first 16 listings for London at the supplied UTC instant. Each listing carries its contractual currency. The catalog and rule digests on the page identify the exact data used for the result.

```java
var registry = Economy.serverServices(server).marketRegistry();
var request = new MarketRegistryQueries.Request(
    MarketRegistryQueries.Kind.LISTING, null, null, "london", null,
    effectiveMillis, 0, 16, null);
var firstPage = registry.page(player, request);
```

Generation zero selects the release effective at the requested instant. For each subsequent page, copy the request, set its generation to the returned generation and pass its `nextCursor`. A null cursor ends the result set. The server limits pages to 32 rows and 16 KiB. After a server restart, start a fresh search at the saved generation and instant. Changing the audience or query invalidates a cursor.

A listing revision from an explicitly selected older generation reports `RETIRED` once its successor is effective. The same revision reports `ACTIVE` at an instant when that release was current. `SEED_UNAVAILABLE`, `CALENDAR_UNAVAILABLE` and `RULE_UNAVAILABLE` identify gaps independently of that lifecycle status. Preserved historical-only companies have no assigned listing or currency.

To read a directed relationship, pass the returned generation, instant and both permanent listing keys to `registry.relationship(player, generation, effectiveMillis, fromListing, toListing)`. Check its status before using the optional terms. A missing reverse relationship grants no conversion rights. All results are detached reference data.
