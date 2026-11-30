package ca.emilybelnavis.mcmods.economy.client;

import ca.emilybelnavis.mcmods.economy.Economy;
import ca.emilybelnavis.mcmods.economy.cash.CanadianTenNote;
import ca.emilybelnavis.mcmods.economy.cash.CashCatalog;
import ca.emilybelnavis.mcmods.economy.cash.ChineseCommemorativeNote;
import com.mojang.logging.LogUtils;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;

/** Distribution boundary for banking screens and original visual resources. */
@Mod(value = Economy.MOD_ID, dist = Dist.CLIENT)
public final class EconomyClient {
  public EconomyClient(net.neoforged.bus.api.IEventBus modBus) {
    modBus.addListener(EconomyClient::registerNoteArtwork);
    BankingScreen.initialize(modBus);
    BankingArtModels.initialize(modBus);
    CollectionAgentRenderer.initialize(modBus);
    CollectionScreen.initialize(modBus);
    BankerRenderer.initialize(modBus);
    BankerScreen.initialize(modBus);
    TraderScreen.initialize(modBus);
    LogUtils.getLogger().info("Economy client entry point loaded");
  }

  private static void registerNoteArtwork(FMLClientSetupEvent event) {
    event.enqueueWork(
        () -> {
          ItemProperties.register(
              CashCatalog.byId(CanadianTenNote.ID).orElseThrow().item().get(),
              ResourceLocation.fromNamespaceAndPath(Economy.MOD_ID, "four_portraits"),
              (stack, level, holder, seed) -> CanadianTenNote.fourPortraits(stack) ? 1F : 0F);
          var property = ResourceLocation.fromNamespaceAndPath(Economy.MOD_ID, "cny_commemorative");
          for (var denomination : CashCatalog.all()) {
            if (denomination.item().get() instanceof ChineseCommemorativeNote note) {
              ItemProperties.register(
                  note, property, (stack, level, holder, seed) -> note.design(stack));
            }
          }
        });
  }
}
