package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.api.Identifiers.PlayerId;
import ca.emilybelnavis.mcmods.economy.journal.Journal;
import ca.emilybelnavis.mcmods.economy.journal.JournalEngine;
import ca.emilybelnavis.mcmods.economy.recovery.RecordCatalog;
import ca.emilybelnavis.mcmods.economy.storage.FoundationStore;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.BooleanSupplier;

/**
 * Connected-operator inspection receipts. Source and rights dossiers stay out of journal results.
 */
public final class CatalogDiagnostics {
  private static final Journal.Kind KIND =
      new Journal.Kind("economy:market_catalog", "economy:catalog/diagnostic");

  private CatalogDiagnostics() {}

  public static RecordCatalog register(RecordCatalog catalog) {
    return catalog.with(
        new RecordCatalog.Key(KIND.operationType(), 1),
        payload -> {
          // The canonical request names the inspected target. The record pins its SHA-256.
          RegistryPublication.requireDigest(payload);
        });
  }

  static String release(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      long generation) {
    return inspectPublished(store, actor, operation, current, generation, null);
  }

  static String listing(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      long generation,
      String listing) {
    if (listing == null || !listing.matches("[a-z][a-z0-9_-]{0,63}"))
      throw new IllegalArgumentException("INVALID_LISTING_ID");
    return inspectPublished(store, actor, operation, current, generation, listing);
  }

  private static String inspectPublished(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      long generation,
      String listing) {
    if (generation < 1) throw new IllegalArgumentException("INVALID_GENERATION");
    String target = listing == null ? "release" : "listing/" + listing;
    String id = Long.toString(generation);
    var outcome =
        RegistryPublication.submit(
            store,
            actor,
            operation,
            current,
            KIND,
            Map.of("target", target, "generation", id),
            (intent, reads) -> {
              var found =
                  reads.query(
                      "SELECT digest FROM market_catalog_generations WHERE generation=?",
                      List.of(id),
                      1);
              return audited(
                  intent,
                  found.isEmpty() ? "GENERATION_UNAVAILABLE" : "PUBLISHED",
                  found.isEmpty() ? "" : found.getFirst().get("digest"));
            });
    if (!current.getAsBoolean()) return "ACCESS_DENIED";
    if (outcome.status() != Journal.Status.COMMITTED
        || !outcome.result().code().equals("PUBLISHED")) return outcome.result().code();
    var release = CatalogPublication.generation(store, generation).orElseThrow();
    var manifest = release.manifest();
    if (!manifest.digest().equals(outcome.result().payload()))
      throw new IllegalStateException("CATALOG_DIGEST_MISMATCH");
    var rules = RegistryPublication.generation(store, release.ruleGeneration()).orElseThrow();
    manifest.validateRules(rules.manifest());
    String context =
        " generation="
            + generation
            + " digest="
            + manifest.digest()
            + " effectiveMillis="
            + release.effectiveMillis()
            + " ruleGeneration="
            + release.ruleGeneration()
            + " ruleDigest="
            + manifest.ruleDigest();
    String report;
    if (listing == null) {
      var header = manifest.rows().getFirst().split("\\|", -1);
      report =
          "CATALOG_RELEASE"
              + context
              + " listings="
              + (manifest.rows().size() - 1)
              + " sourceRevision="
              + header[4]
              + " policyRevision="
              + header[5]
              + " reviewer="
              + header[6];
    } else {
      var fields =
          manifest.rows().stream()
              .map(row -> row.split("\\|", -1))
              .filter(row -> row[0].equals("LIST") && row[3].equals(listing))
              .findFirst()
              .orElse(null);
      if (fields == null) {
        report = "UNKNOWN_ID" + context + " listing=" + listing;
      } else {
        var calendar = rules.manifest().calendar().lookup(fields[1], release.effectiveMillis());
        report =
            "CATALOG_LISTING"
                + context
                + " listing="
                + listing
                + " venue="
                + fields[1]
                + " symbol="
                + fields[2]
                + " currency="
                + fields[13]
                + " seed="
                + fields[20]
                + " shares="
                + fields[18]
                + " calendar="
                + calendar.status()
                + " source="
                + fields[25]
                + " sourceDigest="
                + fields[26]
                + " license="
                + fields[27]
                + " licenseDigest="
                + fields[28]
                + " rights="
                + fields[29];
      }
    }
    return current.getAsBoolean() ? report : "ACCESS_DENIED";
  }

  static String staging(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      String digest,
      long previous,
      long ruleGeneration) {
    RegistryPublication.requireDigest(digest);
    if (previous < 0 || ruleGeneration < 1)
      throw new IllegalArgumentException("INVALID_GENERATION");
    var key = List.of(digest, Long.toString(previous), Long.toString(ruleGeneration));
    var outcome =
        RegistryPublication.submit(
            store,
            actor,
            operation,
            current,
            KIND,
            Map.of(
                "target", "staging", "digest", digest, "previous", key.get(1), "rules", key.get(2)),
            (intent, reads) -> {
              String chunks =
                  reads
                      .query(
                          "SELECT COUNT(*) AS n FROM market_catalog_chunks WHERE digest=?",
                          List.of(digest),
                          1)
                      .getFirst()
                      .get("n");
              var seal =
                  reads.query(
                      "SELECT effective_ms FROM market_catalog_seals WHERE digest=? AND previous=? AND rule_generation=?",
                      key,
                      1);
              var release =
                  reads.query(
                      "SELECT generation FROM market_catalog_generations WHERE digest=? AND previous=? AND rule_generation=?",
                      key,
                      1);
              String state =
                  !release.isEmpty()
                      ? "PUBLISHED"
                      : !seal.isEmpty()
                          ? "SEALED"
                          : chunks.equals("0") ? "STAGING_UNAVAILABLE" : "STAGED";
              int expected = Math.ceilDiv(CatalogManifest.MAX_ROWS, CatalogPublication.CHUNK);
              String detail =
                  "digest="
                      + digest
                      + " previous="
                      + previous
                      + " ruleGeneration="
                      + ruleGeneration
                      + " chunkScope=digest chunks="
                      + chunks
                      + "/"
                      + expected
                      + " state="
                      + state
                      + (release.isEmpty()
                          ? ""
                          : " generation=" + release.getFirst().get("generation"));
              return audited(intent, "CATALOG_STAGING", detail);
            });
    if (!current.getAsBoolean()) return "ACCESS_DENIED";
    return outcome.status() == Journal.Status.COMMITTED
        ? outcome.result().code() + " " + outcome.result().payload()
        : outcome.result().code();
  }

  private static JournalEngine.Commit audited(Journal.Intent intent, String code, String payload) {
    return new JournalEngine.Commit(
        List.of(
            new Journal.Record(
                KIND.operationType(), 1, RegistryPublication.hash(intent.canonical()))),
        new Journal.Result(1, code, payload),
        tx -> {});
  }
}
