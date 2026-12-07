package ca.emilybelnavis.mcmods.economy;

import ca.emilybelnavis.mcmods.economy.foundation.DenominationChooser;
import ca.emilybelnavis.mcmods.economy.foundation.DiagnosticsReport;
import ca.emilybelnavis.mcmods.economy.foundation.EconomyCommands;
import ca.emilybelnavis.mcmods.economy.foundation.FxAdminCommands;
import ca.emilybelnavis.mcmods.economy.foundation.LedgerCommands;
import ca.emilybelnavis.mcmods.economy.foundation.SchedulingConfig;
import ca.emilybelnavis.mcmods.economy.foundation.SchedulingMetrics;
import ca.emilybelnavis.mcmods.economy.foundation.ServerServices;
import ca.emilybelnavis.mcmods.economy.foundation.StorageLifecycle;
import ca.emilybelnavis.mcmods.economy.market.registry.RegistryCommands;
import ca.emilybelnavis.mcmods.economy.recovery.FoundationRuntime;
import ca.emilybelnavis.mcmods.economy.storage.SqliteStorage;
import ca.emilybelnavis.mcmods.economy.storage.StorageException;
import com.mojang.logging.LogUtils;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Clock;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.server.ServerAboutToStartEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;

@Mod(Economy.MOD_ID)
public final class Economy {
  public static final String MOD_ID = "economy";
  private static final Logger LOGGER = LogUtils.getLogger();
  private final Map<MinecraftServer, DenominationChooser> choosers = new IdentityHashMap<>();
  private static final Map<MinecraftServer, ServerServices> servers = new IdentityHashMap<>();
  private static final Map<MinecraftServer, Clock> fixtureClocks =
      Collections.synchronizedMap(new java.util.WeakHashMap<>());
  private final Set<MinecraftServer> invalidConfiguration =
      Collections.newSetFromMap(new IdentityHashMap<>());
  private static final SchedulingMetrics.Queue NO_QUEUE = new SchedulingMetrics.Queue(0, 0, 0);
  private static final SchedulingMetrics NO_METRICS =
      new SchedulingMetrics(
          NO_QUEUE,
          NO_QUEUE,
          NO_QUEUE,
          new StorageLifecycle.Progress("storage", 0, -1, false),
          new StorageLifecycle.EconomicProgress(0, 0, false, false),
          false,
          0);

  private final Map<MinecraftServer, FoundationRuntime> runtimes = new IdentityHashMap<>();
  private final Map<MinecraftServer, ca.emilybelnavis.mcmods.economy.recovery.ShutdownErrors>
      shutdownErrors = new IdentityHashMap<>();
  private final Map<MinecraftServer, Boolean> drained = new IdentityHashMap<>();
  private final Map<MinecraftServer, ActivityLog> activityLogs = new IdentityHashMap<>();

  public Economy(net.neoforged.bus.api.IEventBus modBus) {
    ca.emilybelnavis.mcmods.economy.cash.CashCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.card.CardCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.terminal.TerminalCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.village.BankPoints.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.village.generation.VillageGeneration.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.village.GenerationRuntime.initialize();
    ca.emilybelnavis.mcmods.economy.banker.desk.DeskCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.banker.entity.BankerCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.banker.dialogue.BankerMenuCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.banking.BankingCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.collection.CollectionCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.collection.CollectionMenuCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.trade.menu.TraderMenuCatalog.initialize(modBus);
    ca.emilybelnavis.mcmods.economy.trade.entity.TradeHooks.initialize();
    ca.emilybelnavis.mcmods.economy.trade.entity.TradeRuntime.initialize();
    NeoForge.EVENT_BUS.addListener(this::card);
    NeoForge.EVENT_BUS.addListener(this::depositLogin);
    ca.emilybelnavis.mcmods.economy.cash.CashStackIdentity.initialize(modBus);
    NeoForge.EVENT_BUS.addListener(this::commands);
    NeoForge.EVENT_BUS.addListener(this::starting);
    NeoForge.EVENT_BUS.addListener(this::tick);
    NeoForge.EVENT_BUS.addListener(this::stopping);
    NeoForge.EVENT_BUS.addListener(this::stopped);
    LOGGER.info("Economy foundation loaded");
    try {
      LOGGER.info("SQLite JDBC driver loaded: {}", SqliteStorage.verifyDriver());
    } catch (StorageException e) {
      LOGGER.error("event={} component=sqlite_driver", ServerServices.failureCode(e));
    }
  }

  /** Trusted integrations can resolve the current service and issue fresh server-side grants. */
  public static ServerServices serverServices(MinecraftServer server) {
    if (!server.isSameThread()) throw new IllegalStateException("Requires server thread");
    return servers.get(server);
  }

  /**
   * Trusted release-excluded fixture hook; no packet, command or production configuration exposes
   * this.
   */
  // The temporary root is resolved only for a path comparison. This hook creates no files.
  @SuppressWarnings("java:S5443")
  public static void installFixtureClock(MinecraftServer server, Clock clock) {
    if (!server.isSameThread()
        || !Boolean.getBoolean("economy.debtCompositeProbe")
        || servers.containsKey(server))
      throw new IllegalStateException(
          "Fixture clock requires explicit pre-start fixture lifecycle");
    java.util.Objects.requireNonNull(clock);
    try {
      Path world = server.getWorldPath(LevelResource.ROOT).toRealPath();
      Path saves = world.getParent();
      Path client = saves == null ? null : saves.getParent();
      Path run = client == null ? null : client.getParent();
      String name = world.getFileName().toString();
      String prefix = "economy-debt-composite-";
      if (run == null
          || run.getParent() == null
          || !saves.getFileName().toString().equals("saves")
          || !client.getFileName().toString().equals("client")
          || !run.getParent().equals(Path.of("/private/tmp").toRealPath())
          || !run.getFileName().toString().startsWith("economy-a10-05-")
          || run.getFileName().toString().equals("economy-a10-05-")
          || !name.startsWith(prefix)
          || !java.util
              .UUID
              .fromString(name.substring(prefix.length()))
              .toString()
              .equals(name.substring(prefix.length()))
          || Files.exists(world.resolve("economy")))
        throw new IllegalStateException("Fresh guarded debt-composite world required");
      synchronized (fixtureClocks) {
        if (fixtureClocks.containsKey(server))
          throw new IllegalStateException("Fixture clock already installed");
        fixtureClocks.put(server, clock);
      }
    } catch (IOException | IllegalArgumentException invalid) {
      throw new IllegalStateException("Fresh guarded debt-composite world required", invalid);
    }
  }

  public static boolean canChooseWorld(
      net.minecraft.server.level.ServerPlayer player, java.util.UUID lease) {
    var chooser = activeChoosers.get(player.server);
    return chooser != null && chooser.canChoose(player, lease);
  }

  public static boolean chooseWorld(
      net.minecraft.server.level.ServerPlayer player, java.util.UUID lease, String code) {
    var chooser = activeChoosers.get(player.server);
    return chooser != null && chooser.choose(player, lease, code);
  }

  private static final Map<MinecraftServer, DenominationChooser> activeChoosers =
      new IdentityHashMap<>();

  private void card(
      net.neoforged.neoforge.event.entity.player.PlayerInteractEvent.RightClickItem event) {
    if (event.getEntity() instanceof net.minecraft.server.level.ServerPlayer player
        && ca.emilybelnavis.mcmods.economy.card.CardCatalog.find(event.getItemStack())
            .isPresent()) {
      ca.emilybelnavis.mcmods.economy.banking.BankingController.openCard(player);
      event.setCancellationResult(net.minecraft.world.InteractionResult.CONSUME);
      event.setCanceled(true);
    }
  }

  private void depositLogin(
      net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedInEvent event) {
    if (event.getEntity() instanceof net.minecraft.server.level.ServerPlayer player)
      ca.emilybelnavis.mcmods.economy.banking.BankingController.recoverCommittedDeposits(player);
  }

  private void commands(RegisterCommandsEvent event) {
    RegistryCommands.register(event.getDispatcher());
    ca.emilybelnavis.mcmods.economy.market.registry.CatalogCommands.register(event.getDispatcher());
    ca.emilybelnavis.mcmods.economy.foundation.CorporationCommands.register(event.getDispatcher());
    ca.emilybelnavis.mcmods.economy.foundation.CorporationConsent.register(event.getDispatcher());
    ca.emilybelnavis.mcmods.economy.foundation.DatabaseUpgradeCommands.register(
        event.getDispatcher(), servers::get);
    DenominationChooser.register(event.getDispatcher(), choosers::get);
    FxAdminCommands.register(event.getDispatcher(), servers::get, Clock.systemUTC());
    LedgerCommands.register(event.getDispatcher(), servers::get);
    ca.emilybelnavis.mcmods.economy.foundation.BranchCommands.register(
        event.getDispatcher(), servers::get);
    ca.emilybelnavis.mcmods.economy.foundation.CreditCommands.register(
        event.getDispatcher(), servers::get);
    ca.emilybelnavis.mcmods.economy.foundation.LoanCommands.register(
        event.getDispatcher(), servers::get);
    ca.emilybelnavis.mcmods.economy.foundation.DebtCommands.register(
        event.getDispatcher(), servers::get);
    ca.emilybelnavis.mcmods.economy.foundation.RegisterPriceCommands.register(
        event.getDispatcher(), servers::get);
    ca.emilybelnavis.mcmods.economy.foundation.AdminConfigCommands.register(event.getDispatcher());
    ca.emilybelnavis.mcmods.economy.foundation.MacroCommands.register(
        event.getDispatcher(), servers::get);
    ca.emilybelnavis.mcmods.economy.foundation.ValuationCommands.register(
        event.getDispatcher(), servers::get);
    ca.emilybelnavis.mcmods.economy.foundation.ReferenceActivationCommands.register(
        event.getDispatcher(), servers::get);
    EconomyCommands.register(
        event.getDispatcher(),
        (source, view) -> {
          var server = source.getServer();
          var services = servers.get(server);
          String reason = invalidConfiguration.contains(server) ? "CONFIGURATION_INVALID" : null;
          if (!view.detailed())
            return services != null
                ? services.status(view.privileged())
                : DiagnosticsReport.status(
                    ServerServices.State.UNAVAILABLE,
                    NO_METRICS,
                    reason,
                    view.privileged(),
                    null,
                    null);
          if (services != null)
            return view.calendarAfter() == null
                ? services.diagnostics(view.privileged(), view.detailed())
                : services.calendarDiagnostics(view.calendarAfter());
          if (view.calendarAfter() != null)
            return ca.emilybelnavis.mcmods.economy.foundation.CalendarReport.render(
                null, ServerServices.State.UNAVAILABLE, reason, NO_METRICS, view.calendarAfter());
          var report =
              DiagnosticsReport.render(
                  view.privileged(),
                  view.detailed(),
                  ServerServices.State.UNAVAILABLE,
                  NO_METRICS,
                  null,
                  reason,
                  null,
                  null);
          if (!view.privileged()) return report;
          var detailed =
              new java.util.ArrayList<>(
                  DiagnosticsReport.withFx(report, ServerServices.State.UNAVAILABLE, null, reason));
          detailed.addAll(
              ca.emilybelnavis.mcmods.economy.foundation.CalendarReport.summary(
                  null, ServerServices.State.UNAVAILABLE, reason, NO_METRICS));
          return java.util.List.copyOf(detailed);
        });
  }

  private void starting(ServerAboutToStartEvent event) {
    MinecraftServer server = event.getServer();
    if (servers.containsKey(server)) throw new IllegalStateException("Duplicate server lifecycle");
    ca.emilybelnavis.mcmods.economy.trade.entity.TradeRuntime.configure(server, true);
    SchedulingConfig scheduling;
    ca.emilybelnavis.mcmods.economy.clock.FinancialCalendar.Config calendar;
    ca.emilybelnavis.mcmods.economy.simulation.SimulationConfig simulation;
    try {
      simulation =
          ca.emilybelnavis.mcmods.economy.simulation.SimulationConfig.load(
              FMLPaths.CONFIGDIR.get().resolve("economy-simulation.properties"));
      scheduling =
          SchedulingConfig.load(FMLPaths.CONFIGDIR.get().resolve("economy-scheduling.properties"));
      calendar =
          ca.emilybelnavis.mcmods.economy.clock.FinancialCalendar.Config.load(
              FMLPaths.CONFIGDIR.get().resolve("economy-calendar.properties"));
    } catch (SchedulingConfig.InvalidConfiguration e) {
      invalidConfiguration.add(server);
      LOGGER.error("event=CONFIGURATION_INVALID reason={}", e.safeReason());
      return;
    } catch (IllegalArgumentException e) {
      invalidConfiguration.add(server);
      LOGGER.error(
          "event=CONFIGURATION_INVALID reason=calendar_or_simulation_settings detail={}",
          e.getMessage());
      return;
    }
    ca.emilybelnavis.mcmods.economy.trade.entity.TradeRuntime.configure(
        server, simulation.traders());
    Clock financialClock = fixtureClocks.getOrDefault(server, Clock.systemUTC());
    var runtime =
        new FoundationRuntime(
            FoundationRuntime.Configuration.production(financialClock, calendar),
            scheduling.sqliteLockTimeoutMillis(),
            simulation);
    Path world = server.getWorldPath(LevelResource.ROOT);
    try {
      String result = runtime.applyApprovedUpgrade(world);
      if (result != null) LOGGER.info("{}", result);
    } catch (StorageException failure) {
      // Keep Minecraft available for diagnosis or a fresh review. This runtime refuses to open.
      LOGGER.error("Approved database upgrade could not finish before world load", failure);
    }
    servers.put(server, new ServerServices(world, runtime, scheduling, financialClock));
    activityLogs.put(server, new ActivityLog());
    servers
        .get(server)
        .onDenominationChange(
            () ->
                ca.emilybelnavis.mcmods.economy.village.GenerationRuntime.denominationChanged(
                    server));
    runtimes.put(server, runtime);
    ca.emilybelnavis.mcmods.economy.valuation.ValuationRuntime.start(
        server, servers.get(server), FMLPaths.CONFIGDIR.get().resolve("economy-valuation.json"));
    choosers.put(server, new DenominationChooser(servers.get(server), runtime, financialClock));
    activeChoosers.put(server, choosers.get(server));
    LOGGER.info("Economy foundation initializing");
  }

  private void tick(ServerTickEvent.Post event) {
    RegistryCommands.tick(event.getServer());
    ca.emilybelnavis.mcmods.economy.foundation.DatabaseUpgradeCommands.tick(event.getServer());
    ServerServices services = servers.get(event.getServer());
    if (services != null) {
      var previousPhase = services.progress().phase();
      ca.emilybelnavis.mcmods.economy.institution.KioskAdmission.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.foundation.BranchCommands.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.terminal.BranchBootstrap.revalidate(event.getServer());
      ca.emilybelnavis.mcmods.economy.terminal.KioskUpgradeController.revalidate(event.getServer());
      ca.emilybelnavis.mcmods.economy.village.GenerationRuntime.revalidate(event.getServer());
      ca.emilybelnavis.mcmods.economy.banker.StaffingRuntime.revalidate(event.getServer());
      ca.emilybelnavis.mcmods.economy.foundation.MacroCommands.tick(event.getServer());
      FxAdminCommands.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.foundation.ReferenceActivationCommands.tick(
          event.getServer());
      boolean wasReady = services.state() == ServerServices.State.READY;
      services.tick();
      if (!wasReady && services.state() == ServerServices.State.READY)
        event
            .getServer()
            .getPlayerList()
            .getPlayers()
            .forEach(
                ca.emilybelnavis.mcmods.economy.banking.BankingController
                    ::recoverCommittedDeposits);
      ca.emilybelnavis.mcmods.economy.valuation.ValuationRuntime.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.trade.menu.TraderController.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.trade.entity.TradeRuntime.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.banker.StaffingRuntime.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.village.GenerationRuntime.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.collection.CollectionAgents.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.collection.CollectionDialogue.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.terminal.KioskUpgradeController.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.terminal.TerminalLifecycle.tick(event.getServer());
      ca.emilybelnavis.mcmods.economy.terminal.BranchBootstrap.tick(event.getServer());
      choosers.get(event.getServer()).tick(event.getServer());
      activityLogs.get(event.getServer()).observe(services, previousPhase);
    }
  }

  /**
   * Samples detached server-thread state. Ordinary player activity is reported only in aggregate.
   */
  private static final class ActivityLog {
    private ServerServices.State state = ServerServices.State.INITIALIZING;
    private static final long PROGRESS_INTERVAL = TimeUnit.SECONDS.toNanos(5);
    private long nextReport = System.nanoTime() + PROGRESS_INTERVAL;
    private long sequence = -1;
    private boolean catchingUp;

    void observe(ServerServices services, String previousPhase) {
      String phase = services.progress().phase();
      boolean phaseChanged = !phase.equals(previousPhase);
      if (phaseChanged)
        LOGGER.debug("Economy startup phase changed to {}", DiagnosticsReport.recoveryPhase(phase));
      boolean stateChanged = state != services.state();
      state = services.state();
      long now = System.nanoTime();
      boolean enteredCatchUp = phaseChanged && phase.equals("catch-up");
      boolean pending =
          state == ServerServices.State.INITIALIZING
              || state == ServerServices.State.READY && services.financialWorkPending();
      boolean availabilityChanged = state == ServerServices.State.READY && pending != catchingUp;
      if (!stateChanged && !enteredCatchUp && !availabilityChanged && now - nextReport < 0) return;

      if (stateChanged) LOGGER.info("Economy foundation state: {}", state);
      if (state == ServerServices.State.UNAVAILABLE) {
        if (stateChanged)
          LOGGER.error(
              "event={} lifecycle=unavailable phase={} {}",
              ServerServices.failureCode(services.failure()),
              DiagnosticsReport.recoveryPhase(phase),
              String.join(" ", services.status(true)));
        nextReport = now + TimeUnit.MINUTES.toNanos(1);
        return;
      }

      if (state == ServerServices.State.INITIALIZING && !phase.equals("catch-up")) {
        var progress = services.progress();
        LOGGER.info(
            "Economy startup phase={} completed={} target={}",
            phase,
            progress.completed(),
            progress.target() < 0 ? "unknown" : progress.target());
      } else if (pending || catchingUp || stateChanged)
        LOGGER.info("{}", String.join(" ", services.status(true)));
      long currentSequence = services.lastSampledJournalSequence();
      if (!pending && !catchingUp && sequence >= 0 && currentSequence > sequence)
        LOGGER.info(
            "Economy saved {} journal transactions since the previous activity report (latest sequence {}).",
            currentSequence - sequence,
            currentSequence);
      sequence = currentSequence;
      catchingUp = pending;
      nextReport = now + (pending ? PROGRESS_INTERVAL : TimeUnit.MINUTES.toNanos(1));
    }
  }

  private void stopping(ServerStoppingEvent event) {
    RegistryCommands.stopping(event.getServer());
    ca.emilybelnavis.mcmods.economy.foundation.CorporationProviders.stop(event.getServer());
    ca.emilybelnavis.mcmods.economy.foundation.DatabaseUpgradeCommands.stopped(event.getServer());
    fixtureClocks.remove(event.getServer());
    ca.emilybelnavis.mcmods.economy.valuation.ValuationRuntime.stop(event.getServer());
    ca.emilybelnavis.mcmods.economy.foundation.MacroCommands.stopping(event.getServer());
    FxAdminCommands.stopping(event.getServer());
    ca.emilybelnavis.mcmods.economy.foundation.ValuationCommands.stopping(event.getServer());
    ca.emilybelnavis.mcmods.economy.foundation.ReferenceActivationCommands.stopping(
        event.getServer());
    if (servers.get(event.getServer()) != null)
      ca.emilybelnavis.mcmods.economy.trade.pricing.ReferenceTrading.stop(
          servers.get(event.getServer()).worldId());
    ca.emilybelnavis.mcmods.economy.trade.menu.TraderController.stopping(event.getServer());
    ca.emilybelnavis.mcmods.economy.trade.entity.TradeRuntime.stopping(event.getServer());
    ca.emilybelnavis.mcmods.economy.banker.StaffingRuntime.stopping(event.getServer());
    ca.emilybelnavis.mcmods.economy.collection.CollectionDialogue.stop(event.getServer());
    ca.emilybelnavis.mcmods.economy.collection.CollectionAgents.stop(event.getServer());
    shutdownErrors.put(
        event.getServer(), new ca.emilybelnavis.mcmods.economy.recovery.ShutdownErrors());
    ca.emilybelnavis.mcmods.economy.foundation.BranchCommands.stopped(event.getServer());
    ca.emilybelnavis.mcmods.economy.terminal.BranchBootstrap.stopped(event.getServer());
    ca.emilybelnavis.mcmods.economy.terminal.KioskUpgradeController.stopped(event.getServer());
    ca.emilybelnavis.mcmods.economy.village.GenerationRuntime.stopped(event.getServer());
    ServerServices services = servers.remove(event.getServer());
    choosers.remove(event.getServer());
    activeChoosers.remove(event.getServer());
    if (services != null) {
      boolean wasReady = services.state() == ServerServices.State.READY;
      if (services.state() == ServerServices.State.INITIALIZING
          || (wasReady && !services.metrics().economy().ready()))
        LOGGER.info("Economy status at shutdown: {}", String.join(" ", services.status(true)));
      boolean clean = services.stop();
      drained.put(event.getServer(), wasReady && clean);
      LOGGER.info("Economy foundation stopped; drained={}", clean);
      if (!clean)
        LOGGER.error(
            "event={} lifecycle=shutdown unresolved={}",
            ServerServices.failureCode(services.failure()),
            services.metrics().unresolvedAtShutdown());
    }
  }

  private void stopped(ServerStoppedEvent event) {
    activityLogs.remove(event.getServer());
    fixtureClocks.remove(event.getServer());
    ca.emilybelnavis.mcmods.economy.valuation.ValuationRuntime.stop(event.getServer());
    invalidConfiguration.remove(event.getServer());
    ca.emilybelnavis.mcmods.economy.institution.KioskAdmission.stopped(event.getServer());
    ca.emilybelnavis.mcmods.economy.terminal.TerminalLifecycle.stopped(event.getServer());
    ca.emilybelnavis.mcmods.economy.terminal.BranchBootstrap.stopped(event.getServer());
    FoundationRuntime runtime = runtimes.remove(event.getServer());
    ServerServices orphan = servers.remove(event.getServer());
    choosers.remove(event.getServer());
    activeChoosers.remove(event.getServer());
    if (orphan != null) {
      orphan.stop();
      drained.remove(event.getServer());
    }
    var errors = shutdownErrors.remove(event.getServer());
    boolean saveFailed = errors == null || errors.failed() || event.getServer().isCurrentlySaving();
    if (errors != null) errors.close();
    boolean clean = Boolean.TRUE.equals(drained.remove(event.getServer()));
    if (runtime == null || !clean || saveFailed) {
      LOGGER.warn("Complete-world clean shutdown not certified");
      return;
    }
    // The JDBC worker has terminated. A single bounded post-save I/O job writes the clean witness.
    var done = new java.util.concurrent.CompletableFuture<Void>();
    Thread worker =
        new Thread(
            () -> {
              try {
                runtime.afterMinecraftStopped();
                done.complete(null);
              } catch (Exception e) {
                done.completeExceptionally(e);
              }
            },
            "economy-post-save");
    worker.setDaemon(true);
    worker.start();
    try {
      done.get(30, java.util.concurrent.TimeUnit.SECONDS);
      LOGGER.info("Economy complete-world clean shutdown recorded");
    } catch (Exception e) {
      worker.interrupt();
      LOGGER.error("event=POST_SAVE_FAILURE lifecycle=shutdown");
    }
  }
}
