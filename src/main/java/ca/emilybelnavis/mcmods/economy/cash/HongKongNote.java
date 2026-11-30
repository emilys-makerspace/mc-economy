package ca.emilybelnavis.mcmods.economy.cash;

import java.util.UUID;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomModelData;

/** Three issuing banks share the same Hong Kong dollar denominations. */
public final class HongKongNote extends NoteDesignItem {
  HongKongNote(Properties properties) {
    super(properties, "bochk", "scbhk");
  }

  @Override
  public String modelProperty() {
    return "hkd_issuer";
  }

  void assignIssuer(ItemStack stack, UUID lot) {
    // Deliveries rebuilt from the same cash lot must have the same appearance.
    int issuer = Math.floorMod(lot.hashCode(), 3);
    if (issuer != 0) stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(issuer));
  }
}
