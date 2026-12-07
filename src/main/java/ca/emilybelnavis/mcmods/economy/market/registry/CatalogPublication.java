package ca.emilybelnavis.mcmods.economy.market.registry;

import static ca.emilybelnavis.mcmods.economy.market.registry.RegistryPublication.*;

import ca.emilybelnavis.mcmods.economy.api.Identifiers.PlayerId;
import ca.emilybelnavis.mcmods.economy.journal.Journal;
import ca.emilybelnavis.mcmods.economy.journal.JournalEngine;
import ca.emilybelnavis.mcmods.economy.recovery.RecordCatalog;
import ca.emilybelnavis.mcmods.economy.storage.FoundationStore;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.*;
import java.util.function.BooleanSupplier;
import java.util.function.LongSupplier;

/**
 * World-local immutable release staging. Only an appended generation makes a sealed review visible.
 */
public final class CatalogPublication {
  private CatalogPublication() {}

  // Fifteen maximal 4 KiB rows plus separators fit inside one 64 KiB batch.
  static final int CHUNK = 15;
  private static final Journal.Kind STAGE = kind("stage");
  private static final Journal.Kind SEAL = kind("seal");
  private static final Journal.Kind ACTIVATE = kind("activate");

  private static Journal.Kind kind(String action) {
    return new Journal.Kind("economy:market_catalog", "economy:catalog/" + action);
  }

  public record Published(
      long generation, long ruleGeneration, long effectiveMillis, CatalogManifest manifest) {}

  public static List<String> statements() {
    var sql = new ArrayList<String>();
    sql.add(
        "CREATE TABLE market_catalog_chunks (digest TEXT NOT NULL, ordinal INTEGER NOT NULL"
            + " CHECK(ordinal BETWEEN 0 AND 800 AND ordinal%15=0), chunk_hash TEXT NOT NULL,"
            + " content TEXT NOT NULL, PRIMARY KEY(digest,ordinal))");
    sql.add(
        "CREATE TABLE market_catalog_seals (digest TEXT NOT NULL, previous INTEGER NOT NULL"
            + " CHECK(previous>=0), rule_generation INTEGER NOT NULL REFERENCES"
            + " registry_rule_generations(generation), rule_digest TEXT NOT NULL, effective_ms"
            + " INTEGER NOT NULL CHECK(effective_ms>=0), PRIMARY"
            + " KEY(digest,previous,rule_generation))");
    sql.add(
        "CREATE TABLE market_catalog_generations (generation INTEGER PRIMARY KEY"
            + " CHECK(generation>0), digest TEXT NOT NULL, previous INTEGER NOT NULL"
            + " CHECK(previous=generation-1), rule_generation INTEGER NOT NULL, effective_ms"
            + " INTEGER NOT NULL UNIQUE, actor TEXT NOT NULL, operation TEXT NOT NULL UNIQUE,"
            + " reason TEXT NOT NULL, FOREIGN KEY(digest,previous,rule_generation) REFERENCES"
            + " market_catalog_seals(digest,previous,rule_generation))");
    for (String table :
        List.of("market_catalog_chunks", "market_catalog_seals", "market_catalog_generations"))
      for (String action : List.of("UPDATE", "DELETE"))
        sql.add(
            "CREATE TRIGGER immutable_"
                + table
                + "_"
                + action.toLowerCase(Locale.ROOT)
                + " BEFORE "
                + action
                + " ON "
                + table
                + " BEGIN SELECT RAISE(ABORT,'immutable market catalog'); END");
    return List.copyOf(sql);
  }

  public static void validateSchema(Connection connection) throws SQLException {
    try (var query = connection.prepareStatement("SELECT 1 FROM sqlite_schema WHERE sql=?")) {
      for (String sql : statements()) {
        query.setString(1, sql);
        try (var found = query.executeQuery()) {
          if (!found.next()) throw new SQLException("Missing or changed market catalog schema");
        }
      }
    }
  }

  static Journal.Outcome stage(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      CatalogManifest release,
      int start) {
    if (start < 0 || start % CHUNK != 0 || start >= release.rows().size())
      throw new IllegalArgumentException("INVALID_CATALOG_OFFSET");
    var part = release.rows().subList(start, Math.min(start + CHUNK, release.rows().size()));
    String body = String.join("\n", part);
    String chunkHash = hash(body);
    String offset = Integer.toString(start);
    String digest = release.digest();
    return submit(
        store,
        actor,
        operation,
        current,
        STAGE,
        Map.of("digest", digest, "start", offset, "chunk", chunkHash),
        (intent, reads) -> {
          var existing =
              reads.query(
                  "SELECT chunk_hash FROM market_catalog_chunks WHERE digest=? AND ordinal=?",
                  List.of(digest, offset),
                  1);
          if (!existing.isEmpty() && !chunkHash.equals(existing.getFirst().get("chunk_hash")))
            return reject("MANIFEST_MISMATCH");
          return commit(
              STAGE,
              String.join("|", digest, offset, chunkHash),
              "CATALOG_STAGED",
              tx -> {
                if (existing.isEmpty())
                  tx.execute(
                      "INSERT INTO market_catalog_chunks VALUES(?,?,?,?)",
                      List.of(digest, offset, chunkHash, body));
              });
        });
  }

  static Journal.Outcome seal(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      CatalogManifest release,
      long previous,
      long ruleGeneration) {
    var key = key(release.digest(), previous, ruleGeneration);
    return submit(
        store,
        actor,
        operation,
        current,
        SEAL,
        intentFields(key),
        (intent, reads) -> {
          if (head(reads) != previous) return reject("STALE_REVISION");
          var rules = RegistryPublication.rulesAt(reads, release.effectiveMillis());
          if (rules.isEmpty()
              || rules.get().generation() != ruleGeneration
              || !rules.get().digest().equals(release.ruleDigest()))
            return reject("STALE_RULE_REVISION");
          try {
            release.validateRules(rules.get().manifest());
            if (previous != 0)
              release.validateSuccessorOf(readGeneration(reads, previous).orElseThrow().manifest());
          } catch (IllegalArgumentException mismatch) {
            return reject("CATALOG_REFERENCE_MISMATCH");
          }
          var chunks =
              reads.query(
                  "SELECT ordinal,chunk_hash FROM market_catalog_chunks WHERE digest=? ORDER BY"
                      + " ordinal",
                  List.of(release.digest()),
                  (CatalogManifest.MAX_ROWS + CHUNK - 1) / CHUNK);
          int index = 0;
          for (int start = 0; start < release.rows().size(); start += CHUNK) {
            if (index >= chunks.size()
                || Integer.parseInt(chunks.get(index).get("ordinal")) != start)
              return new JournalEngine.Retry(
                  new Journal.Result(1, "STAGING_INCOMPLETE", Integer.toString(start)));
            var part =
                release.rows().subList(start, Math.min(start + CHUNK, release.rows().size()));
            if (!hash(String.join("\n", part)).equals(chunks.get(index++).get("chunk_hash")))
              return reject("MANIFEST_MISMATCH");
          }
          boolean exists = !sealed(reads, key).isEmpty();
          return commit(
              SEAL,
              String.join("|", key),
              "CATALOG_SEALED",
              tx -> {
                if (!exists)
                  tx.execute(
                      "INSERT INTO market_catalog_seals VALUES(?,?,?,?,?)",
                      List.of(
                          key.get(0),
                          key.get(1),
                          key.get(2),
                          release.ruleDigest(),
                          Long.toString(release.effectiveMillis())));
              });
        });
  }

  private static List<String> key(String digest, long previous, long ruleGeneration) {
    requireDigest(digest);
    if (previous < 0 || ruleGeneration < 1)
      throw new IllegalArgumentException("INVALID_GENERATION");
    return List.of(digest, Long.toString(previous), Long.toString(ruleGeneration));
  }

  private static Map<String, String> intentFields(List<String> key) {
    return Map.of("digest", key.get(0), "previous", key.get(1), "rules", key.get(2));
  }

  private static List<Map<String, String>> sealed(JournalEngine.ReadView reads, List<String> key) {
    return reads.query(
        "SELECT effective_ms,rule_digest FROM market_catalog_seals WHERE digest=? AND previous=?"
            + " AND rule_generation=?",
        key,
        1);
  }

  static Journal.Outcome probe(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      String digest,
      long previous,
      long rules,
      String reason) {
    return submit(
        store,
        actor,
        operation,
        current,
        ACTIVATE,
        activationFields(key(digest, previous, rules), reason),
        (intent, reads) ->
            new JournalEngine.Decline(new Journal.Result(1, "CATALOG_PUBLICATION_PENDING", "")));
  }

  private static Map<String, String> activationFields(List<String> key, String reason) {
    if (reason == null
        || reason.isBlank()
        || reason.length() > 128
        || !reason.chars().allMatch(c -> c >= 32 && c <= 126))
      throw new IllegalArgumentException("INVALID_REVIEW_REASON");
    var fields = new HashMap<>(intentFields(key));
    fields.put("reason", reason);
    return fields;
  }

  static Journal.Outcome activate(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      String digest,
      long previous,
      long ruleGeneration,
      LongSupplier now,
      String reason) {
    var key = key(digest, previous, ruleGeneration);
    var fields = activationFields(key, reason);
    return submit(
        store,
        actor,
        operation,
        current,
        ACTIVATE,
        fields,
        (intent, reads) -> {
          var head =
              reads.query(
                  "SELECT generation,effective_ms FROM market_catalog_generations ORDER BY"
                      + " generation DESC LIMIT 1",
                  List.of(),
                  1);
          if ((head.isEmpty() ? 0 : Long.parseLong(head.getFirst().get("generation"))) != previous)
            return reject("STALE_REVISION");
          if (previous == Long.MAX_VALUE) return reject("OVERFLOW");
          var seals = sealed(reads, key);
          if (seals.isEmpty())
            return new JournalEngine.Retry(new Journal.Result(1, "CATALOG_UNSEALED", ""));
          String effective = seals.getFirst().get("effective_ms");
          long boundary = Long.parseLong(effective);
          if (boundary < now.getAsLong()
              || (!head.isEmpty()
                  && boundary <= Long.parseLong(head.getFirst().get("effective_ms"))))
            return reject("INVALID_EFFECTIVE_TIME");
          var rule =
              reads.query(
                  "SELECT generation,digest FROM registry_rule_generations WHERE effective_ms<=?"
                      + " ORDER BY effective_ms DESC LIMIT 1",
                  List.of(effective),
                  1);
          if (rule.isEmpty()
              || !key.get(2).equals(rule.getFirst().get("generation"))
              || !seals.getFirst().get("rule_digest").equals(rule.getFirst().get("digest")))
            return reject("STALE_RULE_REVISION");
          String next = Long.toString(previous + 1);
          return commit(
              ACTIVATE,
              String.join("|", digest, next, key.get(2), effective, reason),
              "CATALOG_ACTIVATED",
              tx ->
                  tx.execute(
                      "INSERT INTO market_catalog_generations VALUES(?,?,?,?,?,?,?,?)",
                      List.of(
                          next,
                          digest,
                          key.get(1),
                          key.get(2),
                          effective,
                          Journal.actorKey(actor),
                          operation.toString(),
                          reason)));
        });
  }

  private static long head(JournalEngine.ReadView reads) {
    var found =
        reads.query(
            "SELECT MAX(generation) AS generation FROM market_catalog_generations", List.of(), 1);
    String generation = found.getFirst().get("generation");
    return generation == null ? 0 : Long.parseLong(generation);
  }

  static long latest(FoundationStore store) {
    return store.transaction(tx -> head(tx::query));
  }

  static Optional<Journal.Outcome> receipt(FoundationStore store, PlayerId actor, UUID operation) {
    return RegistryPublication.recover(store, actor, operation, ACTIVATE);
  }

  public static Optional<Published> generation(FoundationStore store, long generation) {
    return store.transaction(tx -> readGeneration(tx::query, generation));
  }

  public static Optional<Published> at(FoundationStore store, long utcMillis) {
    return store.transaction(
        tx -> {
          var found =
              tx.query(
                  "SELECT generation FROM market_catalog_generations WHERE effective_ms<=? ORDER BY"
                      + " effective_ms DESC LIMIT 1",
                  List.of(Long.toString(utcMillis)),
                  1);
          return found.isEmpty()
              ? Optional.empty()
              : readGeneration(tx::query, Long.parseLong(found.getFirst().get("generation")));
        });
  }

  private static Optional<Published> readGeneration(JournalEngine.ReadView reads, long generation) {
    var found =
        reads.query(
            "SELECT digest,effective_ms,rule_generation FROM market_catalog_generations WHERE"
                + " generation=?",
            List.of(Long.toString(generation)),
            1);
    if (found.isEmpty()) return Optional.empty();
    var row = found.getFirst();
    String digest = row.get("digest");
    var rows = new ArrayList<String>();
    for (int start = 0; start < CatalogManifest.MAX_ROWS; start += CHUNK) {
      var chunk =
          reads.query(
              "SELECT content,chunk_hash FROM market_catalog_chunks WHERE digest=? AND ordinal=?",
              List.of(digest, Integer.toString(start)),
              1);
      if (chunk.isEmpty()) throw new IllegalStateException("Missing immutable catalog chunk");
      var body = chunk.getFirst().get("content");
      if (body.length() > 65536 || !hash(body).equals(chunk.getFirst().get("chunk_hash")))
        throw new IllegalStateException("Invalid catalog chunk");
      var part = body.split("\n", -1);
      if (part.length != Math.min(CHUNK, CatalogManifest.MAX_ROWS - start))
        throw new IllegalStateException("Invalid catalog chunk length");
      Collections.addAll(rows, part);
    }
    CatalogManifest manifest = CatalogManifest.compile(rows);
    long effective = Long.parseLong(row.get("effective_ms"));
    if (!digest.equals(manifest.digest()) || manifest.effectiveMillis() != effective)
      throw new IllegalStateException("Invalid catalog generation");
    return Optional.of(
        new Published(generation, Long.parseLong(row.get("rule_generation")), effective, manifest));
  }

  public static RecordCatalog register(RecordCatalog catalog) {
    return catalog
        .with(
            new RecordCatalog.Key(STAGE.operationType(), 1),
            payload -> {
              String[] p = payload.split("\\|", -1);
              if (p.length != 3) throw new IllegalArgumentException("Invalid catalog stage fact");
              requireDigest(p[0]);
              requireDigest(p[2]);
              int start = Integer.parseInt(p[1]);
              if (start < 0 || start >= CatalogManifest.MAX_ROWS || start % CHUNK != 0)
                throw new IllegalArgumentException("Invalid catalog offset");
            })
        .with(
            new RecordCatalog.Key(SEAL.operationType(), 1),
            payload -> {
              String[] p = payload.split("\\|", -1);
              if (p.length != 3) throw new IllegalArgumentException("Invalid catalog seal fact");
              key(p[0], Long.parseLong(p[1]), Long.parseLong(p[2]));
            })
        .with(
            new RecordCatalog.Key(ACTIVATE.operationType(), 1),
            payload -> {
              String[] p = payload.split("\\|", 5);
              if (p.length != 5
                  || Long.parseLong(p[1]) < 1
                  || Long.parseLong(p[2]) < 1
                  || Long.parseLong(p[3]) < 0
                  || p[4].isBlank()
                  || p[4].length() > 128
                  || !p[4].chars().allMatch(c -> c >= 32 && c <= 126))
                throw new IllegalArgumentException("Invalid catalog activation fact");
              requireDigest(p[0]);
            });
  }
}
