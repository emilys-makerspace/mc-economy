# Review and publish a market catalog

## Operator commands

Place the release file at `config/economy-market-catalog.txt`. A connected operator runs `/economy market-catalog review` to verify the evidence, release digest, applicable rule generation and predecessor. Use the resulting `/economy market-catalog publish <digest> <previousCatalogGeneration> <ruleGeneration> <operationUuid> <reason>` command. Retrying the same operation recovers its result. Use `/economy market-catalog receipt <operationUuid>` after reconnecting. Successful publication schedules visibility at the reviewed UTC effective time. Earlier generations remain readable.

## Release file format

A release file describes an operator-reviewed generation for the approved 800 venue-symbol pairs. The private [candidate report](../../tools/market-catalog/data/candidates/README.md) records the evidence for the private release. The publication input contains one header and 800 listing records. The file uses printable ASCII, one record per line and at most 4,096 bytes per record. All dates use ISO calendar dates. Labels use unpadded URL-safe Base64 of UTF-8 text. Each label contains 1–512 UTF-8 bytes and must exclude control characters and outer whitespace.

```text
RELEASE|1|ruleDigest|effectiveMillis|sourceRevisionDigest|policyRevisionDigest|reviewerKey
LIST|venue|symbol|listingId|securityId|shareClassId|companyId|listingFigi|shareClassFigi|issuerLabel|displayLabel|industryLabel|role|currency|unitNumerator|unitDenominator|tickRule|venueLot|outstandingShares|sharesAsOf|seedStatus|regularClose|sessionDate|adjustmentBasis|routeDisposition|sourceDossierURL|sourceDossierDigest|rightsDossierURL|rightsDossierDigest|rightsStatus|identityDisposition
```

## Preparing the records

- Use SHA-256 in lowercase hexadecimal for every digest. The header pins the complete rule snapshot, the source revision and the reviewed catalog policy revision. Record a permanent reviewer key and the effective UTC epoch millisecond. Permanent keys start with a lowercase ASCII letter and contain up to 64 lowercase letters, digits, underscores and hyphens.
- Copy the approved venue and literal symbol. Record distinct typed keys for listing, security, class and issuer. Use `PRESERVED` for the 97 preserved or replacement identities from the original roster, including BLK and SCHW. Use `NEW` for other slots. Preserve the historical game names, keys, available seed units, closes and sessions. The validator compares the approved venue-symbol and FIGI pair sets with their reviewed digests. It enforces the seven previously reconciled pairs, including HSBC’s London primary and Hong Kong secondary admission.
- Provide the real issuer, game label and reviewed industry classification in the three encoded label columns. Set the admission role to `PRIMARY` or `SECONDARY`. Each security may have at most one primary in this roster. Use the approved share class and venue FIGIs for the specific listing.
- Use a registered currency and a reduced positive fraction for the quote unit in major currency units. The tick rule and venue lot must exactly match the listing’s active rule at the catalog effective time. Whole quantities and epoch milliseconds use canonical nonnegative base-ten integers within signed 64-bit bounds. When an outstanding-share figure is available, record the class-specific quantity and its actual observation date. A missing quantity is `UNAVAILABLE|-`.
- Use `PRICED` for the venue’s regular-session close on 2026-11-13, or `CARRIED_FORWARD` for a verified earlier eligible session. Include a positive canonical decimal close and `UNADJUSTED` or `RECONCILED_TO_CUTOFF`. The source dossier records price type, currency/unit, per-field source revisions and the reason for any carry or adjustment. For a missing seed, encode `SEED_UNAVAILABLE|-|-|-` and retain the reason in the dossier.
- Encode `UNSUPPORTED` for a listing with no approved conversion route. Otherwise supply comma-separated, ascending `peerListingId=ELIGIBLE` or `peerListingId=RESTRICTED` entries. Omitted peers have unsupported status. Each direction must have its own reviewed rule. The validator checks the directed terms and rejects any undeclared eligible rule between admitted listings.
- Each row references its source and rights dossiers by HTTPS URL or `sha256:<digest>`. Place the exact bytes for both dossier hashes and both header revision hashes in `config/economy-market-evidence/<digest>`. The loader verifies each distinct file once, allowing up to 8 MiB per file and 64 MiB total. The source dossier covers issuer, class, symbol, roles, dated shares, seed, quote unit, tick/lot and relationship evidence. The rights dossier identifies the permitted use for each shipped field, the source version and any required attribution. For a personal, non-commercial catalog, use `PERSONAL_USE_APPROVED` after checking the sources for that use. Use `OWNER_DIRECTED_PRIVATE_USE` where the owner has directed use of an observed value without a provider grant for compilation. Both private dispositions are local to this project. Use `REDISTRIBUTION_APPROVED` for fields cleared to accompany a shared copy. The review and new publication commands verify the artifact bytes before staging. The operator reviews the underlying evidence and grants before publication. Runtime processing stays offline.

The canonical digest covers UTF-8 JSON with keys `format` and `rows`, format value `b1-catalog-v1`, and the array of encoded record strings. The header comes first, followed by listing records sorted by permanent listing key in ASCII order. The canonical JSON has no whitespace, BOM or trailing newline. It is independent of input line order. Changes to evidence revisions, rule versions, price dispositions, sourcing or typed identity change the release digest. Launch-format revisions preserve the permanent listing-to-instrument mapping from the prior generation.

## Price bands

The tick field accepts a fixed decimal or a table of the form `minimum:upper=tick,upper=tick`. Upper bounds include the boundary by default. Prefix a bound with `<` to move its boundary into the next band. A final `*` denotes an unbounded price range. The price must be positive, within the stated range and an exact multiple of the tick in its band. For example, `0:<1=0.0001,*=0.01` puts a price of exactly 1 in the second band. Callers supplying integer tick counts use the common price quantum returned by `Listing.tick()`. Settlement rejects an off-grid price before computing the integral cash lot.

The lot field accepts a whole-share increment or `increment:minimumBuy`. For example, `1:200` records STAR’s 200-share minimum buy and one-share increments. The venue lot controls settlement divisibility. A buy must also meet the minimum. Dated lot revisions can capture a table assignment that changes with a prior session’s closing price.

## Exporting the private catalog

From the repository root, create a private working directory and generate a review with the current tools. The exporter checks the report against the current input fingerprints, including the seed preparer. Regenerate older reports before exporting. Each row records the evidence and any outstanding decisions. The repository records the reviewed and owner-directed personal-use decisions and pins the source set for each approved row. An operator can supply additional complete reviewed decisions using `--source-use`.

```shell
catalog_work=$(mktemp -d)
python3 tools/market-catalog/prepare_market_catalog.py --output "$catalog_work/review.json"
python3 tools/market-catalog/export_personal_market_catalog.py \
  --review "$catalog_work/review.json" \
  --effective 2026-12-07T12:00:00+00:00 \
  --reviewer local_operator \
  --output "$catalog_work/config"
```

The exporter requires all 800 decisions and listing roles before writing its output. It creates both configuration manifests, the content-addressed evidence and the FIGI notice in a fresh private directory. Toronto trading units are bounded to the reviewed December 7 session. Use the [server guide](../SERVER_GUIDE.md#publishing-market-reference-rules) to publish rules in the selected world.
