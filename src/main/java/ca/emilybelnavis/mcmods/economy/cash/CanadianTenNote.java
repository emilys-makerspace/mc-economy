package ca.emilybelnavis.mcmods.economy.cash;

import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomModelData;

/** Both horizontal designs share one denomination and one registered item. */
public final class CanadianTenNote extends Item {
  public static final String ID = "cad_bill_10_horizontal";

  CanadianTenNote(Properties properties) {
    super(properties);
  }

  public static boolean fourPortraits(ItemStack stack) {
    var mark = stack.get(CashStackIdentity.CASH_LOT.get());
    if (mark != null) return (mark.lot().getLeastSignificantBits() & 1L) != 0;
    var collectible = stack.get(DataComponents.CUSTOM_MODEL_DATA);
    return collectible != null && collectible.value() == 1;
  }

  void addFourPortraitCollectible(CreativeModeTab.Output output) {
    var stack = new ItemStack(this);
    stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(1));
    output.accept(stack);
  }

  @Override
  public Component getName(ItemStack stack) {
    return fourPortraits(stack)
        ? Component.translatable("item.economy.cad_bill_10_horizontal_four_portraits")
        : super.getName(stack);
  }
}
