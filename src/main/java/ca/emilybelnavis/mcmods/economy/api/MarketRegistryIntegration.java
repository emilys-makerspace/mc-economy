package ca.emilybelnavis.mcmods.economy.api;

import ca.emilybelnavis.mcmods.economy.market.registry.InstrumentRules;
import ca.emilybelnavis.mcmods.economy.market.registry.MarketRegistryQueries;
import java.util.Optional;
import java.util.concurrent.CompletionStage;
import net.minecraft.server.level.ServerPlayer;

/** Published market references for a connected player. Call on the owning server thread. */
public interface MarketRegistryIntegration {
  int VERSION = 1;

  CompletionStage<MarketRegistryQueries.Page> page(
      ServerPlayer sender, MarketRegistryQueries.Request request);

  /** Read one directed pair at the catalog generation and instant returned by a page. */
  CompletionStage<Relationship> relationship(
      ServerPlayer sender,
      long generation,
      long effectiveMillis,
      String fromListing,
      String toListing);

  record Relationship(
      long generation,
      String digest,
      long ruleGeneration,
      String ruleDigest,
      long effectiveMillis,
      String fromListing,
      String toListing,
      InstrumentRules.Status status,
      Optional<Terms> terms) {}

  /** evidenceRef uses sha256: for a content digest and locator-sha256: for a hashed source URL. */
  record Terms(
      InstrumentRules.Period period,
      InstrumentRules.Kind kind,
      Optional<InstrumentRules.Ratio> ratio,
      InstrumentRules.Restriction restriction,
      String evidenceRef) {}
}
