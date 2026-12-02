package ca.emilybelnavis.mcmods.economy.foundation;

import static org.junit.jupiter.api.Assertions.*;

import ca.emilybelnavis.mcmods.economy.api.EconomyCurrency;
import ca.emilybelnavis.mcmods.economy.api.Money;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.List;
import net.minecraft.commands.CommandSource;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.Component;
import net.minecraft.server.rcon.RconConsoleSource;
import net.minecraft.world.phys.Vec2;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

class CorporationCommandsTest {
  @Test
  void founderAndConsentCommandsRequireAnAuthenticatedPlayerEvenForOperators() {
    var dispatcher = new CommandDispatcher<CommandSourceStack>();
    CorporationCommands.register(dispatcher);
    CorporationConsent.register(dispatcher);
    String token = "1ae331b6-8fdc-4c7e-a803-eda52cf03125";
    for (var source : List.of(CommandSource.NULL, new RconConsoleSource(null))) {
      var console =
          new CommandSourceStack(
              source, Vec3.ZERO, Vec2.ZERO, null, 4, "operator", Component.empty(), null, null);
      for (String command :
          List.of(
              "register " + token + " USD 10 1.02 Cedar Studio",
              "list",
              "approve " + token,
              "appoint cedar " + token,
              "receipt " + token,
              "confirm " + token,
              "lookup " + token,
              "revoke fixture:payroll staff cedar 1 1")) {
        assertThrows(
            CommandSyntaxException.class,
            () -> dispatcher.execute("economy corp " + command, console),
            command);
      }
    }
  }

  @Test
  void founderReviewPreservesElectronicPriceAndShowsTheExactCapitalDue() {
    var issue = CorporationOffice.shareIssue("3", "1.02", "usd");
    assertEquals(new Money(EconomyCurrency.USD, 306), issue.total());
    String terms = CorporationOffice.shareTerms(issue);
    assertTrue(terms.contains("3 Class A shares at USD 1.02"));
    assertTrue(terms.contains("USD 3.06"));
    assertEquals(
        new Money(EconomyCurrency.JPY, 300),
        CorporationOffice.shareIssue("3", "100", "JPY").total());
    for (String price : List.of("0", "-1", "1.001", "1e2", "9223372036854775808")) {
      assertThrows(
          IllegalArgumentException.class,
          () -> CorporationOffice.shareIssue("3", price, "USD"),
          price);
    }
    assertThrows(
        IllegalArgumentException.class, () -> CorporationOffice.shareIssue("1", "1.02", "JPY"));
    assertThrows(
        IllegalArgumentException.class,
        () -> CorporationOffice.shareIssue(Long.toString(Long.MAX_VALUE), "2", "USD"));
  }
}
