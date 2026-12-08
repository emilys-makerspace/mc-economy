#!/usr/bin/env python3
"""Export an independently reviewed personal catalog into a fresh local config directory."""

import argparse
import base64
from datetime import date, datetime, time, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import tempfile
from zoneinfo import ZoneInfo

import prepare_market_catalog as catalog

ROOT = Path(__file__).resolve().parents[2]
CALENDARS = ROOT / "src/main/resources/data/economy/market/venue-calendars.txt"
POLICY = ROOT / "prompts/stage-b/B1-market-registries/POLICY-REVIEW.md"
TORONTO = ZoneInfo("America/Toronto")


def compact(data):
    return json.dumps(data, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def label(text):
    data = text.encode("utf-8")
    require(text.strip() == text and text.isprintable() and 0 < len(data) <= 512, "Invalid listing label")
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def millis(instant):
    delta = instant - datetime(1970, 1, 1, tzinfo=timezone.utc)
    return str(delta // timedelta(milliseconds=1))


def rule_terms(roster, effective):
    since = millis(effective)
    if evidence := roster.get("canadaLotEvidence"):
        day = date.fromisoformat(evidence["effectiveSession"])
        start = datetime.combine(day, time.min, TORONTO)
        end = datetime.combine(day + timedelta(days=1), time.min, TORONTO)
        return evidence["tickRule"], evidence["observedLot"], millis(start), millis(end)
    if evidence := roster.get("auctionRuleEvidence"):
        lot = evidence["buyIncrement"]
        if lot != evidence["buyMinimum"]:
            lot += ":" + evidence["buyMinimum"]
        return evidence["tick"], lot, since, "-"
    if evidence := roster.get("tieredRuleEvidence"):
        return evidence["tickRule"], evidence["venueLot"], since, "-"
    if evidence := roster.get("europeRuleEvidence"):
        zone = ZoneInfo("Europe/London" if roster["venue"] == "london" else VENUE_ZONES[roster["venue"]])
        start = max(evidence["regulatorEffectiveFrom"],
                    evidence.get("venueTableEffectiveDate") or evidence["venueTableObservedDate"],
                    evidence.get("lotEffectiveDate") or evidence["lotObservedDate"])
        since = millis(datetime.combine(date.fromisoformat(start), time.min, zone))
        end = evidence["regulatorEffectiveThrough"]
        require(not end or start <= end, "European evidence intervals do not overlap")
        require(evidence.get("assignedVenueTable") and evidence.get("venueLot"), "Missing assigned venue terms")
        tick = evidence.get("venueTickRule")
        if not tick:
            band = int(evidence["minimumLiquidityBand"])
            expected = {"london": f"TM_{42 + band}", "copenhagen": f"MIFID_BAND_{band}"}
            require(evidence["assignedVenueTable"] == expected.get(roster["venue"]),
                    "Missing numeric venue schedule")
            tick = evidence["regulatoryTickRule"]
        if end:
            until = datetime.fromisoformat(end).date() + timedelta(days=1)
            return tick, evidence["venueLot"], since, millis(datetime.combine(until, time.min, zone))
        return tick, evidence["venueLot"], since, "-"
    raise ValueError("Missing tick and lot terms")


VENUE_ZONES = {"amsterdam": "Europe/Amsterdam", "brussels": "Europe/Brussels", "dublin": "Europe/Dublin",
               "lisbon": "Europe/Lisbon", "milan": "Europe/Rome", "paris": "Europe/Paris",
               "copenhagen": "Europe/Copenhagen"}


def export(review_path, source_use, effective, reviewer, output):
    require(effective.tzinfo is not None and effective.microsecond % 1000 == 0,
            "An effective instant with UTC offset and millisecond precision is required")
    effective = effective.astimezone(timezone.utc)
    require(re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", reviewer), "Invalid reviewer key")
    output = output.expanduser().resolve()
    private_run = (ROOT / "run").resolve()
    require(not output.exists() and (not output.is_relative_to(ROOT) or output.is_relative_to(private_run)),
            "Choose a fresh private directory outside the project or inside its ignored run directory")
    raw_review = review_path.read_bytes()
    report = json.loads(raw_review)
    require(report == catalog.prepare(catalog.DATA), "Review differs from the current verified evidence")
    rights = (json.loads(source_use.read_bytes()) if source_use else
              {"intendedUse": report["intendedUse"],
               "rows": [r["sourceUseDecision"] for r in report["rows"] if "sourceUseDecision" in r]})
    require(rights["intendedUse"] == "PERSONAL_NONCOMMERCIAL", "Unexpected source-use scope")
    decisions = {(r["venue"], r["symbol"]): r for r in rights["rows"]}
    roster_slots = {(r["roster"]["venue"], r["roster"]["symbol"]) for r in report["rows"]}
    require(len(decisions) == len(rights["rows"]) and set(decisions) == roster_slots,
            "Source-use decisions must cover exactly the reviewed slots")
    artifacts = {}

    def save(data):
        key = digest(data)
        artifacts[key] = data
        return key

    source_revision = save(compact({k: v for k, v in report.items() if k != "rows"}))
    policy = save(POLICY.read_bytes())
    listing_records = []
    rule_records = CALENDARS.read_text().splitlines()
    for row in report["rows"]:
        r = row["roster"]
        slot = r["venue"], r["symbol"]
        gaps = set(row["reviewGaps"]) - {"OUTSTANDING_SHARES", "PERSONAL_USE_SOURCE_REVIEW"}
        require(not gaps, f"{slot}: unresolved fields {sorted(gaps)}")
        decision = decisions[slot]
        require(decision["status"] in {"PERSONAL_USE_APPROVED", "OWNER_DIRECTED_PRIVATE_USE"}
                and isinstance(decision["basis"], str)
                and decision["basis"].strip() and isinstance(decision["sources"], list)
                and set(catalog.required_sources(row)) <= set(decision["sources"]), f"{slot}: missing source-use decision")
        raw = save(compact(row))
        rights_hash = save(compact(decision))
        source = "sha256:" + raw
        mapping = r["identityMappingEvidence"]
        unit = r["denominationEvidence"]
        tick, lot, since, until = rule_terms(r, effective)
        listing, security = mapping["listingId"], mapping["securityId"]
        currency = [unit["currency"], unit["unitNumerator"], unit["unitDenominator"]]
        rule_records.append("|".join(["LISTING", listing, security, slot[0], since, until, *currency, tick, lot, source]))
        role = r.get("listingRoleEvidence", {}).get("catalogRole") or r.get("relationshipEvidence", {}).get("listingRole")
        require(role in {"PRIMARY", "SECONDARY"}, f"{slot}: missing listing role")
        industry = (r.get("industryEvidence", {}).get("sicDescription")
                    or r.get("additionalIndustryEvidence", {}).get("industry") or r["industry"])
        shares = r.get("outstandingSharesEvidence", {})
        seed = row["seed"]
        price = "-"
        if seed.get("price"):
            require([seed["currency"], str(seed["unitNumerator"]), str(seed["unitDenominator"])] == currency,
                    f"{slot}: seed currency or quote-unit ratio differs from the listing")
            price = seed["price"]
            if "." in price:
                price = price.rstrip("0").rstrip(".")
        listing_records.append((listing, "|".join([
            "LIST", *slot, listing, security, mapping["shareClassId"], mapping["companyId"], mapping["listingFigi"],
            mapping["shareClassFigi"], label(r["issuer"]), label(r["displayName"]), label(industry), role,
            *currency, tick, lot, shares.get("outstandingShares", "UNAVAILABLE"), shares.get("effectiveDate", "-"),
            seed["status"], price, seed.get("sessionDate") or "-", seed.get("adjustmentBasis") or "-",
            r["routeDisposition"], source, raw, "sha256:" + rights_hash, rights_hash, decision["status"],
            "PRESERVED" if r.get("seedReviewId") else "NEW"])))
    rule_records.sort()
    rule_digest = digest(compact({"format": "b1-rules-v1", "rows": rule_records}))
    header = "|".join(["RELEASE", "1", rule_digest, millis(effective), source_revision, policy, reviewer])
    listing_lines = [header] + [line for _, line in sorted(listing_records)]
    require(len(listing_lines) == 801 and len(rule_records) <= 1024
            and sum(map(len, rule_records)) <= 1_048_576, "Manifest exceeds runtime bounds")
    require(all(line.isascii() and line.isprintable() and 0 < len(line) <= 4096
                for line in rule_records + listing_lines), "A generated manifest row exceeds runtime bounds")
    require(max(map(len, artifacts.values())) <= 8 * 1024 * 1024
            and sum(map(len, artifacts.values())) <= 64 * 1024 * 1024, "Evidence exceeds runtime bounds")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        package = Path(tmp) / "config"
        evidence = package / "economy-market-evidence"
        package.mkdir(mode=0o700)
        evidence.mkdir(mode=0o700)
        for key, data in artifacts.items():
            (evidence / key).write_bytes(data)
        (package / "economy-market-catalog.txt").write_text("\n".join(listing_lines) + "\n", encoding="ascii")
        (package / "economy-market-rules.txt").write_text("\n".join(rule_records) + "\n", encoding="ascii")
        (package / "FIGI-LICENSE.txt").write_bytes((catalog.DATA / "candidates/FIGI-LICENSE.txt").read_bytes())
        require(not output.exists(), "Destination appeared during export")
        package.rename(output)
    return digest(compact({"format": "b1-catalog-v1", "rows": listing_lines}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", required=True, type=Path)
    parser.add_argument("--source-use", type=Path, help="Alternate complete private field-use decisions JSON")
    parser.add_argument("--effective", required=True, type=datetime.fromisoformat)
    parser.add_argument("--reviewer", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(export(args.review, args.source_use, args.effective, args.reviewer, args.output))
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f"Export failed: {error}\n")


if __name__ == "__main__":
    main()
