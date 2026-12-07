package ca.emilybelnavis.mcmods.economy.market.registry;

import static org.junit.jupiter.api.Assertions.*;

import ca.emilybelnavis.mcmods.economy.api.Identifiers.PlayerId;
import ca.emilybelnavis.mcmods.economy.journal.Journal;
import ca.emilybelnavis.mcmods.economy.storage.SqliteStorage;
import ca.emilybelnavis.mcmods.economy.storage.UpgradeBackup;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.DriverManager;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class RegistryPublicationTest {
  @TempDir Path world;
  private final PlayerId operator = new PlayerId(UUID.randomUUID());

  @Test
  void reviewedGenerationSurvivesReopenAndResolvesAtItsEffectiveBoundary() throws Exception {
    var bundled = RegistryManifest.compile(VenueCalendar.bundledRows());
    var calendar = bundled.calendar();
    assertEquals(
        VenueCalendar.Status.OPEN, calendar.lookup("nyse", time("2026-11-27T14:30:00Z")).status());
    assertEquals(
        VenueCalendar.Status.CLOSED,
        calendar.lookup("nyse", time("2026-11-27T18:00:00Z")).status());
    assertEquals(
        VenueCalendar.Status.CLOSED,
        calendar.lookup("nyse", time("2026-11-26T16:00:00Z")).status());
    assertEquals(
        VenueCalendar.Status.CALENDAR_UNAVAILABLE,
        calendar.lookup("nyse", time("2030-11-27T15:00:00Z")).status());

    var store = new SqliteStorage();
    UUID operation = UUID.randomUUID();
    long now = time("2026-11-13T12:00:00Z");
    var digest = bundled.digest();
    Journal.Outcome original;
    store.initialize(world.toRealPath());
    try {
      for (int start = 0; start < bundled.rows().size(); start += 16) {
        var rows = bundled.rows().subList(start, Math.min(start + 16, bundled.rows().size()));
        assertEquals(
            Journal.Status.COMMITTED,
            RegistryPublication.stage(
                    store, operator, UUID.randomUUID(), () -> true, digest, start, rows)
                .status());
      }
      assertTrue(RegistryPublication.at(store, now).isEmpty());
      assertEquals(
          Journal.Status.COMMITTED,
          RegistryPublication.seal(store, operator, UUID.randomUUID(), () -> true, bundled)
              .status());
      assertEquals(
          "RULE_PUBLICATION_PENDING",
          RegistryPublication.probe(
                  store, operator, operation, () -> true, digest, 0, 0, "initial rules")
              .result()
              .code());
      original =
          RegistryPublication.activate(
              store, operator, operation, () -> true, digest, 0, 0, () -> now, "initial rules");
      assertEquals(Journal.Status.COMMITTED, original.status());
      assertTrue(RegistryPublication.at(store, now - 1).isEmpty());
      assertEquals(digest, RegistryPublication.at(store, now).orElseThrow().digest());
    } finally {
      store.close();
    }

    var reopened = new SqliteStorage();
    reopened.initialize(world.toRealPath());
    try {
      assertEquals(
          original,
          RegistryPublication.probe(
              reopened, operator, operation, () -> true, digest, 0, 0, "initial rules"));
      assertEquals(
          "OPERATION_CONFLICT",
          RegistryPublication.probe(
                  reopened, operator, operation, () -> true, digest, 0, 0, "different reason")
              .result()
              .code());
      assertEquals(
          original,
          RegistryPublication.activate(
              reopened,
              operator,
              operation,
              () -> true,
              digest,
              0,
              0,
              () -> now + 1,
              "initial rules"));
      assertEquals(
          "OPERATION_CONFLICT",
          RegistryPublication.activate(
                  reopened,
                  operator,
                  operation,
                  () -> true,
                  digest,
                  0,
                  0,
                  () -> now + 1,
                  "changed reason")
              .result()
              .code());
      assertTrue(
          RegistryPublication.recover(reopened, new PlayerId(UUID.randomUUID()), operation)
              .isEmpty());
      assertEquals(
          original, RegistryPublication.recover(reopened, operator, operation).orElseThrow());

      // A sourced correction only changes the rules consulted after publication's effective time.
      String[] localRule =
          bundled.rows().stream()
              .filter(row -> row.startsWith("CAL|nyse|"))
              .findFirst()
              .orElseThrow()
              .split("\\|", -1);
      localRule[4] = "fixture-closure";
      localRule[9] = "C";
      localRule[10] = "-";
      var corrected = RegistryManifest.compile(List.of(String.join("|", localRule)));
      assertEquals(
          Journal.Status.COMMITTED,
          RegistryPublication.stage(
                  reopened,
                  operator,
                  UUID.randomUUID(),
                  () -> true,
                  corrected.digest(),
                  0,
                  corrected.rows())
              .status());
      assertEquals(
          Journal.Status.COMMITTED,
          RegistryPublication.seal(reopened, operator, UUID.randomUUID(), () -> true, corrected)
              .status());
      assertNotEquals(
          Journal.Status.COMMITTED,
          RegistryPublication.activate(
                  reopened,
                  operator,
                  UUID.randomUUID(),
                  () -> true,
                  corrected.digest(),
                  0,
                  now + 1000,
                  () -> now,
                  "obsolete review")
              .status());
      assertEquals(
          Journal.Status.COMMITTED,
          RegistryPublication.activate(
                  reopened,
                  operator,
                  UUID.randomUUID(),
                  () -> true,
                  corrected.digest(),
                  1,
                  now + 1000,
                  () -> now,
                  "exceptional closure")
              .status());
      assertEquals(digest, RegistryPublication.at(reopened, now + 999).orElseThrow().digest());
      assertEquals(
          corrected.digest(), RegistryPublication.at(reopened, now + 1000).orElseThrow().digest());
    } finally {
      reopened.close();
    }
  }

  @Test
  void omittedListingKeepsItsPublishedIdentityAcrossBindingMigration() throws Exception {
    String calendar =
        VenueCalendar.bundledRows().stream()
            .filter(row -> row.startsWith("CAL|nyse|"))
            .findFirst()
            .orElseThrow();
    String listing = "LISTING|example|original|nyse|0|-|USD|1|1|0.01|1|https://example.org";
    String unpublished = listing.replace("|example|", "|unpublished|");
    String former = listing.replace("|example|original|", "|ambiguous|former|");
    String replacement = former.replace("|former|", "|replacement|");
    Path source = Files.createDirectory(world.resolve("upgrade")).toRealPath();
    var store = new SqliteStorage();
    store.initialize(source);
    try {
      assertEquals("RULES_ACTIVATED", publish(store, List.of(calendar, listing, former), 0));
    } finally {
      store.close();
    }
    // Model a second legacy publication made before identity reuse was checked.
    // Reset only the derived index in the stopped fixture, preserving journal receipts and seals.
    String jdbcUrl = "jdbc:sqlite:" + source.resolve("economy/economy.sqlite");
    try (var db = DriverManager.getConnection(jdbcUrl);
        var sql = db.createStatement()) {
      sql.execute("DROP TABLE registry_listing_bindings");
      for (String statement : RegistryListingBindings.statements()) sql.execute(statement);
    }
    store = new SqliteStorage();
    store.initialize(source);
    try {
      assertEquals("RULES_ACTIVATED", publish(store, List.of(calendar, replacement), 1));
      assertEquals("STALE_REVISION", publish(store, List.of(calendar, unpublished), 0));
    } finally {
      store.close();
    }
    // Preserve published generations and an unactivated seal in a schema-62 world.
    try (var db = DriverManager.getConnection(jdbcUrl);
        var sql = db.createStatement()) {
      sql.execute("DROP TABLE registry_listing_bindings");
      sql.execute("DELETE FROM migration_history WHERE version>62");
      sql.execute("UPDATE foundation_metadata SET schema_version=62 WHERE singleton=1");
      sql.execute("PRAGMA user_version=62");
    }
    Files.writeString(source.resolve("level.dat"), "disposable complete-world fixture");
    UpgradeBackup.prepare(source);
    var upgraded = new SqliteStorage();
    upgraded.initialize(source);
    try {
      assertEquals("LISTING_ID_CONFLICT", publish(upgraded, List.of(calendar, former), 2));
      assertEquals("LISTING_ID_CONFLICT", publish(upgraded, List.of(calendar, replacement), 2));
      assertEquals(
          "LISTING_ID_CONFLICT",
          publish(upgraded, List.of(calendar, listing.replace("|original|", "|other|")), 2));
      assertEquals(2, RegistryPublication.latest(upgraded));
      assertEquals(
          "RULES_ACTIVATED",
          publish(
              upgraded,
              List.of(
                  calendar,
                  listing.replace("|0.01|", "|0.02|"),
                  unpublished.replace("|original|", "|other|")),
              2));
      assertEquals("LISTING_ID_CONFLICT", publish(upgraded, List.of(calendar, unpublished), 3));
    } finally {
      upgraded.close();
    }
  }

  private String publish(SqliteStorage store, List<String> rows, long previous) {
    var manifest = RegistryManifest.compile(rows);
    assertEquals(
        Journal.Status.COMMITTED,
        RegistryPublication.stage(
                store,
                operator,
                UUID.randomUUID(),
                () -> true,
                manifest.digest(),
                0,
                manifest.rows())
            .status());
    assertEquals(
        Journal.Status.COMMITTED,
        RegistryPublication.seal(store, operator, UUID.randomUUID(), () -> true, manifest)
            .status());
    return RegistryPublication.activate(
            store,
            operator,
            UUID.randomUUID(),
            () -> true,
            manifest.digest(),
            previous,
            previous + 1,
            () -> 0,
            "identity test")
        .result()
        .code();
  }

  private static long time(String value) {
    return Instant.parse(value).toEpochMilli();
  }
}
