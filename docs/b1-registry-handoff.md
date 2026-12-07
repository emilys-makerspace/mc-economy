# B1 registry acceptance

Generation 1 of the private catalog contains 800 listings, 799 securities, 799 share classes and 793 issuers. It takes effect on December 7, 2026 at 12:00 UTC in the disposable world where it was published. A different world needs its own publication. Pin both catalog and rule digests when comparing worlds. [Publication procedure](b1-catalog-release.md)

## Acceptance and decisions

| Coverage | Accepted decision and evidence | Consequence for consumers |
| --- | --- | --- |
| F15 universe and instruments, K01–K02 | The approved 800 ordinary-share listings fill all 18 venue quotas below. The catalog records 791 primary and 9 secondary listings. RAND occupies the Amsterdam slot approved in place of ABN. | Count by permanent typed ID. Each admission consumes one venue slot. |
| F15 original identities and names, K01–K03 | Of 100 originals, 95 retain their active identities. ET, EPD and PAGP remain historical partnerships. FNMA and FMCC have separate historical keys. BLK and SCHW occupy the two approved NYSE slots with independent keys and unavailable seeds. | The 97 preserved or replacement entries plus 703 new entries total 800. Each original has one final disposition. [Disposition manifest](b1-original-dispositions.csv) · [Original data and labels](b1-original-catalog.csv) |
| F15 importer and seed provenance, K04–K05 | 25 listings have an unadjusted regular-session close on November 13, 2026, in USD per whole share. Zero were carried forward. The other 775 have no accepted seed. | The 25 permanent listing IDs in the evidence file are the entire seed-eligible set for this release. Each record includes price, session, currency, unit, source version and extract digest. Exact print times are unknown. The other 775 remain descriptive for price-dependent use. [Per-listing seed evidence](b1-seed-evidence.json) |
| F15 supply, K06 | 280 listings carry dated share observations and 520 record unavailable quantities. | B2 and B3 need separate issuance and custody records before treating shares as game supply. |
| F15 cross-listings, K07 | Seven issuer pairs reconcile to the 14 directed evidence rows below. All 800 listings have unsupported routes. | B5 has no accepted transfer or conversion direction. |
| F06 denomination | Listing currency, rational quote unit, tick and lot rules belong to the captured rule generation. The original ledger separately retains 2025 USD observations and CAD conversions. | Keep contractual units across reporting-currency changes. Capture the FX and denomination revisions for a display projection. [Registry contract](../.codex/B1/architecture/registry.md) · [Historical provenance](b1-seed-review.json) |

### Venue reconciliation

Each count below matches its approved quota. The six Euronext venues total 95.

| Venue | Listings | Venue | Listings | Venue | Listings |
| --- | ---: | --- | ---: | --- | ---: |
| NYSE | 100 | Paris | 30 | Shanghai | 75 |
| Nasdaq | 100 | Amsterdam | 20 | Shenzhen | 50 |
| London | 80 | Milan | 20 | Beijing | 25 |
| Copenhagen | 25 | Brussels | 10 | Hong Kong | 50 |
| Tokyo | 75 | Dublin | 10 | Australia | 50 |
| Toronto | 50 | Lisbon | 5 | New Zealand | 25 |

### Cross-listing inventory for B5

| Hong Kong symbol | Other listing | Identity in generation 1 |
| --- | --- | --- |
| 00005 | London HSBA | Same security and share class. London primary, Hong Kong secondary. |
| 00728 | Shanghai 601728 | Same issuer, distinct securities and classes |
| 00914 | Shanghai 600585 | Same issuer, distinct securities and classes |
| 00981 | Shanghai 688981 | Same issuer, distinct securities and classes |
| 01211 | Shenzhen 002594 | Same issuer, distinct securities and classes |
| 01288 | Shanghai 601288 | Same issuer, distinct securities and classes |
| 02318 | Shanghai 601318 | Same issuer, distinct securities and classes |

The source inventory documents both directions. The rule manifest has zero directed relationship records. At a covered instant, a pair lookup for these listings returns `UNKNOWN_RELATIONSHIP` with empty terms. Even HSBC requires separately accepted transfer authority before moving a position between venues. [Paired source inventory](b1-candidates/relationship-evidence.csv) · [Rule contract](../.codex/B1/architecture/rules.md)

## Downstream contracts

- **B2 custody** can use company, class, security and listing IDs from the accepted generation. Track the underlying HSBC security once and record the venue of available holdings separately. Corporate account access still requires the applicable B0 grant.
- **B3 pricing** can read the 25 dated seeds and the listing's exact units. Read effective venue intervals and dated lot/tick terms at the intended instant. The supplied calendars cover reviewed portions of 2026. Toronto lots are dated to the December 7 session. Missing seed, calendar or rule coverage blocks the affected use. Seeds and dated share counts alone supply neither executable depth nor an executable quote. [Calendar coverage](b1-calendars.md)
- **B5 arbitrage** can consume the pair inventory and directed lookup. X01–X10 settle the game policies. Route-specific authority, exact compatible terms, available custody and finite B4 fills are still prerequisites for execution.

For player-authenticated reads, use `ServerServices.marketRegistry()` on the server thread. Pin the page's generation, rule generation, digests and effective instant throughout an operation. Public results return bounded references. Connected operators can inspect the exact source and rights dossiers by generation and listing ID. Historical lookups preserve the old revision and its units. [Integration example](INTEGRATION_API.md#market-registry) · [Operator diagnostics](SERVER_GUIDE.md#inspecting-a-market-catalog)

The artifact covers the owner's private project. The release records 225 personal-use approvals and 575 owner-directed uses. Owner direction records the project decision without establishing permission from a provider. The release carries its FIGI notice and row-specific rights evidence. Public redistribution clearance for the full catalog remains unresolved. [Release evidence](../.codex/B1/verification/B1-04.md)
