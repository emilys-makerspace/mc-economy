package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.api.Identifiers.PlayerId;
import ca.emilybelnavis.mcmods.economy.api.MarketRegistryIntegration.Relationship;
import ca.emilybelnavis.mcmods.economy.api.MarketRegistryIntegration.Terms;
import ca.emilybelnavis.mcmods.economy.storage.FoundationStore;
import java.util.Optional;

/** Bounded lookup by two published listing IDs. A missing direction carries no implied rights. */
public final class MarketRelationshipQuery {
  private MarketRelationshipQuery() {}

  public static Relationship lookup(
      MarketRegistryQueries queries,
      FoundationStore store,
      PlayerId actor,
      long generation,
      long effectiveMillis,
      String from,
      String to) {
    if (generation < 1) throw new IllegalArgumentException("GENERATION_UNAVAILABLE");
    var source = listing(queries, store, actor, generation, effectiveMillis, from);
    listing(queries, store, actor, generation, effectiveMillis, to);
    var route = queries.rules(store, generation).instruments().lookup(from, to, effectiveMillis);
    if (route.relationship().isPresent()) {
      String required =
          route.status() == InstrumentRules.Status.ELIGIBLE ? "ELIGIBLE" : "RESTRICTED";
      if (!required.equals(queries.route(store, generation, from, to))) {
        route =
            new InstrumentRules.Route(
                InstrumentRules.Status.UNKNOWN_RELATIONSHIP, Optional.empty());
      }
    }
    var terms =
        route
            .relationship()
            .map(
                r ->
                    new Terms(
                        r.period(),
                        r.kind(),
                        r.ratio(),
                        r.restriction(),
                        r.source().startsWith("sha256:")
                            ? r.source()
                            : "locator-sha256:" + RegistryPublication.hash(r.source())));
    return new Relationship(
        generation,
        source.digest(),
        source.ruleGeneration(),
        source.ruleDigest(),
        effectiveMillis,
        from,
        to,
        route.status(),
        terms);
  }

  private static MarketRegistryQueries.Page listing(
      MarketRegistryQueries queries,
      FoundationStore store,
      PlayerId actor,
      long generation,
      long effectiveMillis,
      String id) {
    if (id == null) throw new IllegalArgumentException("UNKNOWN_ID");
    var request =
        new MarketRegistryQueries.Request(
            MarketRegistryQueries.Kind.LISTING,
            id,
            null,
            null,
            null,
            effectiveMillis,
            generation,
            1,
            null);
    var page = queries.query(store, actor, request);
    if (page.rows().isEmpty()) throw new IllegalArgumentException("UNKNOWN_ID");
    return page;
  }
}
