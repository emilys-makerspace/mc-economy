"""Focused private preparation, provenance and replay tests. No remote requests."""
import json
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest

import prepare_market_seeds as seeds


class PreparationTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name)
        self.observations = self.folder / "observations.json"
        self.base = dict(work=self.folder / "work", ledger=seeds.ROOT / "tools/market-catalog/data/b1-original-catalog.csv",
                         review=seeds.ROOT / "tools/market-catalog/data/b1-seed-review.json", evidence=None,
                         batches=7, offset=0, limit=4)

    def invoke(self, action, **settings):
        return seeds.run(SimpleNamespace(**{**self.base, **settings, "action": action}))

    @staticmethod
    def observation():
        # Local test fixture, deliberately in a non-reporting currency and minor quote unit.
        source = "https://example.invalid/reviewed-fixture"
        return dict(ticker="AMZN", listingId="fixture_listing", securityId="fixture_security",
                    securityClass="ORDINARY", shareClassName="Ordinary", mic="XPAR", currency="EUR", unitNumerator=1,
                    unitDenominator=100, price="23.456", sessionDate="2026-11-13",
                    closeAt="2026-11-13T17:30:00+01:00", zone="Europe/Paris",
                    priceType="REGULAR_SESSION_CLOSE", adjustmentBasis="UNADJUSTED",
                    identitySource=source, unitSource=source, source=source, sourceVersion="1",
                    artifactSha256="c" * 64, licenseSource=source,
                    licenseScope="REDISTRIBUTION_APPROVED", reviewer="fixture")

    def test_resume_replay_and_separation_of_replaced_prices(self):
        self.assertEqual(self.invoke("stage", batches=1)["staged"], 16)
        with self.assertRaisesRegex(ValueError, "STAGING_INCOMPLETE"):
            self.invoke("review")
        self.assertEqual(self.invoke("stage")["status"], "READY")
        review = self.invoke("review")
        first = self.invoke("publish", digest=review["digest"])
        self.assertEqual(first, self.invoke("publish", digest=review["digest"]))
        manifest = json.loads(Path(first["path"]).read_bytes())
        self.assertEqual(100, len(manifest["originals"]))
        self.assertEqual(100, len(manifest["candidates"]))
        for before, after in seeds.REPLACEMENTS.items():
            old = next(row for row in manifest["originals"] if row["id"] == before)
            new = next(row for row in manifest["candidates"] if row["id"] == after)
            self.assertTrue(old["usdClose"])
            self.assertNotIn("price", new["seed"])

        evidence = {"mineazon": self.observation()}
        self.observations.write_text(json.dumps(evidence))
        self.base["evidence"] = self.observations
        self.invoke("stage")
        second_review = self.invoke("review")
        self.assertEqual(second_review["counts"]["PRICED"], 1)
        second = self.invoke("publish", digest=second_review["digest"])
        retained = json.loads(Path(second["path"]).read_bytes())["candidates"][0]["seed"]
        self.assertEqual(("EUR", 1, 100, "23.456"), tuple(retained[k] for k in (
            "currency", "unitNumerator", "unitDenominator", "price")))
        self.base["evidence"] = None
        self.assertEqual(self.invoke("publish", digest=first["digest"]), first)
        with sqlite3.connect(self.base["work"] / "preparation.sqlite") as db:
            self.assertEqual(seeds.head(db), second["digest"])
            self.assertEqual(db.execute("SELECT count(*) FROM receipts").fetchone()[0], 2)

        evidence["mineazon"]["licenseScope"] = "UNKNOWN"
        self.observations.write_text(json.dumps(evidence))
        with self.assertRaisesRegex(ValueError, "redistribution"):
            self.invoke("stage", evidence=self.observations)
        with sqlite3.connect(self.base["work"] / "preparation.sqlite") as db:
            self.assertEqual(seeds.head(db), second["digest"])

    def test_carry_requires_eligible_prior_close_and_classification(self):
        candidate = {"id": "mineazon", "ticker": "AMZN", "classification": "UNREVIEWED"}
        evidence = self.observation()
        evidence.update(sessionDate="2026-11-12", closeAt="2026-11-12T17:30:00+01:00")
        with self.assertRaisesRegex(ValueError, "cutoff absence"):
            seeds.validate_seed(candidate, evidence)
        evidence.update(carryReason="NO_REGULAR_CLOSE", carrySource="https://example.invalid/latest-close")
        self.assertEqual(seeds.validate_seed(candidate, evidence)["status"], "CARRIED_FORWARD")
        candidate["classification"] = "CONFLICT"
        with self.assertRaisesRegex(ValueError, "policy conflict"):
            seeds.validate_seed(candidate, evidence)


if __name__ == "__main__":
    unittest.main()
