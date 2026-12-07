package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.journal.Journal;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.LongArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionStage;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.neoforged.fml.loading.FMLPaths;

/** Review and publish an exact release from the server's local configuration. */
public final class CatalogCommands {
  private CatalogCommands() {}

  public static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
    var root = Commands.literal("market-catalog").requires(s -> s.hasPermission(2));
    root.then(
        Commands.literal("review").executes(c -> RegistryCommands.run(c, CatalogCommands::review)));
    root.then(
        Commands.literal("publish")
            .then(
                Commands.argument("digest", StringArgumentType.word())
                    .then(
                        Commands.argument("previous", LongArgumentType.longArg(0))
                            .then(
                                Commands.argument("ruleGeneration", LongArgumentType.longArg(1))
                                    .then(
                                        Commands.argument("operation", StringArgumentType.word())
                                            .then(
                                                Commands.argument(
                                                        "reason", StringArgumentType.greedyString())
                                                    .executes(
                                                        c ->
                                                            RegistryCommands.run(
                                                                c, a -> publish(c, a)))))))));
    root.then(
        Commands.literal("receipt")
            .then(
                Commands.argument("operation", StringArgumentType.word())
                    .executes(
                        c ->
                            RegistryCommands.run(
                                c,
                                a -> {
                                  UUID operation =
                                      UUID.fromString(StringArgumentType.getString(c, "operation"));
                                  return a.services()
                                      .tradeStorage(
                                          a.actor(),
                                          store ->
                                              CatalogPublication.receipt(
                                                      store, a.actor(), operation)
                                                  .map(RegistryCommands::describe)
                                                  .orElse(
                                                      "No recorded catalog publication outcome."));
                                }))));
    var diagnostics = Commands.literal("diagnose");
    diagnostics.then(
        Commands.literal("release")
            .then(
                Commands.argument("generation", LongArgumentType.longArg(1))
                    .executes(c -> diagnoseRelease(c, false))));
    diagnostics.then(
        Commands.literal("listing")
            .then(
                Commands.argument("generation", LongArgumentType.longArg(1))
                    .then(
                        Commands.argument("listing", StringArgumentType.word())
                            .executes(c -> diagnoseRelease(c, true)))));
    diagnostics.then(
        Commands.literal("staging")
            .then(
                Commands.argument("digest", StringArgumentType.word())
                    .then(
                        Commands.argument("previous", LongArgumentType.longArg(0))
                            .then(
                                Commands.argument("ruleGeneration", LongArgumentType.longArg(1))
                                    .executes(CatalogCommands::diagnoseStaging)))));
    root.then(diagnostics);
    dispatcher.register(Commands.literal("economy").then(root));
  }

  private static int diagnoseRelease(CommandContext<CommandSourceStack> c, boolean listingDetail) {
    long generation = LongArgumentType.getLong(c, "generation");
    String listing = listingDetail ? StringArgumentType.getString(c, "listing") : null;
    UUID operation = UUID.randomUUID();
    return RegistryCommands.run(
        c,
        a ->
            a.services()
                .tradeStorage(
                    a.actor(),
                    store ->
                        listingDetail
                            ? CatalogDiagnostics.listing(
                                store, a.actor(), operation, a.live()::get, generation, listing)
                            : CatalogDiagnostics.release(
                                store, a.actor(), operation, a.live()::get, generation)));
  }

  private static int diagnoseStaging(CommandContext<CommandSourceStack> c) {
    String digest = StringArgumentType.getString(c, "digest");
    long previous = LongArgumentType.getLong(c, "previous");
    long rules = LongArgumentType.getLong(c, "ruleGeneration");
    UUID operation = UUID.randomUUID();
    return RegistryCommands.run(
        c,
        a ->
            a.services()
                .tradeStorage(
                    a.actor(),
                    store ->
                        CatalogDiagnostics.staging(
                            store, a.actor(), operation, a.live()::get, digest, previous, rules)));
  }

  private static CompletionStage<CatalogManifest> load(RegistryCommands.Access a) {
    var path = FMLPaths.CONFIGDIR.get().resolve("economy-market-catalog.txt");
    return a.services()
        .calculate(
            a.actor(),
            () -> {
              int limit = CatalogManifest.MAX_BYTES + 2 * CatalogManifest.MAX_ROWS;
              try (var in = Files.newInputStream(path)) {
                var bytes = in.readNBytes(limit + 1);
                if (bytes.length > limit) throw new IllegalArgumentException("MANIFEST_SIZE_LIMIT");
                var release =
                    CatalogManifest.compile(
                        Arrays.asList(
                            new String(bytes, StandardCharsets.US_ASCII).split("\\r?\\n")));
                verifyEvidence(path.resolveSibling("economy-market-evidence"), release);
                return release;
              } catch (IOException error) {
                throw new IllegalArgumentException(
                    "Cannot read catalog or evidence: " + error.getMessage(), error);
              }
            });
  }

  static void verifyEvidence(Path directory, CatalogManifest release) throws IOException {
    MessageDigest sha;
    try {
      sha = MessageDigest.getInstance("SHA-256");
    } catch (NoSuchAlgorithmException error) {
      throw new IllegalStateException(error);
    }
    byte[] buffer = new byte[16384];
    long total = 0;
    for (String expected : release.evidenceDigests()) {
      long size = 0;
      try (var stream = Files.newInputStream(directory.resolve(expected))) {
        int count;
        while ((count = stream.read(buffer)) != -1) {
          size += count;
          total += count;
          if (size > 8L * 1024 * 1024 || total > 64L * 1024 * 1024)
            throw new IllegalArgumentException("CATALOG_EVIDENCE_SIZE_LIMIT");
          sha.update(buffer, 0, count);
        }
      }
      if (size == 0 || !HexFormat.of().formatHex(sha.digest()).equals(expected))
        throw new IllegalArgumentException("CATALOG_EVIDENCE_MISMATCH " + expected);
    }
  }

  private static CompletionStage<String> review(RegistryCommands.Access a) {
    return load(a)
        .thenCompose(
            release ->
                a.services()
                    .tradeStorage(
                        a.actor(),
                        store -> {
                          var rule =
                              RegistryPublication.at(store, release.effectiveMillis())
                                  .orElseThrow(
                                      () ->
                                          new IllegalArgumentException(
                                              "RULE_GENERATION_UNAVAILABLE"));
                          release.validateRules(rule.manifest());
                          long previous = CatalogPublication.latest(store);
                          if (previous != 0)
                            release.validateSuccessorOf(
                                CatalogPublication.generation(store, previous)
                                    .orElseThrow()
                                    .manifest());
                          return "Reviewed catalog effective at "
                              + release.effectiveMillis()
                              + " under rule generation "
                              + rule.generation()
                              + ". Publish with /economy market-catalog publish "
                              + release.digest()
                              + " "
                              + previous
                              + " "
                              + rule.generation()
                              + " "
                              + UUID.randomUUID()
                              + " <reason>";
                        }));
  }

  private static CompletionStage<String> publish(
      CommandContext<CommandSourceStack> c, RegistryCommands.Access a) {
    String digest = StringArgumentType.getString(c, "digest");
    long previous = LongArgumentType.getLong(c, "previous");
    long rules = LongArgumentType.getLong(c, "ruleGeneration");
    UUID operation = UUID.fromString(StringArgumentType.getString(c, "operation"));
    String reason = StringArgumentType.getString(c, "reason");
    // Resolve an original outcome before reading a potentially replaced or removed config file.
    return a.services()
        .tradeStorage(
            a.actor(),
            store ->
                CatalogPublication.probe(
                    store, a.actor(), operation, a.live()::get, digest, previous, rules, reason))
        .thenCompose(
            first -> {
              if (!first.result().code().equals("CATALOG_PUBLICATION_PENDING"))
                return CompletableFuture.completedFuture(first);
              return load(a)
                  .thenCompose(
                      release -> {
                        if (!digest.equals(release.digest()))
                          throw new IllegalArgumentException("MANIFEST_MISMATCH");
                        return stage(a, release, operation, 0)
                            .thenCompose(
                                outcome ->
                                    outcome.status() != Journal.Status.COMMITTED
                                        ? CompletableFuture.completedFuture(outcome)
                                        : a.services()
                                            .tradeStorage(
                                                a.actor(),
                                                store ->
                                                    CatalogPublication.seal(
                                                        store,
                                                        a.actor(),
                                                        child(operation, "seal"),
                                                        a.live()::get,
                                                        release,
                                                        previous,
                                                        rules)))
                            .thenCompose(
                                outcome ->
                                    outcome.status() != Journal.Status.COMMITTED
                                        ? CompletableFuture.completedFuture(outcome)
                                        : activate(a, digest, previous, rules, operation, reason));
                      });
            })
        .thenApply(RegistryCommands::describe);
  }

  private static CompletionStage<Journal.Outcome> activate(
      RegistryCommands.Access a,
      String digest,
      long previous,
      long rules,
      UUID operation,
      String reason) {
    var clock = a.services().financialClock();
    return a.services()
        .tradeStorage(
            a.actor(),
            store ->
                CatalogPublication.activate(
                    store,
                    a.actor(),
                    operation,
                    a.live()::get,
                    digest,
                    previous,
                    rules,
                    clock::millis,
                    reason));
  }

  private static CompletionStage<Journal.Outcome> stage(
      RegistryCommands.Access a, CatalogManifest release, UUID operation, int start) {
    return a.services()
        .tradeStorage(
            a.actor(),
            store ->
                CatalogPublication.stage(
                    store,
                    a.actor(),
                    child(operation, "stage/" + start),
                    a.live()::get,
                    release,
                    start))
        .thenCompose(
            outcome -> {
              int next = start + CatalogPublication.CHUNK;
              if (outcome.status() == Journal.Status.COMMITTED && next < release.rows().size())
                return stage(a, release, operation, next);
              return CompletableFuture.completedFuture(outcome);
            });
  }

  private static UUID child(UUID operation, String phase) {
    return UUID.nameUUIDFromBytes(
        ("b1-catalog/" + operation + "/" + phase).getBytes(StandardCharsets.US_ASCII));
  }
}
