package ca.emilybelnavis.mcmods.economy.market.registry;

import static org.junit.jupiter.api.Assertions.*;

import ca.emilybelnavis.mcmods.economy.api.Identifiers.PlayerId;
import ca.emilybelnavis.mcmods.economy.journal.Journal;
import ca.emilybelnavis.mcmods.economy.storage.SqliteStorage;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.BufferedReader;
import java.io.FileNotFoundException;
import java.io.InputStreamReader;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.*;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class CatalogPublicationTest {
  @TempDir Path world;
  private final PlayerId actor = new PlayerId(UUID.randomUUID());
  private static final long TIME = Instant.parse("2026-12-10T00:00:00Z").toEpochMilli();
  private static final Pattern CSV_COMMA = Pattern.compile(",(?=(?:[^\"]*\"[^\"]*\")*[^\"]*$)");

  private record Fixture(RegistryManifest rules, CatalogManifest release) {}

  // The test reuses the pinned venue/FIGI roster. Synthetic contract terms exist only in this
  // temporary world and never appear in a launch resource or a real metadata review.
  private static Fixture fixture(boolean includeRelationship) throws Exception {
    var keys = new HashMap<String, Map<String, String>>();
    for (var r : csv("identity-mappings.csv")) keys.put(slot(r), r);
    var originals = new HashMap<String, Map<String, String>>();
    for (var r : csv("us.csv")) if (!r.get("seedReviewId").isEmpty()) originals.put(slot(r), r);
    var peers = new HashMap<String, String>();
    for (var r : csv("relationship-evidence.csv"))
      peers.put(slot(r), r.get("otherVenue") + "|" + r.get("otherSymbol"));
    JsonObject seeds;
    try (var reader = fixtureReader("b1-seed-evidence.json")) {
      seeds = JsonParser.parseReader(reader).getAsJsonObject();
    }
    var rows = new ArrayList<String>();
    var rules = new ArrayList<>(VenueCalendar.bundledRows());
    var instruments = new ArrayList<>(csv("figi-evidence.csv"));
    instruments.addAll(csv("london-figi.csv"));
    for (var r : instruments) {
      String slot = slot(r), peer = peers.get(slot);
      var old = originals.get(slot);
      var mapped = keys.get(slot);
      var peerMap = peer == null ? null : keys.get(peer);
      String pair = peer == null || slot.compareTo(peer) < 0 ? slot : peer;
      String fixtureCompany = "issuer_" + RegistryPublication.hash(pair).substring(0, 20);
      String company =
          old != null
              ? old.get("seedReviewId")
              : mapped != null
                  ? mapped.get("companyId")
                  : peerMap != null ? peerMap.get("companyId") : fixtureCompany;
      String cls =
          mapped != null
              ? mapped.get("shareClassId")
              : "class_" + r.get("shareClassFigi").toLowerCase(Locale.ROOT);
      String sec =
          mapped != null
              ? mapped.get("securityId")
              : "security_" + r.get("shareClassFigi").toLowerCase(Locale.ROOT);
      String listing =
          mapped != null
              ? mapped.get("listingId")
              : "listing_" + r.get("listingFigi").toLowerCase(Locale.ROOT);
      var seed = seeds.getAsJsonObject(company);
      String display = old == null ? "Fixture " + listing : old.get("displayName");
      String price =
          seed == null
              ? "-"
              : new BigDecimal(seed.get("price").getAsString())
                  .stripTrailingZeros()
                  .toPlainString();
      String currency = seed == null ? "USD" : seed.get("currency").getAsString();
      String numerator = seed == null ? "1" : seed.get("unitNumerator").getAsString();
      String denominator = seed == null ? "1" : seed.get("unitDenominator").getAsString();
      String source = "https://example.invalid/test-only";
      String hash = RegistryPublication.hash(source);
      rules.add(
          String.join(
              "|",
              "LISTING",
              listing,
              sec,
              r.get("venue"),
              "0",
              !includeRelationship && slot.equals("hong_kong|00005") ? Long.toString(TIME) : "-",
              currency,
              numerator,
              denominator,
              "0.01",
              "1",
              source));
      rows.add(
          String.join(
              "|",
              "LIST",
              r.get("venue"),
              r.get("symbol"),
              listing,
              sec,
              cls,
              company,
              r.get("listingFigi"),
              r.get("shareClassFigi"),
              label("Fixture issuer " + company),
              label(display),
              label("Fixture industry"),
              slot.equals("hong_kong|00005") ? "SECONDARY" : "PRIMARY",
              currency,
              numerator,
              denominator,
              "0.01",
              "1",
              "UNAVAILABLE",
              "-",
              seed == null ? "SEED_UNAVAILABLE" : "PRICED",
              price,
              seed == null ? "-" : seed.get("sessionDate").getAsString(),
              seed == null ? "-" : seed.get("adjustmentBasis").getAsString(),
              "UNSUPPORTED",
              source,
              hash,
              source,
              hash,
              "REDISTRIBUTION_APPROVED",
              old == null ? "NEW" : "PRESERVED"));
    }
    if (includeRelationship) {
      String[] from = rows.getFirst().split("\\|", -1);
      String[] to =
          rows.stream()
              .map(row -> row.split("\\|", -1))
              .filter(fields -> !fields[4].equals(from[4]))
              .findFirst()
              .orElseThrow();
      from[24] = to[3] + "=RESTRICTED";
      rows.set(0, String.join("|", from));
      rules.add(
          String.join(
              "|",
              "REL",
              from[3],
              to[3],
              "0",
              "-",
              "NONFUNGIBLE",
              "-",
              "-",
              "RESTRICTED",
              from[25]));
      // The reverse rule exists, but the catalog grants no direction from the target.
      rules.add(
          String.join(
              "|",
              "REL",
              to[3],
              from[3],
              "0",
              "-",
              "NONFUNGIBLE",
              "-",
              "-",
              "RESTRICTED",
              from[25]));
    }
    RegistryManifest manifest = RegistryManifest.compile(rules);
    rows.add(
        String.join(
            "|",
            "RELEASE",
            "1",
            manifest.digest(),
            Long.toString(TIME),
            RegistryPublication.hash("sources"),
            RegistryPublication.hash("policy"),
            "test_operator"));
    return new Fixture(manifest, CatalogManifest.compile(rows));
  }

  private static String slot(Map<String, String> r) {
    return r.get("venue") + "|" + r.get("symbol");
  }

  private static String label(String s) {
    return Base64.getUrlEncoder()
        .withoutPadding()
        .encodeToString(s.getBytes(StandardCharsets.UTF_8));
  }

  private static BufferedReader fixtureReader(String filename) throws FileNotFoundException {
    String path = "/market/registry/" + filename;
    var stream = CatalogPublicationTest.class.getResourceAsStream(path);
    if (stream == null) throw new FileNotFoundException(path);
    return new BufferedReader(new InputStreamReader(stream, StandardCharsets.UTF_8));
  }

  private static List<Map<String, String>> csv(String filename) throws Exception {
    List<String> lines;
    try (var reader = fixtureReader(filename)) {
      lines = reader.lines().toList();
    }
    String[] columns = lines.getFirst().split(",");
    var result = new ArrayList<Map<String, String>>();
    for (var line : lines.subList(1, lines.size())) {
      var fields = CSV_COMMA.split(line, -1);
      assertEquals(columns.length, fields.length);
      var row = new HashMap<String, String>();
      for (int i = 0; i < columns.length; i++) {
        String field = fields[i];
        if (field.startsWith("\""))
          field = field.substring(1, field.length() - 1).replace("\"\"", "\"");
        row.put(columns[i], field);
      }
      result.add(row);
    }
    return result;
  }

  private void publishRules(
      SqliteStorage store, RegistryManifest manifest, long previous, long boundary) {
    for (int start = 0; start < manifest.rows().size(); start += 16) {
      var chunk = manifest.rows().subList(start, Math.min(start + 16, manifest.rows().size()));
      assertEquals(
          Journal.Status.COMMITTED,
          RegistryPublication.stage(
                  store, actor, UUID.randomUUID(), () -> true, manifest.digest(), start, chunk)
              .status());
    }
    assertEquals(
        Journal.Status.COMMITTED,
        RegistryPublication.seal(store, actor, UUID.randomUUID(), () -> true, manifest).status());
    assertEquals(
        Journal.Status.COMMITTED,
        RegistryPublication.activate(
                store,
                actor,
                UUID.randomUUID(),
                () -> true,
                manifest.digest(),
                previous,
                boundary,
                () -> 0L,
                "fixture")
            .status());
  }

  private void publishCatalog(SqliteStorage store, CatalogManifest manifest, long prior) {
    for (int start = 0; start < manifest.rows().size(); start += CatalogPublication.CHUNK) {
      assertEquals(
          Journal.Status.COMMITTED,
          CatalogPublication.stage(store, actor, UUID.randomUUID(), () -> true, manifest, start)
              .status());
    }
    assertEquals(
        Journal.Status.COMMITTED,
        CatalogPublication.seal(store, actor, UUID.randomUUID(), () -> true, manifest, prior, 1)
            .status());
    assertEquals(
        Journal.Status.COMMITTED,
        CatalogPublication.activate(
                store,
                actor,
                UUID.randomUUID(),
                () -> true,
                manifest.digest(),
                prior,
                1,
                () -> 2,
                "fixture")
            .status());
  }

  private static MarketRegistryQueries.Request listings(
      String id, String venue, long time, long generation, String cursor) {
    return new MarketRegistryQueries.Request(
        MarketRegistryQueries.Kind.LISTING, id, null, venue, null, time, generation, 2, cursor);
  }

  @Test
  void registryPagesAndDiagnosticsStayBoundToTheWorldActorAndPublishedRelease() throws Exception {
    var f = fixture(true);
    var queries = new MarketRegistryQueries();
    var store = new SqliteStorage();
    store.initialize(world.toRealPath());
    String cursor;
    try {
      publishRules(store, f.rules(), 0, 1);
      publishCatalog(store, f.release(), 0);
      var first = queries.query(store, actor, listings(null, null, TIME, 1, null));
      cursor = first.nextCursor();
      assertNotNull(cursor);
      assertEquals(1, first.generation());
      assertEquals(2, first.rows().size());
      var continuation = listings(null, null, TIME, 1, cursor);
      var second = queries.query(store, actor, continuation);
      assertEquals(2, second.rows().size());
      assertTrue(first.rows().getLast().key().compareTo(second.rows().getFirst().key()) < 0);
      assertThrows(UnsupportedOperationException.class, first.rows()::clear);
      assertEquals(
          "CURSOR_INVALID",
          assertThrows(
                  IllegalArgumentException.class,
                  () -> queries.query(store, new PlayerId(UUID.randomUUID()), continuation))
              .getMessage());
      assertEquals(
          "CURSOR_INVALID",
          assertThrows(
                  IllegalArgumentException.class,
                  () -> queries.query(store, actor, listings(null, "london", TIME, 1, cursor)))
              .getMessage());
      String forged = (cursor.startsWith("A") ? "B" : "A") + cursor.substring(1);
      assertEquals(
          "CURSOR_INVALID",
          assertThrows(
                  IllegalArgumentException.class,
                  () -> queries.query(store, actor, listings(null, null, TIME, 1, forged)))
              .getMessage());

      var retired =
          queries
              .query(
                  store,
                  actor,
                  new MarketRegistryQueries.Request(
                      MarketRegistryQueries.Kind.COMPANY,
                      "energy_hopper",
                      null,
                      null,
                      MarketRegistryQueries.Status.RETIRED,
                      TIME,
                      1,
                      1,
                      null))
              .rows()
              .getFirst();
      assertEquals("energy_hopper", retired.companyId());
      assertNull(retired.listingId());
      assertEquals(Set.of(MarketRegistryQueries.Status.RETIRED), retired.statuses());

      var related =
          f.release().rows().stream()
              .skip(1)
              .map(row -> row.split("\\|", -1))
              .filter(fields -> fields[24].endsWith("=RESTRICTED"))
              .findFirst()
              .orElseThrow();
      String from = related[3], to = related[24].split("=")[0];
      var forward = MarketRelationshipQuery.lookup(queries, store, actor, 1, TIME, from, to);
      assertEquals(InstrumentRules.Status.NONFUNGIBLE, forward.status());
      assertEquals("locator-sha256:" + related[26], forward.terms().orElseThrow().evidenceRef());
      var reverse = MarketRelationshipQuery.lookup(queries, store, actor, 1, TIME, to, from);
      assertEquals(InstrumentRules.Status.UNKNOWN_RELATIONSHIP, reverse.status());
      assertTrue(reverse.terms().isEmpty());
      assertEquals(
          "UNKNOWN_ID",
          assertThrows(
                  IllegalArgumentException.class,
                  () ->
                      MarketRelationshipQuery.lookup(
                          queries, store, actor, 1, TIME, from, "absent_listing"))
              .getMessage());

      var revised = new ArrayList<>(f.release().rows());
      revised.set(0, revised.getFirst().replace("|" + TIME + "|", "|" + (TIME + 1) + "|"));
      var successor = CatalogManifest.compile(revised);
      publishCatalog(store, successor, 1);
      assertEquals(
          2, queries.query(store, actor, listings(null, null, TIME + 1, 0, null)).generation());
      assertEquals(
          "CURSOR_INVALID",
          assertThrows(
                  IllegalArgumentException.class,
                  () -> queries.query(store, actor, listings(null, null, TIME + 1, 2, cursor)))
              .getMessage());
      assertEquals(second, queries.query(store, actor, continuation));
      String id = first.rows().getFirst().key();
      var retiredRevision = queries.query(store, actor, listings(id, null, TIME + 1, 1, null));
      assertTrue(
          retiredRevision
              .rows()
              .getFirst()
              .statuses()
              .contains(MarketRegistryQueries.Status.RETIRED));
      var original = queries.query(store, actor, listings(id, null, TIME, 1, null));
      assertTrue(
          original.rows().getFirst().statuses().contains(MarketRegistryQueries.Status.ACTIVE));
      var terms =
          f.release().rows().stream()
              .skip(1)
              .map(row -> row.split("\\|", -1))
              .filter(fields -> fields[3].equals(id))
              .findFirst()
              .orElseThrow();
      assertEquals(terms[13], original.rows().getFirst().currency().toString());

      UUID operation = UUID.randomUUID();
      String report = CatalogDiagnostics.listing(store, actor, operation, () -> true, 1, id);
      assertTrue(report.contains("CATALOG_LISTING"), report);
      assertTrue(report.contains(terms[25]), report);
      assertEquals(
          "ACCESS_DENIED",
          CatalogDiagnostics.listing(store, actor, UUID.randomUUID(), () -> false, 1, id));
      assertTrue(report.contains(terms[29]), report);
      var audit =
          store.transaction(
              tx ->
                  tx.query(
                      "SELECT status FROM operation_outcomes WHERE operation_id=?",
                      List.of(operation.toString()),
                      1));
      assertEquals("COMMITTED", audit.getFirst().get("status"));
      String denied = CatalogDiagnostics.listing(store, actor, operation, () -> false, 1, id);
      assertFalse(denied.contains(terms[25]), denied);
      assertFalse(denied.contains(terms[29]), denied);
    } finally {
      store.close();
    }
    var other = new SqliteStorage();
    other.initialize(Files.createDirectory(world.resolve("other-world")).toRealPath());
    try {
      publishRules(other, f.rules(), 0, 1);
      publishCatalog(other, f.release(), 0);
      assertEquals(
          "CURSOR_INVALID",
          assertThrows(
                  IllegalArgumentException.class,
                  () -> queries.query(other, actor, listings(null, null, TIME, 1, cursor)))
              .getMessage());
    } finally {
      other.close();
    }
  }

  @Test
  void unrelatedNewListingCannotJoinAnApprovedIssuerPair() throws Exception {
    var rows = new ArrayList<>(fixture(false).release().rows());
    String issuer =
        rows.stream()
            .filter(row -> row.startsWith("LIST|hong_kong|00005|"))
            .findFirst()
            .orElseThrow()
            .split("\\|", -1)[6];
    for (int i = 1; i < rows.size(); i++) {
      String[] fields = rows.get(i).split("\\|", -1);
      if (fields[1].equals("toronto") && fields[30].equals("NEW")) {
        fields[6] = issuer;
        rows.set(i, String.join("|", fields));
        break;
      }
    }
    assertEquals(
        "CATALOG_ISSUER_GROUPING",
        assertThrows(IllegalArgumentException.class, () -> CatalogManifest.compile(rows))
            .getMessage());
  }

  @Test
  void partialReleaseSurvivesRestartAndCommitsAgainstTheExactRuleGeneration() throws Exception {
    var f = fixture(false);
    var release = f.release();
    var digest = release.digest();
    var store = new SqliteStorage();
    UUID first = UUID.randomUUID(), activation = UUID.randomUUID(), seal = UUID.randomUUID();
    store.initialize(world.toRealPath());
    Journal.Outcome firstBatch;
    try {
      publishRules(store, f.rules(), 0, 1);
      firstBatch = CatalogPublication.stage(store, actor, first, () -> true, release, 0);
      assertEquals(Journal.Status.COMMITTED, firstBatch.status());
      assertEquals(
          "STAGING_INCOMPLETE",
          CatalogPublication.seal(store, actor, seal, () -> true, release, 0, 1).result().code());
      assertTrue(CatalogPublication.at(store, TIME).isEmpty());
    } finally {
      store.close();
    }
    var reopened = new SqliteStorage();
    reopened.initialize(world.toRealPath());
    try {
      assertEquals(
          firstBatch, CatalogPublication.stage(reopened, actor, first, () -> true, release, 0));
      for (int start = CatalogPublication.CHUNK;
          start < release.rows().size();
          start += CatalogPublication.CHUNK) {
        assertEquals(
            Journal.Status.COMMITTED,
            CatalogPublication.stage(reopened, actor, UUID.randomUUID(), () -> true, release, start)
                .status());
      }
      assertEquals(
          Journal.Status.COMMITTED,
          CatalogPublication.seal(reopened, actor, seal, () -> true, release, 0, 1).status());
      // Republish even the identical rule digest under a different effective generation.
      publishRules(reopened, f.rules(), 1, 2);
      assertEquals(
          "STALE_RULE_REVISION",
          CatalogPublication.activate(
                  reopened,
                  actor,
                  UUID.randomUUID(),
                  () -> true,
                  digest,
                  0,
                  1,
                  () -> 3,
                  "obsolete review")
              .result()
              .code());
      assertTrue(CatalogPublication.at(reopened, TIME).isEmpty());
      assertEquals(
          Journal.Status.COMMITTED,
          CatalogPublication.seal(reopened, actor, UUID.randomUUID(), () -> true, release, 0, 2)
              .status());
      var result =
          CatalogPublication.activate(
              reopened, actor, activation, () -> true, digest, 0, 2, () -> 3, "publish");
      assertEquals(Journal.Status.COMMITTED, result.status());
      String expiredId =
          release.rows().stream()
              .filter(row -> row.startsWith("LIST|hong_kong|00005|"))
              .findFirst()
              .orElseThrow()
              .split("\\|", -1)[3];
      var expired =
          new MarketRegistryQueries()
              .query(reopened, actor, listings(expiredId, null, TIME, 1, null))
              .rows()
              .getFirst();
      assertTrue(expired.statuses().contains(MarketRegistryQueries.Status.RULE_UNAVAILABLE));
      assertTrue(CatalogPublication.at(reopened, TIME - 1).isEmpty());
      assertEquals(digest, CatalogPublication.at(reopened, TIME).orElseThrow().manifest().digest());
      assertEquals(
          result,
          CatalogPublication.activate(
              reopened, actor, activation, () -> true, digest, 0, 2, () -> TIME + 1, "publish"));
      assertEquals(
          "OPERATION_CONFLICT",
          CatalogPublication.activate(
                  reopened, actor, activation, () -> true, digest, 0, 2, () -> 3, "changed")
              .result()
              .code());
      assertEquals(result, CatalogPublication.receipt(reopened, actor, activation).orElseThrow());
      assertTrue(
          CatalogPublication.receipt(reopened, new PlayerId(UUID.randomUUID()), activation)
              .isEmpty());
      var revision = new ArrayList<>(release.rows());
      revision.set(0, revision.getFirst().replace("|" + TIME + "|", "|" + (TIME + 1) + "|"));
      var successor = CatalogManifest.compile(revision);
      for (int start = 0; start < successor.rows().size(); start += CatalogPublication.CHUNK)
        assertEquals(
            Journal.Status.COMMITTED,
            CatalogPublication.stage(
                    reopened, actor, UUID.randomUUID(), () -> true, successor, start)
                .status());
      assertEquals(
          Journal.Status.COMMITTED,
          CatalogPublication.seal(reopened, actor, UUID.randomUUID(), () -> true, successor, 1, 2)
              .status());
      assertEquals(
          Journal.Status.COMMITTED,
          CatalogPublication.activate(
                  reopened,
                  actor,
                  UUID.randomUUID(),
                  () -> true,
                  successor.digest(),
                  1,
                  2,
                  () -> 3,
                  "correction")
              .status());
      assertEquals(
          digest, CatalogPublication.generation(reopened, 1).orElseThrow().manifest().digest());
      assertEquals(
          successor.digest(),
          CatalogPublication.at(reopened, TIME + 1).orElseThrow().manifest().digest());
    } finally {
      reopened.close();
    }
  }
}
