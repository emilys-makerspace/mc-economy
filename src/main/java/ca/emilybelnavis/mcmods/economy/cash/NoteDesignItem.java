package ca.emilybelnavis.mcmods.economy.cash;

import java.util.List;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomModelData;

/** Alternate artwork and names that share one registered cash denomination. */
public abstract class NoteDesignItem extends Item {
  private final List<String> designs;

  NoteDesignItem(Properties properties, String... designs) {
    super(properties);
    this.designs = List.of(designs);
  }

  public abstract String modelProperty();

  public int design(ItemStack stack) {
    var data = stack.get(DataComponents.CUSTOM_MODEL_DATA);
    if (data == null || data.value() < 1 || data.value() > designs.size()) return 0;
    return data.value();
  }

  void addCollectibles(CreativeModeTab.Output output) {
    for (int index = 1; index <= designs.size(); index++) {
      var stack = new ItemStack(this);
      stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(index));
      output.accept(stack);
    }
  }

  @Override
  public Component getName(ItemStack stack) {
    int index = design(stack);
    return index == 0
        ? super.getName(stack)
        : Component.translatable(getDescriptionId() + "_" + designs.get(index - 1));
  }
}
