# Preparing the B1 original catalog and seed evidence

The [preservation ledger](b1-original-catalog.csv) keeps the 100 original rows in source rank order. The [source review](b1-seed-review.json) records the historical Git and SHA-256 artifact identities, 2025 USD closes and CAD conversion basis by reference to that ledger, current instrument classification and one intended cutoff source per reviewed identity. Rank 26 maps to BlackBlock/BLK, and rank 32 maps to Charles Shulker/SCHW. Each predecessor retains its own historical price. ET, EPD and PAGP remain history-only under the December 2 decision. B1-04 receives 97 launch candidates from this review.

The [reviewed observations](b1-seed-evidence.json) contain exact November 13, 2026 regular-session closes in the original instrument's currency and quote unit. Each observation links its issuer/class evidence and the identified EDGAR filing used for the price. In securities-linked offerings, the evidence is the dated underlying common-share close. In the First Trust portfolio schedules the November 16 opening valuation uses the preceding business day's closing sale price for listed shares. The cutoff was Friday, November 13. No hypothetical example, graph estimate, bond price, intervening-day close or inferred replacement price qualifies. Exact print timestamps are absent where only the closing session/date was published.

An observation's `extractSha256` hashes an original factual extract. Recompute SHA-256 over UTF-8 compact JSON, keys sorted, containing exactly `source`, `sourceVersion`, `ticker`, `sessionDate`, `currency` and `price` from that row. The accession identifies the upstream filing. This digest covers the extracted fields. The SEC documents reuse of EDGAR filing content. These observations retain individual numerical facts and attribution. Historical US500 list rights and historical Yahoo quote redistribution remain unverified; the assembled preservation artifact is private review material. [SEC reuse policy](https://www.sec.gov/files/about/webmaster-faq.htm) · [SEC dissemination policy](https://www.sec.gov/about/privacy-information#webdissemination) · [Historical rights record](b1-seed-review.json)

## Offline procedure

From the repository root, use Python 3.9+ with IANA time-zone data. Keep the work directory outside any player world.

```sh
python3 tools/prepare_market_seeds.py stage --work build/b1-03-preparation
python3 tools/prepare_market_seeds.py review --work build/b1-03-preparation --offset 0 --limit 16
python3 tools/prepare_market_seeds.py publish --work build/b1-03-preparation --digest "$REVIEWED_SHA256"
```

Set REVIEWED_SHA256 to the digest from review before publishing. Stage reads only local files. Each transaction saves up to 16 complete rows. To stop after one batch use `--batches 1`; invoking stage again resumes the same input revision. Validation checks the immutable source-ledger hash, original/replacement identity, reviewed instrument class, historical-only dispositions, source and rights references, unit, date, adjustment basis and amount. The input revision includes hashes of the ledger, source review, observations and preparer. Use `--evidence PATH` on all three commands to review a complete revised set of observations. Rows missing eligible evidence produce SEED_UNAVAILABLE with the source and reason. A prior close requires evidence for both its date and the absence of an eligible cutoff close/session.

Review rechecks the frozen rows and their integrity, records the predecessor and pages up to 16 diagnostic rows. Publish requires the digest of that complete review. The preparation SQLite file records the receipt and generation; `prepared/<digest>.json` contains the corresponding complete artifact. A failed batch or stale review leaves the preceding generation selected. An identical replay returns its receipt. Keep the SQLite file with the artifact if the review must be retained across a cleanup of the build directory.

B1-04 can join the candidates and individually reviewed seed facts to its listing manifest. The source review's price locator is a lead for further research. Admission uses the observation's cited evidence and typed status. Reporting currency changes leave the original price, currency, quote unit, session date, provenance and evidence digest intact. Pricing and registry activation are downstream operations; the preparer opens only its private checkpoint database.
