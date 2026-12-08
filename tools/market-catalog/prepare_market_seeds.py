#!/usr/bin/env python3
"""Prepare private B1 catalog evidence from local reviewed files. No network or world access."""
import argparse
import csv
from datetime import date, datetime
import hashlib
import io
import json
from math import gcd
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[2]
CUTOFF = "2026-11-13"
LEDGER_SHA = "3ab96d55d3e1ad0e6b187c2dc71c32a55b9265481e1a778deed150e207c5e0b9"
ROW_COUNT = 100
BATCH = 16
FILE_LIMIT = 2 * 1024 * 1024
CURRENCIES = set("CAD EUR GBP AUD NZD USD HKD JPY CNY DKK CHF".split())
REPLACEMENTS = {"fannie_mine": "blackblock", "freddie_map": "charles_shulker"}
HISTORICAL_ONLY = {"energy_hopper", "enterprise_potions_partners", "plains_grass_partners"}
CLASSIFICATIONS = {"UNREVIEWED", "ORDINARY", "CONFLICT"}
ID = re.compile(r"[a-z][a-z0-9_-]{0,63}")
HASH = re.compile(r"[0-9a-f]{64}")
PRICE = re.compile(r"(?:0|[1-9][0-9]{0,17})(?:\.[0-9]{1,12})?")
EVIDENCE_FIELDS = {
    "ticker", "listingId", "securityId", "securityClass", "shareClassName", "mic", "currency", "unitNumerator",
    "unitDenominator", "price", "sessionDate", "closeAt", "zone", "priceType",
    "adjustmentBasis", "identitySource", "unitSource", "source", "sourceVersion",
    "licenseSource", "licenseScope", "reviewer",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encoded(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"),
                      sort_keys=True).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_bytes(path):
    with Path(path).open("rb") as source:
        data = source.read(FILE_LIMIT + 1)
    require(len(data) <= FILE_LIMIT, "Input exceeds 2 MiB")
    return data


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON field")
        result[key] = value
    return result


def read_json(data):
    def invalid_number(_):
        raise ValueError("Use exact JSON strings for fractional numbers")
    return json.loads(data, object_pairs_hook=unique_object, parse_float=invalid_number,
                      parse_constant=invalid_number)


def text(value, maximum=2048):
    return (isinstance(value, str) and 0 < len(value.encode("utf-8")) <= maximum
            and value == value.strip() and all(ord(c) >= 32 and ord(c) != 127 for c in value))


def check_source(value):
    require(text(value), "Missing evidence source")
    url = urlsplit(value)
    require(url.scheme == "https" and url.hostname and not url.username and not url.password,
            "Expected an HTTPS evidence locator")


def validate_seed(candidate, evidence):
    require(candidate["classification"] != "CONFLICT" and candidate.get("launchStatus") != "HISTORICAL_ONLY", "Unresolved ordinary-share policy conflict")
    require(isinstance(evidence, dict), "Expected an observation object")
    extra = set(evidence) - EVIDENCE_FIELDS
    require(extra <= {"carrySource", "carryReason", "reconciliationSource", "artifactSha256", "extractSha256"}
            and EVIDENCE_FIELDS <= set(evidence), "Invalid observation fields")
    for field in ("source", "identitySource", "unitSource", "licenseSource"):
        check_source(evidence[field])
    for field in ("reviewer", "sourceVersion", "shareClassName"):
        require(text(evidence[field], 256), "Missing reviewer or source edition")
    require(evidence["licenseScope"] == "REDISTRIBUTION_APPROVED", "Missing redistribution review")
    require(evidence["securityClass"] == "ORDINARY", "Missing reviewed ordinary-share classification")
    require(evidence["ticker"] == candidate["ticker"], "Ticker mismatch")
    for field in ("listingId", "securityId"):
        require(text(evidence[field]) and ID.fullmatch(evidence[field]), "Invalid listing/security ID")
    require(text(evidence["mic"]) and re.fullmatch(r"[A-Z0-9]{4}", evidence["mic"]), "Invalid MIC")
    if candidate["id"] in REPLACEMENTS.values():
        require(evidence["mic"] == "XNYS", "Replacement requires its approved NYSE listing")
    require(evidence["currency"] in CURRENCIES, "Unknown currency")
    numerator, denominator = evidence["unitNumerator"], evidence["unitDenominator"]
    require(all(type(n) is int and 1 <= n < 2**63 for n in (numerator, denominator))
            and gcd(numerator, denominator) == 1, "Invalid quote-unit ratio")
    price = evidence["price"]
    require(text(price) and PRICE.fullmatch(price) and any(ch in "123456789" for ch in price),
            "Expected a positive exact decimal close")
    hash_fields = {"artifactSha256", "extractSha256"} & set(evidence)
    require(len(hash_fields) == 1, "Require exactly one digest for source bytes or fact extract")
    field = hash_fields.pop()
    require(text(evidence[field]) and HASH.fullmatch(evidence[field]), "Invalid source digest")
    if field == "extractSha256":
        facts = {k: evidence[k] for k in ("source", "sourceVersion", "ticker", "sessionDate",
                                           "currency", "price")}
        require(digest(encoded(facts)) == evidence[field], "Extract digest mismatch")
    require(evidence["priceType"] == "REGULAR_SESSION_CLOSE", "Unsupported closing-price type")
    require(evidence["adjustmentBasis"] in {"UNADJUSTED", "RECONCILED_TO_CUTOFF"},
            "Unsupported adjustment basis")
    if evidence["adjustmentBasis"] == "RECONCILED_TO_CUTOFF":
        check_source(evidence.get("reconciliationSource"))
    else:
        require("reconciliationSource" not in evidence, "Unexpected reconciliation evidence")
    day = date.fromisoformat(evidence["sessionDate"])
    require(day.isoformat() == evidence["sessionDate"] and day.isoformat() <= CUTOFF,
            "Source session is after cutoff or malformed")
    require(text(evidence["zone"], 64), "Missing venue zone")
    zone = ZoneInfo(evidence["zone"])
    if evidence["closeAt"] is not None:
        require(text(evidence["closeAt"], 64), "Invalid close time")
        close = datetime.fromisoformat(evidence["closeAt"].replace("Z", "+00:00"))
        require(close.tzinfo is not None, "Missing close offset")
        local = close.astimezone(zone)
        require(local.date() == day and local.utcoffset() == close.utcoffset(),
                "Close must use the source session's local date and UTC offset")
    if day.isoformat() < CUTOFF:
        require(evidence.get("carryReason") in {"NO_SESSION", "NO_REGULAR_CLOSE"},
                "Prior close requires a reviewed cutoff absence")
        check_source(evidence.get("carrySource"))
        status = "CARRIED_FORWARD"
    else:
        require(not ({"carryReason", "carrySource"} & set(evidence)), "Unexpected carry-forward evidence")
        status = "PRICED"
    return {**evidence, "status": status, "cutoff": CUTOFF}


def historical_sources(review):
    history = review.get("historical")
    require(isinstance(history, dict) and history.get("priceDate") == "2025-12-31"
            and history.get("sourceCurrency") == "USD", "Missing original seed date or currency")
    artifacts = history.get("artifacts", {})
    for key in ("catalog", "sourceDocs", "importer", "repositoryLicense"):
        item = artifacts.get(key) if isinstance(artifacts, dict) else None
        require(isinstance(item, dict) and text(item.get("sha256")) and HASH.fullmatch(item["sha256"])
                and text(item.get("gitBlob")) and re.fullmatch("[0-9a-f]{40}", item["gitBlob"]),
                f"Missing historical {key} identity")
    fx = history.get("fx")
    require(isinstance(fx, dict) and fx.get("cadPerUsd") == "1.3706"
            and fx.get("observationDate") == "2025-12-31", "Historical FX mismatch")
    check_source(fx.get("source"))
    check_source(history.get("sourceList"))
    rights = history.get("reviewedRights", {})
    for key in ("originalRankSource", "historicalCloses", "historicalFX"):
        item = rights.get(key) if isinstance(rights, dict) else None
        require(isinstance(item, dict) and text(item.get("status")), "Missing historical rights review")
        check_source(item.get("terms"))


def inputs(ledger_path, review_path, evidence_path):
    ledger_bytes = read_bytes(ledger_path)
    review_bytes = read_bytes(review_path)
    evidence_bytes = read_bytes(evidence_path) if evidence_path else b"{}"
    review = read_json(review_bytes)
    evidence = read_json(evidence_bytes)
    require(isinstance(review, dict) and review.get("format") == "b1-seed-review-v1"
            and review.get("cutoff") == CUTOFF, "Unsupported review format or cutoff")
    require(digest(ledger_bytes) == review.get("ledgerSha256") == LEDGER_SHA,
            "Historical preservation ledger mismatch")
    historical_sources(review)
    originals = list(csv.DictReader(io.StringIO(ledger_bytes.decode("utf-8"))))
    candidates = review.get("candidates")
    require(isinstance(candidates, list) and len(candidates) == len(originals) == ROW_COUNT,
            "Expected 100 original dispositions and 100 candidates")
    ids = set()
    for rank, (old, candidate) in enumerate(zip(originals, candidates), 1):
        require(isinstance(candidate, dict), f"Invalid candidate at rank {rank}")
        old_id = old["id"]
        key = REPLACEMENTS.get(old_id, old_id)
        ticker = old["replacement_ticker"] or old["ticker"]
        require(int(old["rank"]) == rank and candidate.get("id") == key
                and candidate.get("ticker") == ticker and key not in ids,
                f"Identity mismatch at rank {rank}")
        check_source(candidate.get("source"))
        if candidate.get("classification") != "UNREVIEWED":
            check_source(candidate.get("classificationSource"))
        ids.add(key)
        launch = "HISTORICAL_ONLY" if key in HISTORICAL_ONLY else "CANDIDATE"
        require(candidate.get("launchStatus") == launch, f"Launch disposition mismatch at rank {rank}")
        require(candidate.get("classification") in CLASSIFICATIONS and text(candidate.get("reason"))
                and text(candidate.get("source")), f"Incomplete source review at rank {rank}")
    require(isinstance(evidence, dict) and set(evidence) <= ids, "Unexpected evidence identity")
    fingerprints = {"ledger": LEDGER_SHA, "review": digest(review_bytes),
                    "observations": digest(evidence_bytes), "preparer": digest(Path(__file__).read_bytes())}
    return originals, review, evidence, fingerprints


def prepare_row(old, candidate, evidence):
    key = candidate["id"]
    seed = {"cutoff": CUTOFF, "status": "SEED_UNAVAILABLE", "source": candidate["source"],
            "reason": candidate["reason"]}
    if key in evidence:
        try:
            seed = validate_seed(candidate, evidence[key])
        except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError, OverflowError) as error:
            raise ValueError(f"{key}: {str(error)[:160]}") from error
    return {"historical": old, "candidate": {"id": key, "name": old["replacement_name"] or old["name"],
            "ticker": candidate["ticker"], "launchStatus": candidate["launchStatus"],
            "classificationReview": candidate, "seed": seed}}


def open_work(work):
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(work / "preparation.sqlite", timeout=10)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS checkpoints(
            input TEXT NOT NULL, rank INTEGER NOT NULL, body BLOB NOT NULL, PRIMARY KEY(input,rank));
        CREATE TABLE IF NOT EXISTS reviews(
            digest TEXT PRIMARY KEY, predecessor TEXT);
        CREATE TABLE IF NOT EXISTS receipts(
            generation INTEGER PRIMARY KEY, digest TEXT NOT NULL UNIQUE);
    """)
    return db


def head(db):
    row = db.execute("SELECT digest FROM receipts ORDER BY generation DESC LIMIT 1").fetchone()
    return row[0] if row else None


def collect(db, key, originals, review, evidence, fingerprints):
    rows = db.execute("SELECT rank,body FROM checkpoints WHERE input=? ORDER BY rank", (key,)).fetchall()
    require([rank for rank, _ in rows] == list(range(1, ROW_COUNT + 1)), "STAGING_INCOMPLETE")
    decoded = []
    for rank, body in rows:
        index = rank - 1
        expected = prepare_row(originals[index], review["candidates"][index], evidence)
        require(body == encoded(expected), f"Checkpoint content mismatch at rank {rank}")
        decoded.append(expected)
    observations = [row["candidate"] for row in decoded]
    listings = [row["seed"]["listingId"] for row in observations if row["seed"]["status"] != "SEED_UNAVAILABLE"]
    require(len(listings) == len(set(listings)), "Duplicate priced listing identity")
    return {"format": "b1-private-preparation-v1", "cutoff": CUTOFF, "inputs": fingerprints,
            "distribution": "PRIVATE_REVIEW_ONLY", "historicalProvenance": review["historical"],
            "originals": [row["historical"] for row in decoded], "candidates": observations}


def artifact(work, token, data):
    folder = work / "prepared"
    folder.mkdir(mode=0o700, exist_ok=True)
    final = folder / (token + ".json")
    if final.exists():
        require(final.stat().st_size == len(data) and final.read_bytes() == data,
                "Prepared artifact content mismatch")
        return final
    fd, name = tempfile.mkstemp(dir=folder)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, final)
        if os.name == "posix":
            directory = os.open(folder, os.O_RDONLY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
    finally:
        temporary.unlink(missing_ok=True)
    return final


def run(args):
    originals, review, evidence, fingerprints = inputs(args.ledger, args.review, args.evidence)
    key = digest(encoded(fingerprints))
    work = args.work
    db = open_work(work)
    try:
        if args.action == "stage":
            for _ in range(args.batches):
                with db:
                    db.execute("BEGIN IMMEDIATE")
                    start = db.execute("SELECT count(*) FROM checkpoints WHERE input=?", (key,)).fetchone()[0]
                    until = min(start + BATCH, ROW_COUNT)
                    for index in range(start, until):
                        row = prepare_row(originals[index], review["candidates"][index], evidence)
                        body = encoded(row)
                        require(len(body) <= 4096, f"Prepared row exceeds 4 KiB at rank {index + 1}")
                        db.execute("INSERT INTO checkpoints VALUES(?,?,?)", (key, index + 1, body))
                if until == ROW_COUNT:
                    break
            return {"status": "READY" if until == ROW_COUNT else "STAGING", "staged": until, "input": key}

        with db:
            db.execute("BEGIN IMMEDIATE")
            manifest = collect(db, key, originals, review, evidence, fingerprints)
            data = encoded(manifest)
            token = digest(data)
            previous = head(db)
            if args.action == "review":
                db.execute("INSERT OR REPLACE INTO reviews VALUES (?,?)", (token, previous))
                counts = {}
                for candidate in manifest["candidates"]:
                    status = candidate["seed"]["status"]
                    counts[status] = counts.get(status, 0) + 1
                page = manifest["candidates"][args.offset:args.offset + args.limit]
                return {"status": "REVIEWED", "digest": token, "previous": previous, "counts": counts,
                        "historicalOnly": len(HISTORICAL_ONLY), "launchCandidates": ROW_COUNT - len(HISTORICAL_ONLY),
                        "rows": [{"id": c["id"], "status": c["seed"]["status"],
                                  "reason": c["seed"].get("reason")} for c in page]}
            require(args.digest == token, "MANIFEST_MISMATCH")
            receipt = db.execute("SELECT generation FROM receipts WHERE digest=?", (token,)).fetchone()
            if receipt:
                generation = receipt[0]
            else:
                frozen = db.execute("SELECT predecessor FROM reviews WHERE digest=?", (token,)).fetchone()
                require(frozen is not None and frozen[0] == previous, "Missing or stale review")
                cursor = db.execute("INSERT INTO receipts(digest) VALUES(?)", (token,))
                generation = cursor.lastrowid
            path = artifact(work, token, data)
            return {"status": "PREPARED", "digest": token, "generation": generation, "path": str(path)}
    finally:
        db.close()


def bounded_int(minimum, maximum):
    def parse(value):
        number = int(value)
        if not minimum <= number <= maximum:
            raise argparse.ArgumentTypeError(f"Expected {minimum} through {maximum}")
        return number
    return parse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("stage", "review", "publish"):
        sub = commands.add_parser(action)
        sub.add_argument("--work", type=Path, required=True)
        sub.add_argument("--ledger", type=Path, default=ROOT / "tools/market-catalog/data/b1-original-catalog.csv")
        sub.add_argument("--review", type=Path, default=ROOT / "tools/market-catalog/data/b1-seed-review.json")
        sub.add_argument("--evidence", type=Path, default=ROOT / "tools/market-catalog/data/b1-seed-evidence.json",
                         help="Reviewed observation object keyed by candidate ID")
        if action == "stage":
            sub.add_argument("--batches", type=bounded_int(1, 7), default=7)
        elif action == "review":
            sub.add_argument("--offset", type=bounded_int(0, ROW_COUNT), default=0)
            sub.add_argument("--limit", type=bounded_int(1, 16), default=16)
        else:
            sub.add_argument("--digest", required=True)
    try:
        print(json.dumps(run(parser.parse_args()), ensure_ascii=False))
        return 0
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error, RecursionError) as error:
        print("Preparation refused: " + str(error)[:240], file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
