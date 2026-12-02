package ca.emilybelnavis.mcmods.economy.journal;

import ca.emilybelnavis.mcmods.economy.account.AccountCatalog;
import ca.emilybelnavis.mcmods.economy.account.AccountLifecycle;
import ca.emilybelnavis.mcmods.economy.api.*;
import ca.emilybelnavis.mcmods.economy.cash.CashCatalog;
import ca.emilybelnavis.mcmods.economy.institution.BranchAdmission;
import ca.emilybelnavis.mcmods.economy.institution.FinancialAccounts;
import ca.emilybelnavis.mcmods.economy.institution.InstitutionCapital;
import ca.emilybelnavis.mcmods.economy.institution.InstitutionCatalog;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.function.BiPredicate;

/** Native-currency closure payout, issued and protected atomically with account closure. */
public final class CashClosure {
  private CashClosure() {}

  public record Instruction(AccountLifecycle.Close close, Money amount) {
    public Instruction {
      Objects.requireNonNull(close);
      Objects.requireNonNull(amount);
      if (amount.minorUnits() < 0) throw new IllegalArgumentException("Closure amount");
      var cash = amount.roundUsdCash();
      if (cash.minorUnits() > 0) plan(cash);
    }

    public Money cash() {
      return amount.roundUsdCash();
    }

    public Money adjustment() {
      return cash().subtract(amount);
    }

    public Journal.CanonicalRequest request() {
      var fields = new HashMap<>(close.request().fields());
      fields.put("payout", "physical-cash-v1");
      if (adjustment().minorUnits() != 0) {
        fields.put("payout", "physical-cash-v2");
        fields.put("cash", Long.toString(cash().minorUnits()));
        fields.put("adjustment", Long.toString(adjustment().minorUnits()));
      }
      fields.put("currency", amount.currency().code());
      fields.put("amount", Long.toString(amount.minorUnits()));
      return new Journal.CanonicalRequest(1, fields);
    }

    public int stacks() {
      return cash().minorUnits() == 0
          ? 0
          : plan(cash()).lines().stream().mapToInt(l -> (l.count() + 63) / 64).sum();
    }
  }

  public static WithdrawalPlanner.Plan plan(Money amount) {
    var catalog = CashCatalog.issuable();
    var ids =
        catalog.stream()
            .map(CashCatalog.Denomination::id)
            .collect(java.util.stream.Collectors.toSet());
    var denominations =
        catalog.stream()
            .filter(d -> d.currency() == amount.currency())
            .filter(d -> !ids.contains(d.id() + "_horizontal"))
            .map(
                d ->
                    new WithdrawalPlanner.Denomination(
                        "economy:" + d.id(), d.currency(), d.minorUnits(), d.bill()))
            .toList();
    var result =
        WithdrawalPlanner.plan(amount.currency(), amount.minorUnits(), false, denominations);
    if (result.lines().size() > 24
        || result.lines().stream().mapToInt(l -> (l.count() + 63) / 64).sum() > 36)
      throw new IllegalArgumentException("Closure cash does not fit one payout");
    return result;
  }

  public static JournalEngine.Registration registration(
      PartyRef owner,
      Instruction instruction,
      FundedClosure.ClaimsReader claims,
      BranchAdmission.Proof proof,
      BiPredicate<Journal.Intent, JournalEngine.ReadView> authority) {
    return AccountLifecycle.closingAtBranch(
        owner,
        instruction.close(),
        (reads, source) ->
            claims
                .read(reads, source)
                .map(
                    state ->
                        new AccountLifecycle.ClosureState(
                            Settlement.posted(reads, source.id().value(), source.currency()),
                            Holds.hasActiveClaim(reads, source.id().value()),
                            state.restricted(),
                            state.unresolvedObligation())),
        proof,
        instruction.request(),
        (intent, reads) ->
            authority.test(intent, reads)
                && AccountCatalog.find(reads, owner, instruction.close().source())
                    .map(
                        source ->
                            source.currency() == instruction.amount().currency()
                                && Settlement.posted(reads, source.id().value(), source.currency())
                                    == instruction.amount().minorUnits())
                    .orElse(false),
        (intent, reads) -> payout(owner, proof.context().bank(), instruction, intent, reads));
  }

  private static JournalEngine.Decision payout(
      PartyRef owner,
      InstitutionCatalog.InstitutionId bank,
      Instruction instruction,
      Journal.Intent intent,
      JournalEngine.ReadView reads) {
    var amount = instruction.cash();
    var adjustment = instruction.adjustment();
    var source = instruction.close().source().value();
    var currency = amount.currency();
    var stages = new ArrayList<JournalEngine.Commit>();
    var records = new ArrayList<Journal.Record>();
    var rounding =
        FinancialAccounts.account(owner.world(), bank, FinancialAccounts.Role.ROUNDING, currency);
    if (adjustment.minorUnits() != 0) {
      var legs =
          List.of(
              new PostingBatch.Leg(source, PostingBatch.Role.ACCOUNT, currency, adjustment),
              new PostingBatch.Leg(
                  rounding.id(),
                  PostingBatch.Role.INSTITUTION_CLAIM,
                  currency,
                  adjustment.negate()));
      var adjusted = InstitutionSettlement.prepare(reads, legs, List.of(rounding));
      if (!(adjusted instanceof JournalEngine.Commit commit)) return adjusted;
      if (FinancialAccounts.find(reads, rounding.id()).isEmpty())
        records.add(
            new Journal.Record(
                InstitutionCapital.ACCOUNT,
                1,
                rounding.id()
                    + "|"
                    + owner.world().value()
                    + "|"
                    + bank.key()
                    + "|ROUNDING|"
                    + currency));
      records.addAll(commit.records());
      stages.add(commit);
    }
    if (amount.minorUnits() > 0) {
      var legs =
          List.of(
              new PostingBatch.Leg(source, PostingBatch.Role.ACCOUNT, currency, amount.negate()),
              new PostingBatch.Leg(
                  Settlement.issuanceAccount(currency),
                  PostingBatch.Role.ISSUANCE,
                  currency,
                  amount));
      var debit =
          Settlement.prepareMinor(
              FeeSettlement.overlay(reads, records), legs, PostingBatch.Authority.REDEEM, null);
      if (!(debit instanceof JournalEngine.Commit commit)) return debit;
      records.addAll(commit.records());
      stages.add(commit);
    }
    var financial =
        new JournalEngine.Commit(
            records,
            new Journal.Result(1, "POSTED", ""),
            tx -> {
              if (adjustment.minorUnits() != 0) FinancialAccounts.register(tx, rounding);
              for (var stage : stages) stage.projections().apply(tx);
            });
    if (amount.minorUnits() == 0) return financial;
    var lots = new ArrayList<CashIssuance.Lot>();
    for (var line : plan(amount).lines()) {
      var id =
          UUID.nameUUIDFromBytes(
              ("economy:closure:" + intent.operationId().value() + ":" + line.denomination().id())
                  .getBytes(StandardCharsets.UTF_8));
      lots.add(
          new CashIssuance.Lot(
              owner.world(),
              id,
              line.denomination().id(),
              line.count(),
              line.count(),
              CashIssuance.State.ACTIVE,
              1,
              "closure:" + intent.operationId().value()));
    }
    var issuance = CashIssuance.composeIssuance(owner.world(), lots, financial, reads);
    if (!(issuance instanceof JournalEngine.Commit issued)) return issuance;
    var player = ((PartyRef.Player) owner.owner()).id();
    var custody =
        Custody.committedDelivery(
            intent,
            intent.operationId().value(),
            player,
            WithdrawalDelivery.items(lots),
            "closure:" + instruction.close().source().value(),
            Journal.actorKey(player),
            reads);
    var deliveredRecords = new ArrayList<>(issued.records());
    deliveredRecords.addAll(custody.records());
    return new JournalEngine.Commit(
        deliveredRecords,
        issued.result(),
        tx -> {
          issued.projections().apply(tx);
          custody.projections().apply(tx);
          for (var lot : lots)
            tx.execute(
                "INSERT INTO custody_cash_reservations VALUES(?,?,?,'ACTIVE')",
                List.of(
                    intent.operationId().value().toString(),
                    lot.id().toString(),
                    Integer.toString(lot.issued())));
        });
  }
}
