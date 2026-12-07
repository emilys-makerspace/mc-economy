#!/usr/bin/env python3
"""Prepare a private B1-04 row review from the approved roster and source evidence."""
import argparse
import csv
from collections import Counter
from datetime import date
from decimal import Decimal
import io
import json
from pathlib import Path
import re
import tempfile

import prepare_market_seeds as seeds

DOCS = Path(__file__).resolve().parents[1] / "docs"
APPROVED_SELECTION = "cf0007a838645e265c7865e9c879144691e52b0880aa944183cbed4be83949b8"
ROSTERS = ("asia.csv", "europe.csv", "pacific-and-canada.csv", "us.csv")
QUOTAS = {
    "nyse": 100, "nasdaq": 100, "london": 80, "paris": 30, "amsterdam": 20,
    "milan": 20, "brussels": 10, "dublin": 10, "lisbon": 5, "copenhagen": 25,
    "shanghai": 75, "shenzhen": 50, "beijing": 25, "hong_kong": 50, "tokyo": 75,
    "australia": 50, "new_zealand": 25, "toronto": 50,
}
SHARED = {"venue", "symbol", "issuer", "displayName", "source", "rightsStatus"}
FIGI_FIELDS = {"mic", "querySymbol", "figiName", "exchangeCode", "listingFigi", "shareClassFigi",
               "securityType", "securityType2", "reviewStatus", "license"}


def read_csv(path, required, hashes):
    raw = seeds.read_bytes(path)
    hashes[path.name] = seeds.digest(raw)
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    fields = reader.fieldnames or []
    seeds.require(len(set(fields)) == len(fields) and required <= set(fields),
                  f"{path.name}: invalid columns")
    for row in reader:
        if None in row or any(v is None or (v and not seeds.text(v)) for v in row.values()):
            raise ValueError(f"{path.name} line {reader.line_num}: malformed fields")
        if any(not row[k] for k in required):
            raise ValueError(f"{path.name} line {reader.line_num}: missing required evidence")
        yield row


def load_roster(folder, hashes):
    by_slot = {}
    names = set()
    for filename in ROSTERS:
        for row in read_csv(folder / filename, SHARED, hashes):
            slot = row["venue"], row["symbol"]
            seeds.require(slot not in by_slot, f"Duplicate venue-symbol pair: {slot}")
            seeds.require(row["displayName"].casefold() not in names,
                          f"Duplicate proposed display name at {slot}")
            seeds.check_source(row["source"])
            seeds.require(row["rightsStatus"] in {"SEC_PUBLIC_REFERENCE", "REDISTRIBUTION_UNVERIFIED"},
                          f"Unsupported roster source review at {slot}")
            if row.get("industry") or row.get("industrySource"):
                seeds.require(bool(row.get("industry")), f"Missing industry at {slot}")
                seeds.check_source(row.get("industrySource"))
            by_slot[slot] = row
            names.add(row["displayName"].casefold())
    seeds.require(Counter(v for v, _ in by_slot) == QUOTAS, "Approved venue quotas mismatch")
    selection = "".join(f"{v}\t{s}\n" for v, s in sorted(by_slot)).encode("utf-8")
    seeds.require(seeds.digest(selection) == APPROVED_SELECTION, "Approved venue-symbol pairs changed")
    return by_slot


def load_seed_reviews(docs, roster):
    originals, review, evidence, hashes = seeds.inputs(docs / "b1-original-catalog.csv",
            docs / "b1-seed-review.json", docs / "b1-seed-evidence.json")
    linked = {}
    for (venue, symbol), row in roster.items():
        key = row.get("seedReviewId")
        if key:
            seeds.require(venue in {"nyse", "nasdaq"} and key not in linked, f"Invalid seed link: {key}")
            linked[key] = (venue, symbol)
    reviewed = {}
    for old, candidate in zip(originals, review["candidates"]):
        prepared = seeds.prepare_row(old, candidate, evidence)["candidate"]
        key = candidate["id"]
        if candidate["launchStatus"] == "HISTORICAL_ONLY":
            seeds.require(key not in linked, f"Historical-only seed link: {key}")
            continue
        seeds.require(key in linked, f"Missing original candidate link: {key}")
        venue, symbol = linked[key]
        seeds.require((prepared["ticker"], prepared["name"]) == (symbol, roster[venue, symbol]["displayName"]),
                      f"Preserved identity or display name mismatch: {key}")
        if key in seeds.REPLACEMENTS.values():
            seeds.require(venue == "nyse", f"Replacement venue mismatch: {key}")
        seed = prepared["seed"]
        if seed["status"] != "SEED_UNAVAILABLE":
            seeds.require(seed["mic"] == {"nasdaq": "XNAS", "nyse": "XNYS"}[venue],
                          f"Seed venue mismatch: {key}")
        reviewed[key] = prepared
    seeds.require(linked.keys() == reviewed.keys(), "Unknown seed review ID")
    return reviewed, hashes


def load_evidence(folder, roster, hashes):
    joins = {}
    minimum_ticks = {}
    for row in read_csv(folder / "europe-tick-tables.csv", {"liquidityBand", "tickRule", "source"}, hashes):
        band = row["liquidityBand"]
        seeds.check_source(row["source"])
        seeds.require(band not in minimum_ticks, f"Duplicate European liquidity band {band}")
        minimum_ticks[band] = row
    seeds.require(set(minimum_ticks) == set("123456"), "Incomplete European liquidity bands")
    sources = [
        ("canada-board-lots.csv", "canadaLot",
         {"tickRule", "observedLot", "observationDate", "fileSha256", "lotSource", "lotDefinition", "effectiveSession"}),
        ("europe-rule-evidence.csv", "europeRule",
         {"isin", "isinSource", "minimumLiquidityBand", "regulatorSource", "redistributionStatus"}),
        ("provider-roles.csv", "listingRole", {"catalogRole", "localAdmissionRole", "listingFigi",
             "shareClassFigi", "isin", "observedPrimary", "responseSha256", "definition"}),
        ("listing-roles.csv", "listingRole", {"catalogRole", "localAdmissionRole"}),
        ("additional-roles.csv", "listingRole", {"catalogRole", "localAdmissionRole"}),
        ("tiered-rule-evidence.csv", "tieredRule", {"tickRule", "venueLot", "observationDate", "scheduleGroup", "lotSource"}),
        ("quote-denominations.csv", "denomination", {"currency", "providerCurrency", "unitNumerator",
             "unitDenominator", "listingFigi", "responseSha256"}),
        ("additional-industries.csv", "additionalIndustry", {"industry", "rightsStatus"}),
        ("us-industry.csv", "industry", {"secCik", "sic", "sicDescription"}),
        ("us-share-evidence.csv", "outstandingShares",
         {"secCik", "shareClass", "outstandingShares", "effectiveDate"}),
        ("international-share-evidence.csv", "outstandingShares",
         {"shareClass", "outstandingShares", "effectiveDate"}),
        ("issuer-evidence.csv", "issuerIdentifier", {"issuer", "identifier", "scheme", "license"}),
        ("mainland-quote-rules.csv", "auctionRule",
         {"currency", "quoteUnit", "tick", "buyMinimum", "buyIncrement", "oddLotSale", "ruleChecked"}),
        ("class-evidence.csv", "shareClass", {"shareClass", "classification"}),
        ("figi-evidence.csv", "instrument", FIGI_FIELDS),
        ("london-figi.csv", "instrument", FIGI_FIELDS),
        ("relationship-evidence.csv", "relationship",
         {"otherVenue", "otherSymbol", "relationship", "listingRole", "routeStatus"}),
    ]
    listing_figis = set()
    for filename, kind, required in sources:
        path = folder / filename
        if not path.exists():
            continue
        source_field = "regulatorSource" if kind == "europeRule" else "source"
        for row in read_csv(path, required | {"venue", "symbol", source_field}, hashes):
            slot = row["venue"], row["symbol"]
            seeds.require(slot in roster, f"{filename}: unapproved slot {slot}")
            target = joins.setdefault(slot, {})
            seeds.require(kind not in target, f"{filename}: duplicate evidence for {slot}")
            seeds.check_source(row[source_field])
            if kind == "canadaLot":
                seeds.check_source(row["lotSource"])
                seeds.check_source(row["lotDefinition"])
                seeds.require(slot[0] == "toronto" and row["observedLot"] in {"100", "500", "1000"}
                              and date.fromisoformat(row["effectiveSession"]).isoformat() == row["effectiveSession"]
                              and re.fullmatch("[0-9a-f]{64}", row["fileSha256"]),
                              f"Invalid Toronto board-lot observation at {slot}")
            if kind == "europeRule":
                seeds.check_source(row["isinSource"])
                seeds.require(row["minimumLiquidityBand"] in {"1", "2", "3", "4", "5", "6"},
                              f"Invalid regulatory minimum band at {slot}")
                minimum = minimum_ticks[row["minimumLiquidityBand"]]
                row["regulatoryTickRule"] = minimum["tickRule"]
                row["tickScheduleSource"] = minimum["source"]
                if row.get("venueTickScheduleSource"):
                    seeds.check_source(row["venueTickScheduleSource"])
                for field, source in (("assignedVenueTable", "venueTableSource"), ("venueLot", "lotSource")):
                    if row[field]:
                        seeds.check_source(row[source])
            if "secCik" in required:
                seeds.require(slot[0] in {"nyse", "nasdaq"} and
                              re.fullmatch(r"[0-9]{1,10}", row["secCik"]) and
                              int(row["secCik"]) == int(roster[slot]["secCik"]),
                              f"{filename}: SEC issuer mismatch at {slot}")
            if kind == "listingRole":
                if filename == "provider-roles.csv":
                    seeds.check_source(row["definition"])
                    seeds.require(row["observedPrimary"] in {"true", "false"}
                                  and row["catalogRole"] == ("PRIMARY" if row["observedPrimary"] == "true" else "SECONDARY")
                                  and re.fullmatch("[A-Z]{2}[A-Z0-9]{9}[0-9]", row["isin"])
                                  and re.fullmatch("[0-9a-f]{64}", row["responseSha256"]),
                                  f"Invalid vendor role evidence at {slot}")
                local_roles = {"PRIMARY", "SECONDARY"} if filename != "provider-roles.csv" else {"UNCONFIRMED"}
                seeds.require(row["catalogRole"] in {"PRIMARY", "SECONDARY"}
                              and row["localAdmissionRole"] in local_roles,
                              f"Invalid listing role at {slot}")
            if kind == "tieredRule":
                seeds.check_source(row["lotSource"])
                seeds.require(re.fullmatch(r"[1-9][0-9]*", row["venueLot"])
                              and date.fromisoformat(row["observationDate"]).isoformat() == row["observationDate"],
                              f"Invalid tick or lot evidence at {slot}")
            if kind == "denomination":
                valid = (row["currency"], "1", "1") if row["providerCurrency"] == row["currency"] else ("GBp", "1", "100")
                seeds.require((row["providerCurrency"], row["unitNumerator"], row["unitDenominator"]) == valid
                              and (row["providerCurrency"] != "GBp" or row["currency"] == "GBP")
                              and row["currency"] in {"CAD","EUR","GBP","AUD","NZD","USD","HKD","JPY","CNY","DKK","CHF"}
                              and re.fullmatch("[0-9a-f]{64}", row["responseSha256"]),
                              f"Invalid quote denomination at {slot}")
            if kind == "industry":
                seeds.require(re.fullmatch(r"[0-9]{4}", row["sic"]), f"Malformed SIC at {slot}")
            if kind == "issuerIdentifier":
                seeds.check_source(row["license"])
                seeds.require(row["scheme"] == "LEI" and
                              re.fullmatch(r"[A-Z0-9]{18}[0-9]{2}", row["identifier"]),
                              f"Malformed LEI at {slot}")
            if kind == "outstandingShares":
                seeds.require((slot[0] in {"nyse", "nasdaq"}) == ("secCik" in required),
                              f"{filename}: unexpected share venue at {slot}")
                seeds.require(re.fullmatch(r"0|[1-9][0-9]{0,18}", row["outstandingShares"]) and
                              int(row["outstandingShares"]) < 2**63 and
                              date.fromisoformat(row["effectiveDate"]).isoformat() == row["effectiveDate"],
                              f"Malformed share observation at {slot}")
            if kind == "shareClass":
                seeds.require(row["classification"] == "ORDINARY",
                              f"Unsupported issuer classification at {slot}")
            if kind == "auctionRule":
                seeds.require(slot[0] in {"shanghai", "shenzhen", "beijing"} and
                              row["currency"] == "CNY" and
                              re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", row["tick"]) and
                              Decimal(row["tick"]) > 0 and
                              all(re.fullmatch("[1-9][0-9]*", row[key]) for key in
                                  ("buyMinimum", "buyIncrement")),
                              f"Invalid mainland auction reference at {slot}")
            if kind == "instrument":
                seeds.require((slot[0] == "london") == (filename == "london-figi.csv"),
                              f"{filename}: unexpected FIGI venue at {slot}")
                for key in ["listingFigi", "shareClassFigi"]:
                    seeds.require(re.fullmatch(r"[A-Z]{2}G[A-Z0-9]{8}[0-9]", row[key]),
                                  f"Malformed {key} at {slot}")
                seeds.require(row["listingFigi"] not in listing_figis and
                              row["listingFigi"] != row["shareClassFigi"], f"Duplicate FIGI at {slot}")
                listing_figis.add(row["listingFigi"])
                seeds.check_source(row["license"])
                if row.get("identitySource"):
                    seeds.check_source(row["identitySource"])
                seeds.require(re.fullmatch(r"[A-Z0-9]{4}", row["mic"]) and
                              row["source"] == "https://www.openfigi.com/id/" + row["listingFigi"],
                              f"Invalid instrument source or MIC at {slot}")
                seeds.require(row["reviewStatus"] in {"REVIEW_REQUIRED", "ORDINARY_MATCH"} and
                              (row["reviewStatus"] != "ORDINARY_MATCH" or
                               row["securityType"] == row["securityType2"] == "Common Stock"),
                              f"Unsupported FIGI instrument classification at {slot}")
            target[kind] = {k: v for k, v in row.items() if k not in {"venue", "symbol"}}
    for slot, evidence in joins.items():
        role = evidence.get("listingRole", {})
        if role.get("listingFigi"):
            instrument = evidence["instrument"]
            seeds.require(all(role[k] == instrument[k] for k in ("listingFigi", "shareClassFigi")),
                          f"Role evidence matched a different instrument at {slot}")
        denomination = evidence.get("denomination")
        if denomination:
            seeds.require(denomination["listingFigi"] == evidence.get("instrument", {}).get("listingFigi"),
                          f"Denomination matched a different instrument at {slot}")
    return joins


def load_mappings(folder, roster, prepared, supplements, hashes):
    path = folder / "identity-mappings.csv"
    if not path.exists():
        return
    typed_fields = {"companyId", "shareClassId", "securityId", "listingId"}
    fields = {"venue", "symbol", "issuerScheme", "issuerIdentifier", "listingFigi",
              "shareClassFigi", "source"} | typed_fields
    external_ids, internal_ids = {}, {}
    retired_companies = set(seeds.REPLACEMENTS) | seeds.HISTORICAL_ONLY
    original_issuers = {r["seedReviewId"]: ("CIK", str(int(r["secCik"]))) for r in roster.values()
                        if r.get("seedReviewId")}
    for slot, candidate in roster.items():
        original = prepared.get(candidate.get("seedReviewId"))
        existing = supplements.get(slot, {}).get("instrument")
        if original and existing and original["seed"].get("listingId"):
            for key, figi_key in (("listingId", "listingFigi"), ("securityId", "shareClassFigi")):
                internal, external = original["seed"][key], existing[figi_key]
                seeds.require(external_ids.setdefault((key, internal), external) == external and
                              internal_ids.setdefault((key, external), internal) == internal,
                              f"Conflicting historical {key} at {slot}")
    for row in read_csv(path, fields, hashes):
        slot = row["venue"], row["symbol"]
        seeds.require(slot in roster and slot in supplements, f"Unmatched identity mapping at {slot}")
        evidence = supplements[slot]
        seeds.require("identityMapping" not in evidence, f"Duplicate mapping at {slot}")
        seeds.check_source(row["source"])
        seeds.require(all(seeds.ID.fullmatch(row[k]) for k in typed_fields), f"Invalid typed ID at {slot}")
        scheme, issuer = row["issuerScheme"], row["issuerIdentifier"]
        if scheme in {"CIK", "SEC_CIK"}:
            cik = roster[slot].get("secCik")
            seeds.require(cik and re.fullmatch(r"[0-9]{1,10}", issuer) and int(cik) == int(issuer),
                          f"CIK mapping mismatch at {slot}")
            issuer_key = ("CIK", str(int(issuer)))
        elif scheme == "CURATED":
            # A permanent catalog allocation can be supported by independent issuer and
            # instrument references even when no external legal-entity ID is available.
            figi = evidence.get("instrument", {})
            seeds.require(re.fullmatch(r"curated_issuer_[0-9]{4}", issuer)
                          and row["companyId"] == issuer and row["source"] == roster[slot]["source"]
                          and row["source"] != figi.get("source") and figi.get("figiName")
                          and not evidence.get("issuerIdentifier") and not roster[slot].get("secCik"),
                          f"Invalid curated issuer allocation at {slot}")
            issuer_key = (scheme, issuer)
        else:
            lei = evidence.get("issuerIdentifier", {})
            seeds.require(scheme == "LEI" and lei.get("scheme") == scheme and
                          lei.get("identifier") == issuer, f"LEI mapping mismatch at {slot}")
            issuer_key = (scheme, issuer)
        figi = evidence.get("instrument", {})
        seeds.require(all(row[k] == figi.get(k) for k in ("listingFigi", "shareClassFigi")),
                      f"FIGI mapping mismatch at {slot}")
        seeds.require(figi.get("reviewStatus") == "ORDINARY_MATCH" or
                      evidence.get("shareClass", {}).get("classification") == "ORDINARY",
                      f"Mapped share requires reviewed instrument-class evidence at {slot}")
        sources = {roster[slot]["source"], figi["source"], evidence.get("issuerIdentifier", {}).get("source")}
        seeds.require(row["source"] in sources, f"Unknown identity mapping source at {slot}")
        original = prepared.get(roster[slot].get("seedReviewId"))
        if original:
            seeds.require(row["companyId"] == original["id"], f"Preserved company ID mismatch at {slot}")
            for key in ("securityId", "listingId"):
                old = original["seed"].get(key)
                seeds.require(not old or row[key] == old, f"Preserved {key} mismatch at {slot}")
        seeds.require(row["companyId"] not in retired_companies and
                      original_issuers.get(row["companyId"], issuer_key) == issuer_key,
                      f"Reused historical company ID at {slot}")
        facts = {"companyId": issuer_key, "shareClassId": row["shareClassFigi"],
                 "securityId": row["shareClassFigi"], "listingId": row["listingFigi"]}
        for key, external in facts.items():
            internal = row[key]
            seeds.require(external_ids.setdefault((key, internal), external) == external and
                          internal_ids.setdefault((key, external), internal) == internal,
                          f"Conflicting {key} at {slot}")
        seeds.require(external_ids.setdefault(("classIssuer", row["shareClassId"]), row["companyId"])
                      == row["companyId"], f"Conflicting issuer for share class at {slot}")
        evidence["identityMapping"] = {k: v for k, v in row.items() if k not in {"venue", "symbol"}}


def check_relationships(supplements):
    allocations = {}
    for slot, evidence in supplements.items():
        mapping = evidence.get("identityMapping", {})
        if mapping.get("issuerScheme") == "CURATED":
            allocations.setdefault(mapping["companyId"], []).append(slot)
    for slots in allocations.values():
        if len(slots) > 1:
            peers = {(supplements[slot].get("relationship", {}).get("otherVenue"),
                      supplements[slot].get("relationship", {}).get("otherSymbol")) for slot in slots}
            seeds.require(len(slots) == 2 and peers == set(slots),
                          f"Shared curated issuer without reviewed relationship at {slots}")
    for slot, evidence in supplements.items():
        relation = evidence.get("relationship")
        if not relation:
            continue
        peer = relation["otherVenue"], relation["otherSymbol"]
        other = supplements.get(peer, {})
        reverse = other.get("relationship", {})
        seeds.require(peer != slot and (reverse.get("otherVenue"), reverse.get("otherSymbol")) == slot,
                      f"Missing reciprocal relationship at {slot}")
        kind = relation["relationship"]
        seeds.require(kind in {"SAME_ISSUER_DISTINCT_SHARE_CLASSES", "SAME_UNDERLYING_SECURITY"} and
                      reverse["relationship"] == kind and relation["routeStatus"] == "UNSUPPORTED" and
                      relation["listingRole"] in {"PRIMARY", "SECONDARY", "UNREVIEWED"},
                      f"Invalid relationship or route disposition at {slot}")
        figi = evidence.get("instrument", {}).get("shareClassFigi")
        other_figi = other.get("instrument", {}).get("shareClassFigi")
        same_security = kind == "SAME_UNDERLYING_SECURITY"
        seeds.require(figi and other_figi and (figi == other_figi) == same_security,
                      f"Share-class evidence conflicts with relationship at {slot}")
        if same_security:
            seeds.require((relation["listingRole"], reverse["listingRole"]) != ("PRIMARY", "PRIMARY"),
                          f"Conflicting primary listings at {slot}")
        mapped, other_mapped = evidence.get("identityMapping"), other.get("identityMapping")
        if mapped and other_mapped:
            seeds.require(mapped["companyId"] == other_mapped["companyId"] and
                          (mapped["securityId"] == other_mapped["securityId"]) == same_security,
                          f"Relationship conflicts with proposed typed IDs at {slot}")


def review_row(roster, prepared, supplements):
    seed = (prepared["seed"] if prepared else
            {"status": "SEED_UNAVAILABLE", "cutoff": seeds.CUTOFF,
             "reason": "No reviewed cutoff observation has been supplied."})
    evidence = {key: value for key, value in roster.items() if value}
    evidence.update({f"{kind}Evidence": record for kind, record in supplements.items()})
    gaps = ["PERSONAL_USE_SOURCE_REVIEW"]
    europe = supplements.get("europeRule", {})
    has_europe_terms = europe.get("assignedVenueTable") and europe.get("venueLot")
    if "tieredRule" not in supplements and "auctionRule" not in supplements and not has_europe_terms and "canadaLot" not in supplements:
        gaps.append("TICK_AND_LOT_RULES")
    evidence["routeDisposition"] = "UNSUPPORTED"
    if "listingRole" not in supplements and supplements.get("relationship", {}).get("listingRole", "UNREVIEWED") == "UNREVIEWED":
        gaps.append("LISTING_ROLE")
    if not roster.get("industry") and "industry" not in supplements and "additionalIndustry" not in supplements:
        gaps.append("INDUSTRY")
    if "outstandingShares" not in supplements:
        gaps.append("OUTSTANDING_SHARES")
    if prepared:
        evidence["companyId"] = prepared["id"]
        evidence["classificationReview"] = prepared["classificationReview"]
    elif "identityMapping" not in supplements:
        gaps.append("COMPANY_MAPPING")
    ordinary_seed = prepared and prepared["classificationReview"]["classification"] == "ORDINARY"
    ordinary_figi = supplements.get("instrument", {}).get("reviewStatus") == "ORDINARY_MATCH"
    ordinary_issuer = supplements.get("shareClass", {}).get("classification") == "ORDINARY"
    if not (ordinary_seed or ordinary_figi or ordinary_issuer):
        gaps.append("ORDINARY_SHARE_ELIGIBILITY")
    if "identityMapping" not in supplements and not (seed.get("listingId") and seed.get("securityId")):
        gaps.append("LISTING_AND_SECURITY_MAPPING")
    if not seed.get("unitSource") and "auctionRule" not in supplements and "denomination" not in supplements:
        gaps.append("QUOTE_CURRENCY_AND_UNIT")
    return {"roster": evidence, "seed": seed, "reviewGaps": sorted(gaps)}


def required_sources(row):
    roster = row["roster"]
    urls = {roster["source"]}
    for name in ("instrument", "identityMapping", "denomination", "listingRole",
                 "relationship", "outstandingShares", "shareClass", "issuerIdentifier"):
        record = roster.get(name + "Evidence", {})
        if record.get("source"):
            urls.add(record["source"])
    industry = roster.get("industryEvidence") or roster.get("additionalIndustryEvidence")
    urls.add(industry["source"] if industry else roster["industrySource"])
    for name, keys in (
        ("tieredRule", ("source", "lotSource")), ("auctionRule", ("source",)),
        ("canadaLot", ("source", "lotSource", "lotDefinition")),
        ("europeRule", ("regulatorSource", "venueTableSource", "lotSource", "tickScheduleSource",
                        "venueTickScheduleSource")),
    ):
        evidence = roster.get(name + "Evidence", {})
        urls.update(evidence[key] for key in keys if evidence.get(key))
    seed = row["seed"]
    urls.update(seed[key] for key in ("source", "identitySource", "unitSource") if seed.get(key))
    return sorted(urls)


def apply_personal_decisions(folder, rows, hashes):
    by_slot = {(r["roster"]["venue"], r["roster"]["symbol"]): r for r in rows}
    seen = set()
    for decision in read_csv(folder / "personal-source-decisions.csv",
                             {"venue", "symbol", "status", "sourcesSha256", "basis"}, hashes):
        slot = decision["venue"], decision["symbol"]
        seeds.require(slot in by_slot and slot not in seen, f"Unexpected rights decision at {slot}")
        seen.add(slot)
        row = by_slot[slot]
        basis = decision["basis"]
        seeds.require(re.fullmatch(r"[a-z0-9-]+\.md", basis), f"Invalid rights basis at {slot}")
        content = seeds.read_bytes(folder / basis)
        hashes[basis] = seeds.digest(content)
        urls = required_sources(row)
        revision = seeds.digest(json.dumps(urls, ensure_ascii=True, separators=(",", ":")).encode("ascii"))
        seeds.require(decision["status"] in {"PERSONAL_USE_APPROVED", "OWNER_DIRECTED_PRIVATE_USE"}
                      and revision == decision["sourcesSha256"],
                      f"Changed source set for reviewed rights decision at {slot}")
        row["sourceUseDecision"] = dict(decision, basis=content.decode("utf-8"), sources=urls)
        row["reviewGaps"].remove("PERSONAL_USE_SOURCE_REVIEW")


def prepare(docs):
    folder = docs / "b1-candidates"
    hashes = {}
    roster = load_roster(folder, hashes)
    prepared, seed_hashes = load_seed_reviews(docs, roster)
    supplements = load_evidence(folder, roster, hashes)
    load_mappings(folder, roster, prepared, supplements, hashes)
    check_relationships(supplements)
    rows = [review_row(roster[slot], prepared.get(roster[slot].get("seedReviewId")),
                       supplements.get(slot, {})) for slot in sorted(roster)]
    apply_personal_decisions(folder, rows, hashes)
    license_notice = seeds.digest(seeds.read_bytes(folder / "FIGI-LICENSE.txt"))
    return {"format": "b1-private-catalog-review-v1", "intendedUse": "PERSONAL_NONCOMMERCIAL",
            "releaseStatus": ("REVIEW_REQUIRED" if any(set(row["reviewGaps"]) - {"OUTSTANDING_SHARES"}
                                                       for row in rows) else "PRIVATE_RELEASE_READY"),
            "independentInstrumentReference": {"fields": ["listingFigi", "shareClassFigi", "figiName",
                "securityType", "securityType2", "exchangeCode"], "evidenceField": "instrumentEvidence",
                "metadataLicenseNotice": "FIGI-LICENSE.txt", "noticeSha256": license_notice},
            "selectionSha256": APPROVED_SELECTION, "csvSha256": hashes, "seedInputsSha256": seed_hashes,
            "venueCounts": QUOTAS, "gapCounts": dict(Counter(g for row in rows for g in row["reviewGaps"])),
            "seedCounts": dict(Counter(row["seed"]["status"] for row in rows)), "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="private JSON report destination")
    args = parser.parse_args()
    try:
        output = args.output.resolve()
        root = DOCS.parent
        if output.is_relative_to(root):
            raise ValueError("Choose a private output path outside the project")
        report = prepare(DOCS)
        temporary = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent,
                                                delete=False)
        path = Path(temporary.name)
        try:
            with temporary:
                json.dump(report, temporary, ensure_ascii=False, sort_keys=True, indent=2)
                temporary.write("\n")
            path.replace(output)
        finally:
            path.unlink(missing_ok=True)
        print(f"{len(report['rows'])} candidates, {report['seedCounts']}, {report['releaseStatus']}")
    except (ValueError, KeyError, OSError, csv.Error) as error:
        parser.exit(1, f"Catalog review failed: {error}\n")


if __name__ == "__main__":
    main()
