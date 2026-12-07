package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.journal.JournalEngine;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.List;
import java.util.Map;

/** Permanent security and venue bindings for published listing IDs. */
public final class RegistryListingBindings {
  private RegistryListingBindings() {}

  public static List<String> statements() {
    return List.of(
        "CREATE TABLE registry_listing_bindings (listing TEXT NOT NULL, security TEXT NOT NULL,"
            + " venue TEXT NOT NULL, PRIMARY KEY(listing,security,venue)) WITHOUT ROWID",
        "CREATE TRIGGER immutable_registry_listing_bindings_update BEFORE UPDATE ON registry_listing_bindings"
            + " BEGIN SELECT RAISE(ABORT,'immutable listing binding'); END",
        "CREATE TRIGGER immutable_registry_listing_bindings_delete BEFORE DELETE ON registry_listing_bindings"
            + " BEGIN SELECT RAISE(ABORT,'immutable listing binding'); END");
  }

  public static void validateSchema(Connection connection) throws SQLException {
    try (var query = connection.prepareStatement("SELECT 1 FROM sqlite_schema WHERE sql=?")) {
      for (String declaration : statements()) {
        query.setString(1, declaration);
        try (var rows = query.executeQuery()) {
          if (!rows.next()) throw new SQLException("Missing or changed listing binding schema");
        }
      }
    }
  }

  /** Runs once in the migration transaction, including for worlds upgraded from schema 61. */
  public static void backfill(Connection connection, JournalEngine.ReadView reads)
      throws SQLException {
    try (var query = connection.createStatement();
        var published =
            query.executeQuery(
                "SELECT digest,row_count,chunks FROM registry_rule_seals WHERE digest IN"
                    + " (SELECT digest FROM registry_rule_generations)");
        var insert =
            connection.prepareStatement(
                "INSERT INTO registry_listing_bindings(listing,security,venue) VALUES(?,?,?)"
                    + " ON CONFLICT(listing,security,venue) DO NOTHING")) {
      while (published.next()) {
        String digest = published.getString("digest");
        var seal =
            Map.of(
                "digest", digest,
                "row_count", published.getString("row_count"),
                "chunks", published.getString("chunks"));
        var rows = RegistryPublication.sealedRows(reads, seal);
        if (!RegistryManifest.compile(rows).digest().equals(digest))
          throw new SQLException("Published registry manifest digest mismatch");
        for (var entry : RegistryPublication.listingBindings(rows).entrySet()) {
          insert.setString(1, entry.getKey());
          insert.setString(2, entry.getValue().security());
          insert.setString(3, entry.getValue().venue());
          insert.addBatch();
        }
        insert.executeBatch();
      }
    }
  }
}
