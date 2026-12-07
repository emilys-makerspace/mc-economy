package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.Economy;
import ca.emilybelnavis.mcmods.economy.api.Identifiers.PlayerId;
import ca.emilybelnavis.mcmods.economy.api.Identifiers.WorldId;
import ca.emilybelnavis.mcmods.economy.api.PartyRef;
import ca.emilybelnavis.mcmods.economy.foundation.PartyAuthorization;
import ca.emilybelnavis.mcmods.economy.foundation.ServerServices;
import ca.emilybelnavis.mcmods.economy.journal.Journal;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.LongArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Function;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.fml.loading.FMLPaths;

/** Connected operator review and publication of a local, versioned market rule set. */
public final class RegistryCommands {
  private RegistryCommands() {}

  private record Pending(
      ServerPlayer player,
      ServerServices services,
      WorldId world,
      UUID session,
      AtomicBoolean live) {}

  private static final Map<MinecraftServer, Map<PlayerId, Pending>> PENDING =
      new IdentityHashMap<>();

  record Access(ServerServices services, PlayerId actor, AtomicBoolean live) {}

  public static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
    var root = Commands.literal("market-rules").requires(source -> source.hasPermission(2));
    root.then(
        Commands.literal("review")
            .then(
                Commands.argument("source", StringArgumentType.word())
                    .executes(c -> run(c, a -> review(c, a)))));
    root.then(
        Commands.literal("publish")
            .then(
                Commands.argument("source", StringArgumentType.word())
                    .then(
                        Commands.argument("digest", StringArgumentType.word())
                            .then(
                                Commands.argument("previous", LongArgumentType.longArg(0))
                                    .then(
                                        Commands.argument("effective", LongArgumentType.longArg(0))
                                            .then(
                                                Commands.argument(
                                                        "operation", StringArgumentType.word())
                                                    .then(
                                                        Commands.argument(
                                                                "reason",
                                                                StringArgumentType.greedyString())
                                                            .executes(
                                                                c ->
                                                                    run(
                                                                        c,
                                                                        a -> publish(c, a))))))))));
    root.then(
        Commands.literal("receipt")
            .then(
                Commands.argument("operation", StringArgumentType.word())
                    .executes(
                        c ->
                            run(
                                c,
                                a -> {
                                  UUID operation =
                                      UUID.fromString(StringArgumentType.getString(c, "operation"));
                                  return a.services.tradeStorage(
                                      a.actor,
                                      store ->
                                          RegistryPublication.recover(store, a.actor, operation)
                                              .map(RegistryCommands::describe)
                                              .orElse("No recorded publication outcome."));
                                }))));
    dispatcher.register(Commands.literal("economy").then(root));
  }

  static int run(
      CommandContext<CommandSourceStack> context,
      Function<Access, CompletionStage<String>> action) {
    var source = context.getSource();
    var server = source.getServer();
    var services = Economy.serverServices(server);
    var player = source.getPlayer();
    if (player == null || services == null || services.worldId() == null) {
      source.sendFailure(Component.literal("A connected operator in a ready world is required."));
      return 0;
    }
    var actor = new PlayerId(player.getUUID());
    var target = new PartyRef(services.worldId(), new PartyRef.Player(actor));
    if (PartyAuthorization.inspection(source, Economy::serverServices, target).isEmpty()) {
      source.sendFailure(Component.literal("Operator authorization failed."));
      return 0;
    }
    var pending = PENDING.computeIfAbsent(server, ignored -> new LinkedHashMap<>());
    if (pending.containsKey(actor) || pending.size() >= 4) {
      source.sendFailure(Component.literal("Registry review or publication is already pending."));
      return 0;
    }
    var lease =
        new Pending(
            player, services, target.world(), services.sessionId(), new AtomicBoolean(true));
    pending.put(actor, lease);
    try {
      action
          .apply(new Access(services, actor, lease.live))
          .whenComplete(
              (message, error) -> {
                pending.remove(actor, lease);
                if (!lease.live.get() || !current(server, lease)) return;
                if (error == null) source.sendSuccess(() -> Component.literal(message), false);
                else failure(source, error);
              });
      return 1;
    } catch (RuntimeException error) {
      pending.remove(actor, lease);
      failure(source, error);
      return 0;
    }
  }

  private static void failure(CommandSourceStack source, Throwable error) {
    while (error instanceof CompletionException && error.getCause() != null)
      error = error.getCause();
    String detail = String.valueOf(error.getMessage()).replaceAll("[\\p{Cntrl}]", " ");
    source.sendFailure(
        Component.literal(
            "Market registry: " + detail.substring(0, Math.min(180, detail.length()))));
  }

  static String describe(Journal.Outcome outcome) {
    return outcome.operationId().value()
        + " "
        + outcome.status()
        + " "
        + outcome.result().code()
        + " "
        + outcome.result().payload();
  }

  private static boolean current(MinecraftServer server, Pending lease) {
    var player = lease.player();
    return server.getPlayerList().getPlayer(player.getUUID()) == player
        && player.createCommandSourceStack().hasPermission(2)
        && Economy.serverServices(server) == lease.services()
        && lease.world().equals(lease.services().worldId())
        && lease.session().equals(lease.services().sessionId());
  }

  public static void tick(MinecraftServer server) {
    for (var lease : PENDING.getOrDefault(server, Map.of()).values())
      if (!current(server, lease)) lease.live.set(false);
  }

  public static void stopping(MinecraftServer server) {
    var pending = PENDING.remove(server);
    if (pending != null) pending.values().forEach(p -> p.live.set(false));
  }

  private static CompletionStage<RegistryManifest> load(Access a, String source) {
    Path file = FMLPaths.CONFIGDIR.get().resolve("economy-market-rules.txt");
    return a.services.calculate(
        a.actor,
        () ->
            RegistryManifest.compile(
                switch (source) {
                  case "bundled" -> VenueCalendar.bundledRows();
                  case "local" -> localRows(file);
                  default -> throw new IllegalArgumentException("Choose bundled or local.");
                }));
  }

  private static List<String> localRows(Path file) {
    int limit = RegistryManifest.MAX_BYTES + RegistryManifest.MAX_ROWS * 2;
    try (var in = Files.newInputStream(file)) {
      byte[] bytes = in.readNBytes(limit + 1);
      if (bytes.length > limit) throw new IllegalArgumentException("MANIFEST_SIZE_LIMIT");
      return Arrays.asList(new String(bytes, StandardCharsets.US_ASCII).split("\\r?\\n"));
    } catch (IOException error) {
      throw new IllegalArgumentException("Cannot read config/economy-market-rules.txt", error);
    }
  }

  private static CompletionStage<String> review(CommandContext<CommandSourceStack> c, Access a) {
    String source = StringArgumentType.getString(c, "source");
    var clock = a.services.financialClock();
    return load(a, source)
        .thenCompose(
            manifest ->
                a.services.tradeStorage(
                    a.actor,
                    store -> {
                      var head = RegistryPublication.latestHead(store);
                      String summary =
                          "Reviewed "
                              + manifest.rows().size()
                              + " rows for "
                              + manifest.calendar().exchangeIds().size()
                              + " venues.";
                      if (head.effectiveMillis() == Long.MAX_VALUE
                          || head.generation() == Long.MAX_VALUE)
                        return summary + " No later generation can be scheduled.";
                      long effective =
                          head.effectiveMillis() < clock.millis() ? 0 : head.effectiveMillis() + 1;
                      return summary
                          + " To publish: /economy market-rules publish "
                          + source
                          + " "
                          + manifest.digest()
                          + " "
                          + head.generation()
                          + " "
                          + effective
                          + " "
                          + UUID.randomUUID()
                          + " <reason>";
                    }));
  }

  private static CompletionStage<String> publish(CommandContext<CommandSourceStack> c, Access a) {
    String source = StringArgumentType.getString(c, "source");
    String digest = StringArgumentType.getString(c, "digest");
    long previous = LongArgumentType.getLong(c, "previous");
    long effective = LongArgumentType.getLong(c, "effective");
    UUID operation = UUID.fromString(StringArgumentType.getString(c, "operation"));
    String reason = StringArgumentType.getString(c, "reason");
    if (reason.isBlank()
        || reason.length() > 128
        || !reason.chars().allMatch(ch -> ch >= 32 && ch <= 126))
      throw new IllegalArgumentException(
          "Supply an audit reason of 1 to 128 printable ASCII characters.");
    var now = a.services.financialClock();
    return a.services
        .tradeStorage(
            a.actor,
            store ->
                RegistryPublication.probe(
                    store, a.actor, operation, a.live::get, digest, previous, effective, reason))
        .thenCompose(
            first -> {
              if (!first.result().code().equals("RULE_PUBLICATION_PENDING"))
                return CompletableFuture.completedFuture(first);
              return load(a, source)
                  .thenCompose(
                      manifest -> {
                        if (!manifest.digest().equals(digest))
                          throw new IllegalArgumentException("MANIFEST_MISMATCH");
                        return stage(a, manifest, operation, 0)
                            .thenCompose(
                                staged -> {
                                  if (staged.status() != Journal.Status.COMMITTED)
                                    return CompletableFuture.completedFuture(staged);
                                  return a.services.tradeStorage(
                                      a.actor,
                                      store ->
                                          RegistryPublication.seal(
                                              store,
                                              a.actor,
                                              child(operation, "seal"),
                                              a.live::get,
                                              manifest));
                                });
                      })
                  .thenCompose(
                      sealOutcome -> {
                        if (sealOutcome.status() != Journal.Status.COMMITTED)
                          return CompletableFuture.completedFuture(sealOutcome);
                        return a.services.tradeStorage(
                            a.actor,
                            store ->
                                RegistryPublication.activate(
                                    store,
                                    a.actor,
                                    operation,
                                    a.live::get,
                                    digest,
                                    previous,
                                    effective,
                                    now::millis,
                                    reason));
                      });
            })
        .thenApply(RegistryCommands::describe);
  }

  private static UUID child(UUID operation, String part) {
    return UUID.nameUUIDFromBytes(
        ("b1-rules/" + operation + "/" + part).getBytes(StandardCharsets.US_ASCII));
  }

  private static CompletionStage<Journal.Outcome> stage(
      Access a, RegistryManifest manifest, UUID operation, int start) {
    int end = Math.min(start + 16, manifest.rows().size());
    var batch = manifest.rows().subList(start, end);
    return a.services
        .tradeStorage(
            a.actor,
            store ->
                RegistryPublication.stage(
                    store,
                    a.actor,
                    child(operation, "stage/" + start),
                    a.live::get,
                    manifest.digest(),
                    start,
                    batch))
        .thenCompose(
            outcome -> {
              if (outcome.status() == Journal.Status.COMMITTED && end < manifest.rows().size())
                return stage(a, manifest, operation, end);
              return CompletableFuture.completedFuture(outcome);
            });
  }
}
