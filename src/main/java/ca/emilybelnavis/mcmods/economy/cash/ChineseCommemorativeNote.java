package ca.emilybelnavis.mcmods.economy.cash;

/** Collectible artwork for Chinese commemorative notes. */
public final class ChineseCommemorativeNote extends NoteDesignItem {
  ChineseCommemorativeNote(Properties properties, String... designs) {
    super(properties, designs);
  }

  @Override
  public String modelProperty() {
    return "cny_commemorative";
  }
}
