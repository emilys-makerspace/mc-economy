# Market catalog coverage

The private reference catalog contains 800 ordinary-share listings on 18 venues. In its first published generation, 791 listings are primary and nine are secondary. Together they represent 799 securities, 799 share classes and 793 issuers. A server operator must publish the rules and catalog in each world that uses them. To compare two worlds, check both the catalog digest and the rule digest. [Publication instructions](publish-catalog.md)

## Available data

| Field | Coverage | How to use it |
| --- | --- | --- |
| Starting price | 25 listings have a verified unadjusted US-dollar close per whole share for the November 13, 2026 session. The other 775 have no verified starting price. | Read the session, currency and unit with the price. A historical close alone cannot establish an executable quote. [Starting price evidence](../../tools/market-catalog/data/b1-seed-evidence.json) |
| Outstanding shares | 280 listings have a dated observation. The remaining 520 report the quantity as unavailable. | Use the observation date when displaying shares. Game holdings and available trading volume require separate records. |
| Units and trading hours | Each listing uses the currency, quote unit, tick and lot rules of its published rule generation. | Look up rules at the intended instant. Toronto board lots are dated to the December 7, 2026 session. [Exchange calendar coverage](exchange-calendars.md) |
| Historical identities | Of the original 100 entries, 95 keep their active identities. ET, EPD and PAGP remain historical partnerships. FNMA and FMCC retain historical keys. Their NYSE replacements, BLK and SCHW, have independent keys and unavailable starting prices. | Resolve listings by permanent ID. [Original entries](../../tools/market-catalog/data/b1-original-catalog.csv) · [Disposition of each entry](../../tools/market-catalog/data/b1-original-dispositions.csv) |

## Listings by venue

| Venue | Listings | Venue | Listings | Venue | Listings |
| --- | ---: | --- | ---: | --- | ---: |
| NYSE | 100 | Paris | 30 | Shanghai | 75 |
| Nasdaq | 100 | Amsterdam | 20 | Shenzhen | 50 |
| London | 80 | Milan | 20 | Beijing | 25 |
| Copenhagen | 25 | Brussels | 10 | Hong Kong | 50 |
| Tokyo | 75 | Dublin | 10 | Australia | 50 |
| Toronto | 50 | Lisbon | 5 | New Zealand | 25 |

## Listings that share an issuer

| Hong Kong symbol | Other listing | Identity in generation 1 |
| --- | --- | --- |
| 00005 | London HSBA | Same security and share class. London primary, Hong Kong secondary. |
| 00728 | Shanghai 601728 | Same issuer, distinct securities and classes |
| 00914 | Shanghai 600585 | Same issuer, distinct securities and classes |
| 00981 | Shanghai 688981 | Same issuer, distinct securities and classes |
| 01211 | Shenzhen 002594 | Same issuer, distinct securities and classes |
| 01288 | Shanghai 601288 | Same issuer, distinct securities and classes |
| 02318 | Shanghai 601318 | Same issuer, distinct securities and classes |

The catalog identifies seven pairs that share an issuer. Even the two HSBC listings, which represent the same security and share class, have no approved transfer route. A directed lookup at a covered instant returns `UNKNOWN_RELATIONSHIP` with empty terms. [Paired listing evidence](../../tools/market-catalog/data/candidates/relationship-evidence.csv)

## Looking up a listing

Operators can inspect the source and rights dossiers by generation and permanent listing ID. Integration mods can use `ServerServices.marketRegistry()` on the server thread for player-authenticated reads. Pin the catalog generation, rule generation, digests and effective instant across paged requests. Historical lookups retain the units of the selected revision. [Operator commands](../SERVER_GUIDE.md#inspecting-a-market-catalog) · [Integration example](../INTEGRATION_API.md#market-registry)

The private catalog records 225 personal-use approvals and 575 owner-directed uses. An owner-directed use records a local decision. Public redistribution clearance for the full catalog remains unresolved. Retain the FIGI notice and the rights evidence for each listing. [Source data and notices](../../tools/market-catalog/data/candidates/README.md)
