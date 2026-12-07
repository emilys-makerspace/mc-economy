package ca.emilybelnavis.mcmods.economy.market.registry;

import java.math.BigDecimal;
import java.math.BigInteger;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/** Exact quote-unit tick grid for a fixed or price-banded listing. */
public final class TickSchedule {
  private static final Pattern DECIMAL =
      Pattern.compile("(?:0|[1-9][0-9]{0,17})(?:\\.[0-9]{0,11}[1-9])?");

  private record Band(BigDecimal upper, boolean inclusive, BigDecimal tick) {}

  private final String encoding;
  private final BigDecimal minimum;
  private final List<Band> bands;
  private final BigDecimal quantum;

  private TickSchedule(String encoding, BigDecimal minimum, List<Band> bands, BigDecimal quantum) {
    this.encoding = encoding;
    this.minimum = minimum;
    this.bands = List.copyOf(bands);
    this.quantum = quantum;
  }

  public String encoding() {
    return encoding;
  }

  public BigDecimal quantum() {
    return quantum;
  }

  /** A bare decimal denotes a fixed tick. Banded form: minimum:upper=tick,upper=tick,... */
  public static TickSchedule parse(String text) {
    if (text == null || text.length() > 2048) throw invalid();
    int separator = text.indexOf(':');
    if (separator < 0) {
      BigDecimal tick = decimal(text, false);
      return new TickSchedule(text, BigDecimal.ZERO, List.of(new Band(null, false, tick)), tick);
    }
    BigDecimal minimum = decimal(text.substring(0, separator), true);
    String[] entries = text.substring(separator + 1).split(",", -1);
    if (entries.length > 32) throw invalid();
    List<Band> bands = new ArrayList<>();
    BigDecimal previous = minimum;
    BigInteger gcd = BigInteger.ZERO;
    for (int i = 0; i < entries.length; i++) {
      String[] pair = entries[i].split("=", -1);
      if (pair.length != 2) throw invalid();
      BigDecimal tick = decimal(pair[1], false);
      boolean inclusive = !pair[0].startsWith("<");
      BigDecimal upper = null;
      if (pair[0].equals("*")) {
        if (i != entries.length - 1) throw invalid();
      } else {
        upper = decimal(inclusive ? pair[0] : pair[0].substring(1), false);
        if (upper.compareTo(previous) <= 0) throw invalid();
        previous = upper;
      }
      gcd = gcd.gcd(tick.movePointRight(12).toBigIntegerExact());
      bands.add(new Band(upper, inclusive, tick));
    }
    BigDecimal base = new BigDecimal(gcd, 12).stripTrailingZeros();
    return new TickSchedule(text, minimum, bands, base.scale() < 0 ? base.setScale(0) : base);
  }

  public BigDecimal tickAt(BigDecimal price) {
    if (price == null || price.signum() <= 0 || price.compareTo(minimum) < 0)
      throw new IllegalArgumentException("PRICE_OUT_OF_RANGE");
    for (Band band : bands) {
      if (band.upper == null) return band.tick;
      int cmp = price.compareTo(band.upper);
      if (cmp < 0 || (cmp == 0 && band.inclusive)) return band.tick;
    }
    throw new IllegalArgumentException("PRICE_OUT_OF_RANGE");
  }

  void requireValid(BigDecimal price) {
    if (price.remainder(tickAt(price)).signum() != 0)
      throw new IllegalArgumentException("OFF_TICK_GRID");
  }

  private static BigDecimal decimal(String text, boolean allowZero) {
    if (!DECIMAL.matcher(text).matches() || (!allowZero && text.equals("0"))) throw invalid();
    return new BigDecimal(text);
  }

  private static IllegalArgumentException invalid() {
    return new IllegalArgumentException("UNSUPPORTED_TICK");
  }
}
