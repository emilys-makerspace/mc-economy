package ca.emilybelnavis.mcmods.economy.corporation;

import static ca.emilybelnavis.mcmods.economy.api.EconomyCurrency.CAD;
import static org.junit.jupiter.api.Assertions.*;

import ca.emilybelnavis.mcmods.economy.api.CorporationIntegration.Capability;
import ca.emilybelnavis.mcmods.economy.api.Identifiers.*;
import ca.emilybelnavis.mcmods.economy.api.Money;
import ca.emilybelnavis.mcmods.economy.api.PartyRef;
import ca.emilybelnavis.mcmods.economy.institution.InstitutionCatalog;
import ca.emilybelnavis.mcmods.economy.journal.*;
import ca.emilybelnavis.mcmods.economy.storage.*;
import java.nio.file.Path;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class IntegrationBindingsTest {
  private static final long NOW = 0;
  private static final InstitutionCatalog.Entry BANK = InstitutionCatalog.banks().getFirst();

  @TempDir Path path;
  private final PlayerId founder = new PlayerId(UUID.randomUUID());
  private final AccountId funding = new AccountId(UUID.randomUUID());
  private final AccountId corporate = new AccountId(UUID.randomUUID());

  @Test
  void oneCreationFeeAndCurrentScopedAuthoritySurviveRetryAndReopen() throws Exception {
    var primary = new IntegrationBindings.Key("fixture_primary:api", "workshop-1");
    var other = new IntegrationBindings.Key("fixture_other:api", primary.externalKey());
    var registration =
        new Corporations.Register(
            "Fixture Studio", new Corporations.Fee(funding, 1, CAD, 50_000, null));
    var create = new IntegrationBindings.Create(primary, registration);
    var createIntent = intent(founder, IntegrationBindings.kind(primary), create.request(founder));
    var store = new SqliteStorage();
    UUID company;
    Journal.Outcome original;
    Journal.Outcome paid;
    Journal.Intent paidIntent;
    WorldId world;
    try {
      store.initialize(path.toRealPath());
      world = store.snapshot().worldId();
      seed(store, world);
      original = binding(store, createIntent, create);
      assertEquals("INTEGRATION_CREATED", original.result().code());
      company = UUID.fromString(original.result().payload());

      assertEquals(original, binding(store, createIntent, create));
      assertEquals(original.result(), binding(store, create).result());
      assertEquals(50_000, balance(store, funding));
      var changed =
          new IntegrationBindings.Create(
              primary, new Corporations.Register("Another Studio", registration.fee()));
      assertEquals("INTEGRATION_BINDING_CONFLICT", binding(store, changed).result().code());

      var proposal = new IntegrationBindings.Bind(other, company, 1);
      assertEquals(Optional.of(proposal), review(store, founder, proposal));
      assertTrue(review(store, new PlayerId(UUID.randomUUID()), proposal).isEmpty());
      assertTrue(review(store, founder, new IntegrationBindings.Bind(other, company, 2)).isEmpty());
      fundCorporate(store, company);
      var capability = Capability.PAYMENTS;
      assertEquals(
          "INTEGRATION_BINDING_UNAVAILABLE",
          binding(
                  store,
                  new IntegrationBindings.Approve(
                      other, company, 1, 0, Set.of(capability), Set.of(corporate)))
              .result()
              .code());
      var approved =
          binding(
              store,
              new IntegrationBindings.Approve(
                  primary, company, 1, 0, Set.of(capability), Set.of(corporate)));
      assertEquals(Journal.Status.COMMITTED, approved.status(), approved.result().code());
      assertTrue(
          store.<Boolean>transaction(
              tx ->
                  IntegrationBindings.permits(
                      tx::query, primary, company, 1, 1, capability, corporate)));
      assertFalse(
          store.<Boolean>transaction(
              tx ->
                  IntegrationBindings.permits(
                      tx::query, primary, company, 1, 1, capability, funding)));

      var payment = payment(world, company);
      var crossProvider = access(other, world, company);
      assertEquals(
          "INTEGRATION_SCOPE_DENIED",
          pay(store, crossProvider, payIntent(crossProvider, payment), payment).result().code());
      assertEquals(1_000, balance(store, corporate));

      var access = access(primary, world, company);
      var disabled =
          submit(
              store,
              payIntent(access, payment),
              (i, reads) ->
                  IntegrationBanking.prepare(i, reads, access, () -> false, payment, NOW));
      assertEquals("INTEGRATION_PROVIDER_STALE", disabled.result().code());
      assertEquals(1_000, balance(store, corporate));

      paidIntent = payIntent(access, payment);
      paid = pay(store, access, paidIntent, payment);
      assertEquals(Journal.Status.COMMITTED, paid.status(), paid.result().code());
      assertEquals(
          Journal.actorKey(access.actor()),
          store.<String>transaction(
              tx ->
                  tx.query(
                          "SELECT actor FROM operation_outcomes WHERE transaction_id=?",
                          List.of(paid.transactionId().value().toString()),
                          1)
                      .getFirst()
                      .get("actor")));
      assertEquals(900, balance(store, corporate));
      assertEquals(49_100, balance(store, funding));

      var pending = payIntent(access, payment);
      var revoked = binding(store, new IntegrationBindings.Revoke(primary, company, 1, 1));
      assertEquals(Journal.Status.COMMITTED, revoked.status(), revoked.result().code());
      assertEquals(
          "INTEGRATION_SCOPE_DENIED", pay(store, access, pending, payment).result().code());
      assertEquals(900, balance(store, corporate));
    } finally {
      store.close();
    }
    var reopened = new SqliteStorage();
    try {
      reopened.initialize(path.toRealPath());
      assertEquals(world, reopened.snapshot().worldId());
      assertEquals(original, binding(reopened, createIntent, create));
      assertTrue(
          reopened.<Boolean>transaction(
              tx -> IntegrationBindings.find(tx::query, primary).isPresent()));
      assertFalse(
          reopened.<Boolean>transaction(
              tx -> IntegrationBindings.find(tx::query, other).isPresent()));
      var payment = payment(world, company);
      var access = access(primary, world, company);
      assertEquals(paid, pay(reopened, access, paidIntent, payment));
      assertEquals(
          "INTEGRATION_SCOPE_DENIED",
          pay(reopened, access, payIntent(access, payment), payment).result().code());
      assertEquals(900, balance(reopened, corporate));
      assertEquals(49_100, balance(reopened, funding));

      var freshGrant =
          new IntegrationBindings.Approve(
              primary, company, 1, 0, Set.of(Capability.FIND), Set.of());
      var renewal =
          (IntegrationBindings.Approve) review(reopened, founder, freshGrant).orElseThrow();
      assertEquals(2, renewal.mandateRevision());
      assertEquals("INTEGRATION_APPROVED", binding(reopened, renewal).result().code());
      assertTrue(review(reopened, founder, freshGrant).isEmpty());
      assertEquals("INTEGRATION_MANDATE_STALE", binding(reopened, renewal).result().code());
    } finally {
      reopened.close();
    }
  }

  @Test
  void scopedAccountReadsAndPaymentQuotesExpireWhenProviderOrMandateChanges() throws Exception {
    var store = new SqliteStorage();
    try {
      store.initialize(path.toRealPath());
      var world = store.snapshot().worldId();
      seed(store, world);
      var key = new IntegrationBindings.Key("fixture_primary:api", "read-and-pay");
      var registration =
          new Corporations.Register(
              "Trade Studio", new Corporations.Fee(funding, 1, CAD, 50_000, null));
      var created = binding(store, new IntegrationBindings.Create(key, registration));
      var company = UUID.fromString(created.result().payload());
      fundCorporate(store, company);
      var second = new AccountId(UUID.randomUUID());
      store.transaction(
          tx -> {
            tx.execute(
                "INSERT INTO account_catalog VALUES(?,?,'BANK','USD','OPEN',1,0)",
                List.of(second.value().toString(), "organization:" + company));
            tx.execute(
                "INSERT INTO bank_account_providers VALUES(?,?,0,1,0)",
                List.of(second.value().toString(), "economy:bank/crosswind"));
            return null;
          });

      var both = Set.of(Capability.ACCOUNTS, Capability.PAYMENTS);
      assertEquals(
          "INTEGRATION_ACCOUNT_UNAVAILABLE",
          binding(store, new IntegrationBindings.Approve(key, company, 1, 0, both, Set.of(funding)))
              .result()
              .code());
      var grant = new IntegrationBindings.Approve(key, company, 1, 0, both, Set.of(corporate));
      assertEquals("INTEGRATION_APPROVED", binding(store, grant).result().code());
      var access = access(key, world, company);
      var views =
          store.transaction(
              tx -> IntegrationBanking.accounts(tx::query, access, () -> true).orElseThrow());
      assertEquals(List.of(corporate), views.stream().map(v -> v.account().id()).toList());
      assertEquals(1_000, views.getFirst().funds().availableMinorUnits());
      assertEquals(BANK.id().key(), views.getFirst().provider().bankKey());

      var payment = payment(world, company);
      var quote =
          store.transaction(
              tx ->
                  IntegrationBanking.quote(
                      tx::query, access, () -> true, payment.source(), payment.target(), 100, NOW));
      assertEquals(Optional.of(payment.terms()), quote);
      var otherAccount =
          new CorporatePayments.Endpoint(
              payment.source().owner(), second, 1, "economy:bank/crosswind", 1, 1);
      assertTrue(
          store
              .transaction(
                  tx ->
                      IntegrationBanking.quote(
                          tx::query, access, () -> true, payment.source(), otherAccount, 100, NOW))
              .isEmpty());
      // A provider may shut down between admission and publication, including during a payment.
      var running = new java.util.concurrent.atomic.AtomicBoolean(true);
      assertTrue(
          store
              .transaction(
                  tx ->
                      IntegrationBanking.accounts(
                          tx::query, access, () -> running.getAndSet(false)))
              .isEmpty());
      running.set(true);
      assertTrue(
          store
              .transaction(
                  tx ->
                      IntegrationBanking.quote(
                          tx::query,
                          access,
                          () -> running.getAndSet(false),
                          payment.source(),
                          payment.target(),
                          100,
                          NOW))
              .isEmpty());
      running.set(true);
      var interrupted =
          submit(
              store,
              payIntent(access, payment),
              (i, reads) ->
                  IntegrationBanking.prepare(
                      i, reads, access, () -> running.getAndSet(false), payment, NOW));
      assertEquals("INTEGRATION_PROVIDER_STALE", interrupted.result().code());
      assertEquals(1_000, balance(store, corporate));

      var pending = payIntent(access, payment);
      assertEquals(
          "INTEGRATION_REVOKED",
          binding(store, new IntegrationBindings.Revoke(key, company, 1, 1)).result().code());
      assertTrue(
          store
              .transaction(tx -> IntegrationBanking.accounts(tx::query, access, () -> true))
              .isEmpty());
      assertTrue(
          store
              .transaction(
                  tx ->
                      IntegrationBanking.quote(
                          tx::query,
                          access,
                          () -> true,
                          payment.source(),
                          payment.target(),
                          100,
                          NOW))
              .isEmpty());
      assertEquals(
          "INTEGRATION_SCOPE_DENIED", pay(store, access, pending, payment).result().code());
      assertEquals(1_000, balance(store, corporate));
    } finally {
      store.close();
    }
  }

  private static Optional<IntegrationBindings.Command> review(
      SqliteStorage store, PlayerId founder, IntegrationBindings.Command proposal) {
    var owner = new PartyRef(store.snapshot().worldId(), new PartyRef.Player(founder));
    return store.transaction(tx -> IntegrationBindings.reviewExisting(tx::query, owner, proposal));
  }

  private void seed(SqliteStorage store, WorldId world) {
    store.transaction(
        tx -> {
          tx.execute(
              "INSERT INTO institution_parties VALUES(?,?,?,?,?,?,1)",
              List.of(
                  world.value().toString(),
                  BANK.id().key(),
                  new InstitutionCatalog.SystemActor(world, BANK.id()).actorId().value().toString(),
                  BANK.name(),
                  CAD.code(),
                  BANK.tier().name()));
          bankAccount(tx, funding, founder.value().toString(), true, 100_000);
          return null;
        });
  }

  private void fundCorporate(SqliteStorage store, UUID company) {
    store.transaction(
        tx -> {
          bankAccount(tx, corporate, "organization:" + company, false, 0);
          return null;
        });
    var world = store.snapshot().worldId();
    var owner = new PartyRef(world, new PartyRef.Player(founder));
    var issue =
        new Corporations.Issue(company, 1, new Corporations.ShareIssue(10, new Money(CAD, 100)));
    var fields = new HashMap<>(issue.fields());
    fields.put("economy:owner", Journal.actorKey(founder));
    var issued =
        submit(
            store,
            intent(founder, Corporations.KIND, new Journal.CanonicalRequest(1, fields)),
            Corporations.handler(owner, issue, () -> NOW).handler());
    assertEquals("CORPORATION_SHARES_ISSUED", issued.result().code());
    var companyOwner = new PartyRef(world, new PartyRef.Organization(new OrganizationId(company)));
    var contribution =
        new CorporatePayments.Payment(
            new CorporatePayments.Endpoint(owner, funding, 1, BANK.id().key(), 1, 0),
            new CorporatePayments.Endpoint(companyOwner, corporate, 1, BANK.id().key(), 1, 1),
            0,
            false,
            new CorporatePayments.Terms(1_000, 0, 1_000, null));
    var funded =
        submit(
            store,
            intent(
                founder,
                new Journal.Kind("fixture:corporate", "fixture:pay"),
                new Journal.CanonicalRequest(1, contribution.fields())),
            (i, reads) -> CorporatePayments.prepare(i, reads, contribution, NOW));
    assertEquals("CORPORATE_PAYMENT_SETTLED", funded.result().code());
  }

  private static void bankAccount(
      FoundationStore.Transaction tx,
      AccountId account,
      String owner,
      boolean primary,
      long minor) {
    String id = account.value().toString();
    tx.execute(
        "INSERT INTO account_catalog VALUES(?,?,'BANK','CAD','OPEN',1,?)",
        List.of(id, owner, primary ? "1" : "0"));
    tx.execute(
        "INSERT INTO bank_account_providers VALUES(?,?,0,1,0)", List.of(id, BANK.id().key()));
    LedgerProjection.write(tx, account.value(), CAD, minor);
  }

  private CorporatePayments.Payment payment(WorldId world, UUID company) {
    var companyOwner = new PartyRef(world, new PartyRef.Organization(new OrganizationId(company)));
    var personalOwner = new PartyRef(world, new PartyRef.Player(founder));
    return new CorporatePayments.Payment(
        new CorporatePayments.Endpoint(companyOwner, corporate, 1, BANK.id().key(), 1, 1),
        new CorporatePayments.Endpoint(personalOwner, funding, 1, BANK.id().key(), 1, 0),
        0,
        false,
        new CorporatePayments.Terms(100, 0, 100, null));
  }

  private static IntegrationBanking.Access access(
      IntegrationBindings.Key key, WorldId world, UUID company) {
    return new IntegrationBanking.Access(
        key, IntegrationBanking.actor(world, key.provider()), world, company, 1, 1, 1);
  }

  private static Journal.Intent payIntent(
      IntegrationBanking.Access access, CorporatePayments.Payment payment) {
    return intent(
        access.actor(), IntegrationBanking.PAYMENT, IntegrationBanking.request(access, payment));
  }

  private static Journal.Outcome pay(
      SqliteStorage store,
      IntegrationBanking.Access access,
      Journal.Intent intent,
      CorporatePayments.Payment payment) {
    return submit(
        store,
        intent,
        (i, reads) -> IntegrationBanking.prepare(i, reads, access, () -> true, payment, NOW));
  }

  private Journal.Outcome binding(SqliteStorage store, IntegrationBindings.Command command) {
    return binding(
        store,
        intent(founder, IntegrationBindings.kind(command.key()), command.request(founder)),
        command);
  }

  private Journal.Outcome binding(
      SqliteStorage store, Journal.Intent intent, IntegrationBindings.Command command) {
    var party = new PartyRef(store.snapshot().worldId(), new PartyRef.Player(founder));
    return submit(
        store,
        intent,
        (i, reads) -> IntegrationBindings.prepare(i, reads, party, command, () -> NOW));
  }

  private static Journal.Outcome submit(
      SqliteStorage store, Journal.Intent intent, JournalEngine.Handler handler) {
    return new JournalEngine(
            store,
            (actor, kind) -> actor.equals(intent.actor()),
            Map.of(intent.kind(), new JournalEngine.Registration(1, handler)))
        .submit(intent);
  }

  private static Journal.Intent intent(
      ActorId actor, Journal.Kind kind, Journal.CanonicalRequest request) {
    return new Journal.Intent(
        new OperationId(UUID.randomUUID()),
        new RequestId(UUID.randomUUID()),
        actor,
        kind,
        request,
        null,
        null);
  }

  private static long balance(SqliteStorage store, AccountId account) {
    return store.transaction(tx -> Settlement.posted(tx::query, account.value(), CAD));
  }
}
