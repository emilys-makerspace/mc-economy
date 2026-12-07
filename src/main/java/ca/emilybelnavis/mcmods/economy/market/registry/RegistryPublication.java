package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.api.Identifiers.*;
import ca.emilybelnavis.mcmods.economy.journal.Journal;
import ca.emilybelnavis.mcmods.economy.journal.JournalEngine;
import ca.emilybelnavis.mcmods.economy.recovery.RecordCatalog;
import ca.emilybelnavis.mcmods.economy.storage.FoundationStore;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.*;
import java.util.function.BooleanSupplier;
import java.util.function.LongSupplier;

/** Worker-confined, append-only publication of previously reviewed venue and instrument rules. */
public final class RegistryPublication {
  private RegistryPublication() {}

  private static final String SERVICE = "economy:market_registry";
  private static final Journal.Kind STAGE = new Journal.Kind(SERVICE, "economy:registry/stage");
  private static final Journal.Kind SEAL = new Journal.Kind(SERVICE, "economy:registry/seal");
  private static final Journal.Kind ACTIVATE =
      new Journal.Kind(SERVICE, "economy:registry/activate");
  private static final int CHUNK = 16;

  public record Published(
      long generation, long effectiveMillis, String digest, RegistryManifest manifest) {}

  public static List<String> statements() {
    var statements = new ArrayList<String>();
    statements.add(
        "CREATE TABLE registry_rule_chunks (digest TEXT NOT NULL, ordinal INTEGER NOT NULL"
            + " CHECK(ordinal BETWEEN 0 AND 1008 AND ordinal%16=0), chunk_hash TEXT NOT NULL,"
            + " content TEXT NOT NULL, PRIMARY KEY(digest,ordinal,chunk_hash))");
    statements.add(
        "CREATE TABLE registry_rule_seals (digest TEXT PRIMARY KEY NOT NULL, row_count INTEGER NOT"
            + " NULL CHECK(row_count BETWEEN 1 AND 1024), chunks TEXT NOT NULL)");
    statements.add(
        "CREATE TABLE registry_rule_generations (generation INTEGER PRIMARY KEY"
            + " CHECK(generation>0), effective_ms INTEGER NOT NULL UNIQUE, digest TEXT NOT NULL"
            + " REFERENCES registry_rule_seals(digest), reason TEXT NOT NULL, actor TEXT NOT NULL,"
            + " operation TEXT NOT NULL UNIQUE)");
    for (String table :
        List.of("registry_rule_chunks", "registry_rule_seals", "registry_rule_generations")) {
      for (String action : List.of("UPDATE", "DELETE")) {
        statements.add(
            "CREATE TRIGGER immutable_"
                + table
                + "_"
                + action.toLowerCase(Locale.ROOT)
                + " BEFORE "
                + action
                + " ON "
                + table
                + " BEGIN SELECT RAISE(ABORT,'immutable registry rules'); END");
      }
    }
    return List.copyOf(statements);
  }

  public static void validateSchema(java.sql.Connection connection) throws java.sql.SQLException {
    try (var query = connection.prepareStatement("SELECT 1 FROM sqlite_schema WHERE sql=?")) {
      for (String declaration : statements()) {
        query.setString(1, declaration);
        try (var rows = query.executeQuery()) {
          if (!rows.next())
            throw new java.sql.SQLException("Missing or changed registry rule schema");
        }
      }
    }
  }

  static Journal.Outcome stage(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      String digest,
      int start,
      List<String> rows) {
    requireDigest(digest);
    var batch = List.copyOf(rows);
    if (batch.isEmpty()
        || batch.size() > CHUNK
        || start < 0
        || start % CHUNK != 0
        || start > RegistryManifest.MAX_ROWS - batch.size())
      throw new IllegalArgumentException("Invalid staging range");
    for (String row : batch) {
      if (row.isEmpty()
          || row.length() > RegistryManifest.MAX_ROW_BYTES
          || !row.chars().allMatch(c -> c >= 32 && c <= 126))
        throw new IllegalArgumentException("Invalid staging row");
    }
    String body = String.join("\n", batch);
    String hash = hash(body);
    String ordinal = Integer.toString(start);
    String count = Integer.toString(batch.size());
    var fields = Map.of("digest", digest, "start", ordinal, "size", count, "chunk", hash);
    return submit(
        store,
        actor,
        operation,
        current,
        STAGE,
        fields,
        (intent, reads) -> {
          // Address chunks by content as well as position. An incomplete or mistaken attempt cannot
          // poison this digest for a later correct import. Rows become visible only through a seal.
          var args = List.of(digest, ordinal, hash);
          boolean exists =
              !reads
                  .query(
                      "SELECT 1 AS present FROM registry_rule_chunks WHERE digest=? AND ordinal=?"
                          + " AND chunk_hash=?",
                      args,
                      1)
                  .isEmpty();
          return commit(
              STAGE,
              String.join("|", digest, ordinal, count, hash),
              "RULES_STAGED",
              tx -> {
                if (!exists)
                  tx.execute(
                      "INSERT INTO registry_rule_chunks VALUES(?,?,?,?)",
                      List.of(digest, ordinal, hash, body));
              });
        });
  }

  static Journal.Outcome seal(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      RegistryManifest reviewed) {
    String digest = reviewed.digest();
    var rows = reviewed.rows();
    if (rows.isEmpty() || rows.size() > RegistryManifest.MAX_ROWS)
      throw new IllegalArgumentException("Invalid manifest size");
    String count = Integer.toString(rows.size());
    return submit(
        store,
        actor,
        operation,
        current,
        SEAL,
        Map.of("digest", digest, "size", count),
        (intent, reads) -> {
          var hashes = new ArrayList<String>();
          for (int start = 0; start < rows.size(); start += CHUNK) {
            String body =
                String.join("\n", rows.subList(start, Math.min(start + CHUNK, rows.size())));
            String hash = hash(body);
            var chunk = chunk(reads, digest, start, hash);
            if (chunk.isEmpty())
              return new JournalEngine.Retry(
                  new Journal.Result(1, "STAGING_INCOMPLETE", Integer.toString(start)));
            if (!chunk.getFirst().get("content").equals(body)) return reject("MANIFEST_MISMATCH");
            hashes.add(hash);
          }
          String index = String.join(",", hashes);
          var existing =
              reads.query(
                  "SELECT chunks,row_count FROM registry_rule_seals WHERE digest=?",
                  List.of(digest),
                  1);
          if (!existing.isEmpty()
              && !(index.equals(existing.getFirst().get("chunks"))
                  && count.equals(existing.getFirst().get("row_count"))))
            return reject("MANIFEST_MISMATCH");
          return commit(
              SEAL,
              digest + "|" + count,
              "RULES_SEALED",
              tx -> {
                if (existing.isEmpty())
                  tx.execute(
                      "INSERT INTO registry_rule_seals VALUES(?,?,?)",
                      List.of(digest, count, index));
              });
        });
  }

  private static Map<String, String> activationFields(
      String digest, long previous, long effectiveMillis, String reason) {
    requireDigest(digest);
    if (previous < 0
        || effectiveMillis < 0
        || reason == null
        || reason.isBlank()
        || reason.getBytes(StandardCharsets.UTF_8).length > 256
        || reason.chars().anyMatch(Character::isISOControl))
      throw new IllegalArgumentException("Invalid publication review");
    return Map.of(
        "digest",
        digest,
        "previous",
        Long.toString(previous),
        "effective",
        Long.toString(effectiveMillis),
        "reason",
        reason);
  }

  static Journal.Outcome probe(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      String digest,
      long previous,
      long effectiveMillis,
      String reason) {
    return submit(
        store,
        actor,
        operation,
        current,
        ACTIVATE,
        activationFields(digest, previous, effectiveMillis, reason),
        (intent, reads) ->
            new JournalEngine.Decline(new Journal.Result(1, "RULE_PUBLICATION_PENDING", "")));
  }

  static Journal.Outcome activate(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      String digest,
      long previous,
      long effectiveMillis,
      LongSupplier now,
      String reason) {
    var fields = activationFields(digest, previous, effectiveMillis, reason);
    return submit(
        store,
        actor,
        operation,
        current,
        ACTIVATE,
        fields,
        (intent, reads) -> {
          var head = head(reads);
          long prior = head.isEmpty() ? 0 : Long.parseLong(head.getFirst().get("generation"));
          if (prior != previous) return reject("STALE_REVISION");
          if (prior == Long.MAX_VALUE) return reject("OVERFLOW");
          long clock = now.getAsLong();
          long boundary = effectiveMillis == 0 ? clock : effectiveMillis;
          if (boundary < 0
              || boundary < clock
              || (!head.isEmpty()
                  && boundary <= Long.parseLong(head.getFirst().get("effective_ms"))))
            return reject("INVALID_EFFECTIVE_TIME");
          var seals =
              reads.query(
                  "SELECT digest,row_count,chunks FROM registry_rule_seals WHERE digest=?",
                  List.of(digest),
                  1);
          if (seals.isEmpty())
            return new JournalEngine.Retry(new Journal.Result(1, "RULES_UNSEALED", ""));
          var newBindings = listingBindings(sealedRows(reads, seals.getFirst()));
          if (!removeMatchingBindings(reads, newBindings)) return reject("LISTING_ID_CONFLICT");
          String generation = Long.toString(prior + 1);
          String effective = Long.toString(boundary);
          return commit(
              ACTIVATE,
              String.join("|", digest, generation, effective, reason),
              "RULES_ACTIVATED",
              tx -> {
                for (var entry : newBindings.entrySet()) {
                  var binding = entry.getValue();
                  tx.execute(
                      "INSERT INTO registry_listing_bindings(listing,security,venue) VALUES(?,?,?)",
                      List.of(entry.getKey(), binding.security(), binding.venue()));
                }
                tx.execute(
                    "INSERT INTO registry_rule_generations VALUES(?,?,?,?,?,?)",
                    List.of(
                        generation,
                        effective,
                        digest,
                        reason,
                        Journal.actorKey(actor),
                        operation.toString()));
              });
        });
  }

  record Binding(String security, String venue) {}

  static Map<String, Binding> listingBindings(List<String> rows) {
    var bindings = new LinkedHashMap<String, Binding>();
    for (String row : rows) {
      if (row.startsWith("LISTING|")) {
        String[] fields = row.split("\\|", 5);
        bindings.put(fields[1], new Binding(fields[2], fields[3]));
      }
    }
    return bindings;
  }

  // Remove already-published bindings so only new IDs are inserted by the activation transaction.
  private static boolean removeMatchingBindings(
      JournalEngine.ReadView reads, Map<String, Binding> incoming) {
    var ids = List.copyOf(incoming.keySet());
    // FoundationStore permits at most 256 parameters per statement.
    for (int start = 0; start < ids.size(); start += 256) {
      var batch = ids.subList(start, Math.min(start + 256, ids.size()));
      String placeholders = String.join(",", Collections.nCopies(batch.size(), "?"));
      var published =
          reads.query(
              "SELECT listing, MIN(security) AS security, MIN(venue) AS venue, COUNT(*) AS variants"
                  + " FROM registry_listing_bindings WHERE listing IN ("
                  + placeholders
                  + ") GROUP BY listing",
              batch,
              batch.size());
      for (var row : published) {
        var binding = incoming.remove(row.get("listing"));
        if (!"1".equals(row.get("variants"))
            || !binding.security().equals(row.get("security"))
            || !binding.venue().equals(row.get("venue"))) return false;
      }
    }
    return true;
  }

  private static List<Map<String, String>> head(JournalEngine.ReadView reads) {
    return reads.query(
        "SELECT generation,effective_ms FROM registry_rule_generations ORDER BY generation DESC"
            + " LIMIT 1",
        List.of(),
        1);
  }

  record Head(long generation, long effectiveMillis) {}

  static Head latestHead(FoundationStore store) {
    return store.transaction(
        tx -> {
          var result = head(tx::query);
          if (result.isEmpty()) return new Head(0, -1);
          var row = result.getFirst();
          return new Head(
              Long.parseLong(row.get("generation")), Long.parseLong(row.get("effective_ms")));
        });
  }

  /** Includes a scheduled generation, even if its effective boundary is in the future. */
  public static long latest(FoundationStore store) {
    return latestHead(store).generation();
  }

  public static Optional<Published> at(FoundationStore store, long utcMillis) {
    return read(store, "effective_ms<=? ORDER BY effective_ms DESC LIMIT 1", utcMillis);
  }

  public static Optional<Published> generation(FoundationStore store, long generation) {
    return read(store, "generation=? LIMIT 1", generation);
  }

  private static Optional<Published> read(FoundationStore store, String selector, long value) {
    return store.transaction(tx -> read(tx::query, selector, value));
  }

  static Optional<Published> rulesAt(JournalEngine.ReadView reads, long utcMillis) {
    return read(reads, "effective_ms<=? ORDER BY effective_ms DESC LIMIT 1", utcMillis);
  }

  private static Optional<Published> read(
      JournalEngine.ReadView reads, String selector, long value) {
    var matches =
        reads.query(
            "SELECT generation,effective_ms,digest,row_count,chunks FROM"
                + " registry_rule_generations JOIN registry_rule_seals USING(digest) WHERE "
                + selector,
            List.of(Long.toString(value)),
            1);
    if (matches.isEmpty()) return Optional.empty();
    var release = matches.getFirst();
    String digest = release.get("digest");
    var manifest = RegistryManifest.compile(sealedRows(reads, release));
    if (!manifest.digest().equals(digest))
      throw new IllegalStateException("Registry manifest digest mismatch");
    return Optional.of(
        new Published(
            Long.parseLong(release.get("generation")),
            Long.parseLong(release.get("effective_ms")),
            digest,
            manifest));
  }

  static List<String> sealedRows(JournalEngine.ReadView reads, Map<String, String> release) {
    String digest = release.get("digest");
    int count = Integer.parseInt(release.get("row_count"));
    var hashes = release.get("chunks").split(",", -1);
    if (count < 1
        || count > RegistryManifest.MAX_ROWS
        || hashes.length != (count + CHUNK - 1) / CHUNK)
      throw new IllegalStateException("Invalid registry generation size");
    var rows = new ArrayList<String>(count);
    int bytes = 0;
    for (int i = 0; i < hashes.length; i++) {
      var data = chunk(reads, digest, i * CHUNK, hashes[i]);
      if (data.isEmpty()) throw new IllegalStateException("Missing registry generation chunk");
      String body = data.getFirst().get("content");
      if (!hash(body).equals(hashes[i]))
        throw new IllegalStateException("Registry chunk digest mismatch");
      var part = body.split("\n", -1);
      if (part.length != Math.min(CHUNK, count - i * CHUNK))
        throw new IllegalStateException("Registry chunk length mismatch");
      bytes = Math.addExact(bytes, body.length() - part.length + 1);
      if (bytes > RegistryManifest.MAX_BYTES)
        throw new IllegalStateException("Registry manifest size exceeded");
      Collections.addAll(rows, part);
    }
    return rows;
  }

  private static List<Map<String, String>> chunk(
      JournalEngine.ReadView reads, String digest, int start, String hash) {
    return reads.query(
        "SELECT content FROM registry_rule_chunks WHERE digest=? AND ordinal=? AND chunk_hash=?",
        List.of(digest, Integer.toString(start), hash),
        1);
  }

  /**
   * Command layer authenticates the connected operator before submitting the worker read and before
   * delivery.
   */
  static Optional<Journal.Outcome> recover(FoundationStore store, PlayerId actor, UUID operation) {
    return recover(store, actor, operation, ACTIVATE);
  }

  static Optional<Journal.Outcome> recover(
      FoundationStore store, PlayerId actor, UUID operation, Journal.Kind activation) {
    return store.transaction(
        tx -> {
          var found =
              tx.query(
                  "SELECT"
                      + " request_id,status,transaction_id,sequence,result_version,result_code,result_payload"
                      + " FROM operation_outcomes WHERE world_id=? AND operation_id=? AND actor=?"
                      + " AND service=? AND operation_type=?",
                  List.of(
                      store.snapshot().worldId().value().toString(),
                      operation.toString(),
                      Journal.actorKey(actor),
                      activation.service(),
                      activation.operationType()),
                  1);
          if (found.isEmpty()) return Optional.empty();
          var row = found.getFirst();
          var status = Journal.Status.valueOf(row.get("status"));
          boolean committed = status == Journal.Status.COMMITTED;
          return Optional.of(
              new Journal.Outcome(
                  new OperationId(operation),
                  new RequestId(UUID.fromString(row.get("request_id"))),
                  status,
                  committed ? new TransactionId(UUID.fromString(row.get("transaction_id"))) : null,
                  committed ? new JournalSequence(Long.parseLong(row.get("sequence"))) : null,
                  new Journal.Result(
                      Integer.parseInt(row.get("result_version")),
                      row.get("result_code"),
                      row.get("result_payload"))));
        });
  }

  static Journal.Outcome submit(
      FoundationStore store,
      PlayerId actor,
      UUID operation,
      BooleanSupplier current,
      Journal.Kind kind,
      Map<String, String> fields,
      JournalEngine.Handler handler) {
    Objects.requireNonNull(current);
    JournalEngine.Handler checked =
        (intent, reads) -> {
          if (!current.getAsBoolean())
            return new JournalEngine.Decline(new Journal.Result(1, "ACCESS_DENIED", ""));
          var decision = handler.prepare(intent, reads);
          if (!current.getAsBoolean())
            return new JournalEngine.Decline(new Journal.Result(1, "ACCESS_DENIED", ""));
          return decision;
        };
    var engine =
        new JournalEngine(
            store,
            (a, k) -> actor.equals(a) && kind.equals(k) && current.getAsBoolean(),
            Map.of(kind, new JournalEngine.Registration(1, checked)));
    return engine.submit(
        new Journal.Intent(
            new OperationId(operation),
            new RequestId(UUID.randomUUID()),
            actor,
            kind,
            new Journal.CanonicalRequest(1, fields),
            null,
            null));
  }

  static JournalEngine.Commit commit(
      Journal.Kind kind, String payload, String code, JournalEngine.Projection projection) {
    return new JournalEngine.Commit(
        List.of(new Journal.Record(kind.operationType(), 1, payload)),
        new Journal.Result(1, code, payload),
        projection);
  }

  static JournalEngine.Reject reject(String code) {
    return new JournalEngine.Reject(new Journal.Result(1, code, ""));
  }

  static String hash(String text) {
    try {
      return HexFormat.of()
          .formatHex(
              MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8)));
    } catch (NoSuchAlgorithmException e) {
      throw new AssertionError(e);
    }
  }

  static void requireDigest(String digest) {
    if (digest == null || !digest.matches("[a-f0-9]{64}"))
      throw new IllegalArgumentException("Invalid registry digest");
  }

  public static RecordCatalog register(RecordCatalog catalog) {
    return catalog
        .with(
            new RecordCatalog.Key(STAGE.operationType(), 1),
            payload -> {
              var p = payload.split("\\|", -1);
              if (p.length != 4) throw new IllegalArgumentException("Invalid stage fact");
              requireDigest(p[0]);
              int start = Integer.parseInt(p[1]);
              int count = Integer.parseInt(p[2]);
              if (start < 0
                  || start % CHUNK != 0
                  || count < 1
                  || count > CHUNK
                  || start > RegistryManifest.MAX_ROWS - count)
                throw new IllegalArgumentException("Invalid staging range");
              requireDigest(p[3]);
            })
        .with(
            new RecordCatalog.Key(SEAL.operationType(), 1),
            payload -> {
              var p = payload.split("\\|", -1);
              if (p.length != 2) throw new IllegalArgumentException("Invalid seal fact");
              requireDigest(p[0]);
              int count = Integer.parseInt(p[1]);
              if (count < 1 || count > RegistryManifest.MAX_ROWS)
                throw new IllegalArgumentException("Invalid seal size");
            })
        .with(
            new RecordCatalog.Key(ACTIVATE.operationType(), 1),
            payload -> {
              var p = payload.split("\\|", 4);
              if (p.length != 4
                  || p[3].isBlank()
                  || p[3].getBytes(StandardCharsets.UTF_8).length > 256
                  || p[3].chars().anyMatch(Character::isISOControl))
                throw new IllegalArgumentException("Invalid activation fact");
              requireDigest(p[0]);
              if (Long.parseLong(p[1]) < 1 || Long.parseLong(p[2]) < 0)
                throw new IllegalArgumentException("Invalid generation");
            });
  }
}
