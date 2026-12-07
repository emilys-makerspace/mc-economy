package ca.emilybelnavis.mcmods.economy.market.registry;

import static ca.emilybelnavis.mcmods.economy.market.registry.InstrumentRules.Status.*;
import static org.junit.jupiter.api.Assertions.*;

import java.util.List;
import org.junit.jupiter.api.Test;

class InstrumentRulesTest {
  private static final String SOURCE = "|https://example.invalid/reviewed-terms-v1";

  @Test
  void exactGrossAndConversionRespectBothLotsAndDirectionalDates() {
    var rules =
        InstrumentRules.compile(
            List.of(
                "LISTING|abc_east|abc|east|0|-|JPY|1|1|0.5|3" + SOURCE,
                "LISTING|xyz_west|xyz|west|0|-|GBP|1|100|0.25|1" + SOURCE,
                "REL|abc_east|xyz_west|10|20|CONVERTIBLE|1|2|ELIGIBLE" + SOURCE));
    var jpy = rules.listing("abc_east", 15).orElseThrow();
    // 21 ticks is 10.5 JPY, so only multiples of six satisfy whole yen AND the venue lot of three.
    assertEquals(6, jpy.settlementStep(21));
    assertEquals(3, jpy.settlementStep(22));
    assertEquals(UNKNOWN_RELATIONSHIP, rules.lookup("abc_east", "xyz_west", 9).status());
    assertEquals(ELIGIBLE, rules.lookup("abc_east", "xyz_west", 10).status());
    assertEquals(UNKNOWN_RELATIONSHIP, rules.lookup("abc_east", "xyz_west", 20).status());
    assertEquals(UNKNOWN_RELATIONSHIP, rules.lookup("xyz_west", "abc_east", 12).status());
    // Target trades in quarter-penny increments. 24 shares -> 12 also satisfies target lot four.
    assertEquals(
        new InstrumentRules.LotPair(24, 12),
        rules.compatibleLots("abc_east", "xyz_west", 12, 21, 1));
  }

  @Test
  void bandBoundariesAndQuantumPricesUseTheCapturedGrid() {
    var listing =
        InstrumentRules.compile(
                List.of(
                    "LISTING|hk|stock|venue|0|-|HKD|1|1|0.01:0.25=0.001,10=0.005,20=0.01|1"
                        + SOURCE))
            .listing("hk", 0)
            .orElseThrow();
    assertEquals("0.001", listing.tick().toPlainString());
    assertEquals(1, listing.settlementStep(250));
    assertEquals(2, listing.settlementStep(255));
    assertThrows(IllegalArgumentException.class, () -> listing.settlementStep(251));
    assertThrows(IllegalArgumentException.class, () -> listing.settlementStep(9));
    assertThrows(IllegalArgumentException.class, () -> listing.settlementStep(20010));
    var usd = TickSchedule.parse("0:<1=0.0001,*=0.01");
    assertEquals("0.01", usd.tickAt(java.math.BigDecimal.ONE).toPlainString());
    assertThrows(IllegalArgumentException.class, () -> TickSchedule.parse("0:10=0.01,5=0.1"));
  }

  @Test
  void cycleThroughDifferentListingsOfOneUnderlyingIsCheckedOnlyDuringItsOverlap() {
    var listings =
        List.of(
            "LISTING|a_east|a|east|0|-|USD|1|1|0.01|1" + SOURCE,
            "LISTING|a_west|a|west|0|-|USD|1|1|0.01|1" + SOURCE,
            "LISTING|b_west|b|west|0|-|USD|1|1|0.01|1" + SOURCE,
            "REL|a_east|b_west|0|10|CONVERTIBLE|2|1|ELIGIBLE" + SOURCE);
    var inputs = new java.util.ArrayList<>(listings);
    inputs.add("REL|b_west|a_west|10|-|CONVERTIBLE|1|3|ELIGIBLE" + SOURCE);
    var rules = InstrumentRules.compile(inputs);
    assertEquals(ELIGIBLE, rules.lookup("b_west", "a_west", 10).status());
    inputs.set(inputs.size() - 1, "REL|b_west|a_west|9|-|CONVERTIBLE|1|3|ELIGIBLE" + SOURCE);
    assertEquals(
        "CONTRADICTORY_RATIO_CYCLE",
        assertThrows(IllegalArgumentException.class, () -> InstrumentRules.compile(inputs))
            .getMessage());
  }

  @Test
  void rejectsAnEndpointThatDisappearsInsideAnOtherwiseOpenEndedRelationship() {
    var rows =
        List.of(
            "LISTING|a|shared|east|0|-|JPY|1|1|1|1" + SOURCE,
            "LISTING|b|shared|west|0|10|JPY|1|1|1|1" + SOURCE,
            "LISTING|b|shared|west|11|-|JPY|1|1|1|1" + SOURCE,
            "REL|a|b|0|-|SAME_SECURITY|1|1|ELIGIBLE" + SOURCE);
    assertEquals(
        "MISSING_EFFECTIVE_LISTING",
        assertThrows(IllegalArgumentException.class, () -> InstrumentRules.compile(rows))
            .getMessage());
  }
}
