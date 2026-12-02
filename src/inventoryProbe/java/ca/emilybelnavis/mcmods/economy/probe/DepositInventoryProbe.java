package ca.emilybelnavis.mcmods.economy.probe;

import ca.emilybelnavis.mcmods.economy.api.Identifiers.WorldId;
import ca.emilybelnavis.mcmods.economy.banking.BankingController;
import ca.emilybelnavis.mcmods.economy.cash.*;
import ca.emilybelnavis.mcmods.economy.journal.DepositReturns;
import com.mojang.authlib.GameProfile;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.item.*;
import net.minecraft.world.level.storage.PlayerDataStorage;

/** Actual server inventory effects, including capacity changes and saved replay markers. */
public final class DepositInventoryProbe {
  private DepositInventoryProbe() {}

  public static void run(MinecraftServer server) throws Exception {
    var world = new WorldId(UUID.randomUUID());
    var profile = new GameProfile(UUID.randomUUID(), "DepositFixture");
    var player =
        new ServerPlayer(server, server.overworld(), profile, ClientInformation.createDefault());
    var input = new SimpleContainer(24);
    var cash =
        CashStackIdentity.marked(
            new ItemStack(CashCatalog.all().getFirst().item().get(), 4), world, UUID.randomUUID());
    input.setItem(0, cash);
    for (int i = 1; i < 24; i++) input.setItem(i, cash.copyWithCount(1));
    var originals = DepositInventory.snapshot(player, input, world);
    require(originals.size() == 24, "24 actual input slots");
    var deposit = UUID.randomUUID();
    DepositInventory.reserve(player, input, world, deposit, originals);
    require(input.isEmpty(), "originals moved into saved player custody");
    for (int i = 0; i < player.getInventory().getContainerSize(); i++)
      player.getInventory().setItem(i, new ItemStack(Items.COBBLESTONE, 64));
    player.getInventory().setItem(0, cash.copyWithCount(62));
    var attempt = UUID.randomUUID();
    var result = DepositInventory.returnOnce(player, deposit, 0, attempt, 4);
    require(
        result.delivered() == 2 && result.remaining() == 2,
        "partial capacity preserves exact remainder");
    require(
        DepositInventory.returnOnce(player, deposit, 0, attempt, 4).replay(),
        "same attempt returns observation");
    require(player.getInventory().getItem(0).getCount() == 64, "replay cannot duplicate cash");
    var field = MinecraftServer.class.getDeclaredField("playerDataStorage");
    field.setAccessible(true);
    var storage = (PlayerDataStorage) field.get(server);
    storage.save(player);
    var restored =
        new ServerPlayer(server, server.overworld(), profile, ClientInformation.createDefault());
    require(storage.load(restored).isPresent(), "real saved reservation data");
    var replay = DepositInventory.returnOnce(restored, deposit, 0, attempt, 4);
    require(
        replay.replay() && replay.delivered() == 2 && replay.remaining() == 2,
        "saved replay and remainder");
    require(restored.getInventory().getItem(0).getCount() == 64, "saved inventory quantity");
    DepositInventory.consumeCommitted(restored, deposit, java.util.List.of(originals.get(1)));
    DepositInventory.consumeCommitted(restored, deposit, java.util.List.of(originals.get(1)));
    boolean consumedDenied = false;
    try {
      DepositInventory.returnOnce(restored, deposit, 1, UUID.randomUUID(), 1);
    } catch (IllegalStateException expected) {
      consumedDenied = true;
    }
    require(consumedDenied, "settled originals cannot be returned again");
    // Exercise the actual Creative item boundary, rather than supplying a synthetic unmarked
    // journal Slot.
    var creativeInputs = new SimpleContainer(24);
    var creativeDenomination =
        CashCatalog.all().stream()
            .filter(item -> item.id().equals("cad_bill_100_horizontal"))
            .findFirst()
            .orElseThrow();
    var creativeCash = new ItemStack(creativeDenomination.item().get(), 64);
    require(
        !creativeCash.has(CashStackIdentity.CASH_LOT.get()),
        "Creative catalog cash starts unmarked");
    require(
        BankingController.canInput(restored, creativeCash),
        "Creative cash passes deposit input admission");
    creativeInputs.setItem(0, creativeCash);
    var creativeOriginals = DepositInventory.snapshot(restored, creativeInputs, world);
    require(creativeOriginals.getFirst().unmarked(), "actual Creative stack selects mint path");
    require(
        creativeOriginals.equals(DepositInventory.snapshot(restored, creativeInputs, world)),
        "Creative preview identity is stable for confirmation");
    var creativeDeposit = UUID.randomUUID();
    DepositInventory.reserve(restored, creativeInputs, world, creativeDeposit, creativeOriginals);
    require(creativeInputs.isEmpty(), "Creative originals leave deposit slots once reserved");
    storage.save(restored);
    var creativeRestored =
        new ServerPlayer(server, server.overworld(), profile, ClientInformation.createDefault());
    require(
        storage.load(creativeRestored).isPresent(),
        "Creative originals survive real player save/load");
    require(
        DepositInventory.reconcileCommitted(
            creativeRestored, creativeDeposit, creativeOriginals, java.util.List.of()),
        "committed originals reconciled after player reload");
    require(
        !DepositInventory.reconcileCommitted(
            creativeRestored, creativeDeposit, creativeOriginals, java.util.List.of()),
        "completed reservation replay is idempotent");
    require(
        !DepositInventory.heldDeposits(creativeRestored).contains(creativeDeposit)
            && DepositInventory.heldDeposits(creativeRestored).contains(deposit),
        "completed deposit frees capacity while skipped originals are preserved");
    var reservations =
        creativeRestored.getPersistentData().getCompound("economy_deposit_originals");
    var oldConsumed = new net.minecraft.nbt.CompoundTag();
    var oldSlot = new net.minecraft.nbt.CompoundTag();
    oldSlot.putBoolean("consumed", true);
    oldSlot.put("stack", new net.minecraft.nbt.CompoundTag());
    oldConsumed.put("0", oldSlot);
    reservations.put(creativeDeposit.toString(), oldConsumed);
    require(
        DepositInventory.reconcileCommitted(
                creativeRestored, creativeDeposit, creativeOriginals, java.util.List.of())
            && !DepositInventory.heldDeposits(creativeRestored).contains(creativeDeposit),
        "historical consumed reservation frees capacity on reconciliation");
    boolean creativeReturnDenied = false;
    try {
      DepositInventory.returnOnce(creativeRestored, creativeDeposit, 0, UUID.randomUUID(), 64);
    } catch (IllegalStateException expected) {
      creativeReturnDenied = true;
    }
    require(
        creativeReturnDenied, "committed Creative originals cannot be returned or consumed twice");
    DepositInventory.clearDelivered(creativeRestored, creativeDeposit);
    var mixed = UUID.randomUUID();
    var mixedInput = new SimpleContainer(24);
    mixedInput.setItem(0, creativeCash.copyWithCount(1));
    mixedInput.setItem(1, cash.copyWithCount(1));
    var mixedSlots = DepositInventory.snapshot(creativeRestored, mixedInput, world);
    DepositInventory.reserve(creativeRestored, mixedInput, world, mixed, mixedSlots);
    var payable = java.util.List.of(mixedSlots.getFirst());
    DepositInventory.consumeCommitted(creativeRestored, mixed, payable);
    creativeRestored.getInventory().setItem(0, ItemStack.EMPTY);
    var returnAttempt = UUID.randomUUID();
    var returned = DepositInventory.returnOnce(creativeRestored, mixed, 1, returnAttempt, 1);
    require(returned.delivered() == 1, "full skipped stack returned");
    var skipped = mixedSlots.get(1);
    var row =
        new DepositReturns.Return(
            mixed,
            1,
            BankingController.actor(creativeRestored),
            world,
            skipped.claim().lot(),
            skipped.claim().item(),
            1,
            skipped.components(),
            DepositReturns.State.DELIVERED,
            3,
            returnAttempt,
            1,
            1,
            "saved",
            "");
    require(
        !DepositInventory.reconcileCommitted(creativeRestored, mixed, payable, java.util.List.of()),
        "unconfirmed return attempt survives recovery");
    require(
        DepositInventory.reconcileCommitted(
                creativeRestored, mixed, payable, java.util.List.of(row))
            && !DepositInventory.heldDeposits(creativeRestored).contains(mixed),
        "confirmed full return frees a completed mixed deposit");
    creativeInputs.setItem(
        0,
        CashStackIdentity.marked(creativeCash, new WorldId(UUID.randomUUID()), UUID.randomUUID()));
    boolean foreignDenied = false;
    try {
      DepositInventory.snapshot(creativeRestored, creativeInputs, world);
    } catch (IllegalArgumentException expected) {
      foreignDenied = true;
    }
    require(foreignDenied, "foreign marked cash cannot enter Creative mint path");
    System.out.println(
        "DEPOSIT_INVENTORY_PASS 24 slots original custody partial capacity saved replay Creative mint boundary without duplication");
  }

  private static void require(boolean value, String message) {
    if (!value) throw new IllegalStateException("Deposit inventory fixture failed: " + message);
  }
}
