# Roadmap

Economy's delivered milestones and planned features. Future scope and order may change as systems are built and playtested.

## Stage A — Core economy

Stage A implementation is complete. See the [README](README.md) to get started with the alpha and the [changelog](CHANGELOG.md) for delivered changes.

### A1–A6 — Banking and commerce foundation

The alpha includes multiple currencies, bank accounts, physical cash, player shops, bank-branded terminals, issued cards, fixed unsecured loans, credit reporting, collections and optional automatic payments.

### A7 — Village banking

New eligible vanilla villages can generate staffed bank branches. Branches have native-currency ATMs, branded service kiosks and a banker desk. Existing narrow kiosks can be upgraded when space and support allow. Difficult terrain can leave a branch pending, and explored villages are preserved.

### A8 — Economic simulation

Monetary villager and wandering-trader commerce contributes to observed economic activity. Exchange rates and currency-specific loan prime update on a 20-minute schedule after activation. Existing fixed-rate loans retain their agreed terms.

### A9 — Basic item valuation

Versioned reference values combine configured base values and item overrides with costs derived from supported recipes. Server integrations can read values and provenance through the valuation API. Operators can opt supported villager and wandering-trader offers into reference pricing.

### A10 — Core integration

Core integration delivered localized banking navigation, transaction history and review screens, with layouts down to a 320×240 logical GUI viewport. Acceptance covered two authenticated local clients, reconnect recovery, a linked debt lifecycle and a complete-world backup restore. External-client verification remains pending. See the [server guide](docs/SERVER_GUIDE.md#operational-reference-measurements) for the scope of the reference workload.

## Stage B — Corporations and markets

### Delivered in the private alpha

- **B0 · Player corporations.** Founders can register companies, appoint managers, open corporate accounts, make payments and authorize integration mods. The corporation office and bound kiosks expose these workflows.
- **B1 · Market registries.** Operators can publish versioned venue calendars, trading rules and listing catalogs. Integrations can look up published listings and revisions. The private reference catalog covers 800 listings across 18 venues. Verified starting prices cover 25 listings, and cross-venue routes are still pending. [Registry handoff](docs/markets/catalog-coverage.md)

### Planned work

| Phase | Scope |
| --- | --- |
| B2 · Brokerage and custody | Track securities holdings and value portfolios for net worth and banking qualification. |
| B3 · Prices and liquidity | Establish market prices and liquidity for trading. |
| B4 · Orders and settlement | Accept orders and settle holdings, cash and trading fees together. |
| B5 · International arbitrage | Connect eligible listings across venues once trading and route data are available. |
| B6 · Margin and risk | Support borrowing against eligible assets and account for changing collateral values. |
| B7 · Short selling and securities lending | Add stock borrowing and short positions on top of the margin system. |
| B8 · Advanced markets | Expand issuer actions, indices, market news, stops and trading halts. |
| B9 · Release hardening | Verify the integrated market workflows and prepare operator guidance for release. |

Brokerage custody and pricing come before order execution. Release dates remain open.
