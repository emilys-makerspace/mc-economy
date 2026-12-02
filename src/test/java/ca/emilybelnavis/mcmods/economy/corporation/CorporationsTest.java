package ca.emilybelnavis.mcmods.economy.corporation;

import static org.junit.jupiter.api.Assertions.*;

import ca.emilybelnavis.mcmods.economy.api.*;
import ca.emilybelnavis.mcmods.economy.api.Identifiers.*;
import ca.emilybelnavis.mcmods.economy.fx.FxService;
import ca.emilybelnavis.mcmods.economy.journal.*;
import ca.emilybelnavis.mcmods.economy.storage.*;
import java.nio.file.Path;
import java.time.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class CorporationsTest {
  @TempDir Path path;
  final PlayerId founder = new PlayerId(UUID.randomUUID());
  final AccountId account = new AccountId(UUID.randomUUID());

  private Journal.Outcome submit(
      SqliteStorage store, Corporations.Command command, OperationId op) {
    return submit(store, command, op, 0);
  }

  private Journal.Outcome submit(
      SqliteStorage store, Corporations.Command command, OperationId op, long now) {
    var owner = new PartyRef(store.snapshot().worldId(), new PartyRef.Player(founder));
    var fields = new HashMap<>(command.fields());
    fields.put("economy:owner", Journal.actorKey(founder));
    var intent =
        new Journal.Intent(
            op,
            new RequestId(UUID.randomUUID()),
            founder,
            Corporations.KIND,
            new Journal.CanonicalRequest(1, fields),
            null,
            null);
    return new JournalEngine(
            store,
            (actor, kind) -> actor.equals(founder),
            Map.of(Corporations.KIND, Corporations.handler(owner, command, () -> now)))
        .submit(intent);
  }

  private Journal.Outcome submit(SqliteStorage store, Corporations.Command command) {
    return submit(store, command, new OperationId(UUID.randomUUID()));
  }

  @Test
  void foreignFounderPaysReviewedFeeOnceAndListsOnlyTheirRegisteredCompanies() throws Exception {
    var store = new SqliteStorage();
    try {
      store.initialize(path.toRealPath());
      var world = store.snapshot().worldId();
      var owner = new PartyRef(world, new PartyRef.Player(founder));
      var stranger = new PlayerId(UUID.randomUUID());
      var clock = Clock.fixed(Instant.parse("2026-11-18T12:00:00Z"), ZoneOffset.UTC);
      var now = clock.millis();
      var currency = EconomyCurrency.USD;
      store.transaction(
          tx -> {
            tx.execute(
                "INSERT INTO account_catalog VALUES(?,?,'BANK','USD','OPEN',1,1)",
                List.of(account.value().toString(), founder.value().toString()));
            LedgerProjection.write(tx, account.value(), currency, 100_000);
            assertTrue(Corporations.quote(tx::query, owner, account, now).isEmpty());
            return null;
          });
      var fxActor = new SystemActorId(UUID.randomUUID());
      var fxIntent =
          new Journal.Intent(
              new OperationId(UUID.randomUUID()),
              new RequestId(UUID.randomUUID()),
              fxActor,
              FxService.OPEN,
              new Journal.CanonicalRequest(1, Map.of("currency", "CAD")),
              null,
              null);
      assertEquals(
          Journal.Status.COMMITTED,
          new JournalEngine(
                  store,
                  (actor, kind) -> actor.equals(fxActor),
                  Map.of(FxService.OPEN, FxService.opening(clock)))
              .submit(fxIntent)
              .status());
      var fee =
          store.transaction(tx -> Corporations.quote(tx::query, owner, account, now).orElseThrow());
      assertEquals(currency, fee.currency());
      assertNotNull(fee.publication());
      assertTrue(fee.minor() > 0 && fee.minor() < 50_000);
      var register = new Corporations.Register("Cedar Partners", fee);
      var operation = new OperationId(UUID.randomUUID());
      var expired = now + Duration.ofDays(2).toMillis();
      assertTrue(
          store
              .transaction(tx -> Corporations.quote(tx::query, owner, account, expired))
              .isEmpty());
      assertEquals(
          "CORPORATION_FEE_STALE",
          submit(store, register, new OperationId(UUID.randomUUID()), expired).result().code());
      assertEquals(
          100_000L,
          store
              .<Long>transaction(tx -> Settlement.posted(tx::query, account.value(), currency))
              .longValue());

      var first = submit(store, register, operation, now);
      assertEquals("CORPORATION_ACTIVE", first.result().code());
      assertEquals(first, submit(store, register, operation, now));
      var second =
          submit(
              store,
              new Corporations.Register("Alder Partners", fee),
              new OperationId(UUID.randomUUID()),
              now);
      assertEquals("CORPORATION_ACTIVE", second.result().code());
      assertEquals(
          100_000 - 2 * fee.minor(),
          store
              .<Long>transaction(tx -> Settlement.posted(tx::query, account.value(), currency))
              .longValue());
      store.transaction(
          tx -> {
            var cedar = Corporations.resolve(tx::query, founder, "cedar-partners").orElseThrow();
            var alder = Corporations.resolve(tx::query, founder, "alder-partners").orElseThrow();
            var page = Corporations.page(tx::query, founder, null, 1);
            assertEquals(1, page.size());
            var next = Corporations.page(tx::query, founder, page.getFirst().id(), 1);
            assertEquals(1, next.size());
            assertEquals(Set.of(cedar, alder), Set.of(page.getFirst(), next.getFirst()));
            assertTrue(Corporations.page(tx::query, founder, next.getFirst().id(), 1).isEmpty());
            assertTrue(Corporations.page(tx::query, stranger, null, 10).isEmpty());
            assertTrue(Corporations.resolve(tx::query, stranger, "cedar-partners").isEmpty());
            return null;
          });
    } finally {
      store.close();
    }
  }

  @Test
  void issuedSharesAndRenamedIdentifierSurviveReplayAndReopen() throws Exception {
    var registration =
        new Corporations.Register(
            "Aster Works",
            new Corporations.Fee(account, 1, EconomyCurrency.CAD, 50000, null),
            new Corporations.ShareIssue(500, new Money(EconomyCurrency.CAD, 120)));
    assertThrows(
        IllegalArgumentException.class,
        () -> new Corporations.Register("Aster ", registration.fee()));
    assertThrows(
        IllegalArgumentException.class,
        () -> new Corporations.Register("A".repeat(33), registration.fee()));
    assertThrows(
        ArithmeticException.class,
        () -> new Corporations.ShareIssue(Long.MAX_VALUE, new Money(EconomyCurrency.CAD, 2)));
    var operation = new OperationId(UUID.randomUUID());
    UUID id;
    var store = new SqliteStorage();
    try {
      store.initialize(path.toRealPath());
      store.transaction(
          tx -> {
            tx.execute(
                "INSERT INTO account_catalog VALUES(?,?,'BANK','CAD','OPEN',1,1)",
                List.of(account.value().toString(), founder.value().toString()));
            LedgerProjection.write(tx, account.value(), EconomyCurrency.CAD, 100000);
            return null;
          });
      var first = submit(store, registration, operation);
      assertEquals("CORPORATION_ACTIVE", first.result().code());
      id = UUID.fromString(first.result().payload().split("\\|")[0]);
      assertEquals(first, submit(store, registration, operation));
      assertEquals(
          "CORPORATION_NAME_RESERVED",
          submit(store, new Corporations.Register("ＡＳＴＥＲ-WORKS", registration.fee()))
              .result()
              .code());

      assertEquals(
          "CORPORATION_ACTIVE",
          submit(store, new Corporations.Change(id, 1, Corporations.Action.RENAME, "Aster Studio"))
              .result()
              .code());
      assertEquals(
          "CORPORATION_ACTIVE",
          submit(store, new Corporations.Register("ＡＳＴＥＲ WORKS", registration.fee()))
              .result()
              .code());
      assertEquals(
          "CORPORATION_WINDING_DOWN",
          submit(store, new Corporations.Change(id, 2, Corporations.Action.WIND_DOWN, ""))
              .result()
              .code());
      assertEquals(
          "CORPORATION_ACTIVE",
          submit(store, new Corporations.Change(id, 3, Corporations.Action.CANCEL, ""))
              .result()
              .code());
      submit(store, new Corporations.Change(id, 4, Corporations.Action.WIND_DOWN, ""));
      store.transaction(
          tx -> {
            tx.execute(
                "INSERT INTO corporation_claims VALUES(?, 'fixture', 'deposit', 'FUNDS')",
                List.of(id.toString()));
            return null;
          });
      assertEquals(
          "CORPORATION_DISSOLUTION_BLOCKED",
          submit(store, new Corporations.Change(id, 5, Corporations.Action.DISSOLVE, ""))
              .result()
              .code());
      store.transaction(
          tx -> {
            tx.execute("DELETE FROM corporation_claims WHERE company=?", List.of(id.toString()));
            return null;
          });
      assertEquals(
          "CORPORATION_DISSOLVED",
          submit(store, new Corporations.Change(id, 5, Corporations.Action.DISSOLVE, ""))
              .result()
              .code());
    } finally {
      store.close();
    }
    var reopened = new SqliteStorage();
    try {
      reopened.initialize(path.toRealPath());
      assertEquals(Journal.Status.COMMITTED, submit(reopened, registration, operation).status());
      var receipt =
          reopened.transaction(
              tx ->
                  ca.emilybelnavis.mcmods.economy.foundation.CorporationService.receipt(
                          tx::query, reopened.snapshot().worldId(), founder, operation.value())
                      .orElseThrow());
      assertEquals("Aster Works (revision 1)", receipt.details());
      assertEquals(
          0L,
          reopened
              .<Long>transaction(
                  tx -> Settlement.posted(tx::query, account.value(), EconomyCurrency.CAD))
              .longValue());
      var company =
          reopened.transaction(tx -> Corporations.find(tx::query, founder, id).orElseThrow());
      assertEquals(Corporations.State.DISSOLVED, company.state());
      assertEquals(6, company.revision());
      var profile =
          reopened.transaction(tx -> CorporateCapital.profile(tx::query, id).orElseThrow());
      assertEquals("aster-studio", profile.identifier());
      assertEquals(1, profile.shares().size());
      assertEquals("A", profile.shares().getFirst().code());
      assertEquals(new Money(EconomyCurrency.CAD, 60000), profile.required());
      assertFalse(profile.funded());
    } finally {
      reopened.close();
    }
  }
}
